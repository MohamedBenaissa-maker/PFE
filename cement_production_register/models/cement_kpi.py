from datetime import date, timedelta

from odoo import models, fields, api


class CementKpiEquipment(models.Model):
    _name = 'cement.kpi.equipment'
    _description = 'KPI Mensuel Équipement'
    _order = 'month desc, equipment_id'
    _rec_name = 'display_name'

    equipment_id = fields.Many2one('cement.equipment', 'Équipement', required=True,
                                   ondelete='cascade')
    month = fields.Char('Mois (YYYY-MM)', required=True)
    display_name = fields.Char(compute='_compute_display_name', store=True)

    avg_oee = fields.Float('OEE Moyen (%)', digits=(6, 2))
    avg_availability = fields.Float('Disponibilité Moyenne (%)', digits=(6, 2))
    total_production = fields.Float('Production Totale (t)', digits=(12, 2))
    total_downtime = fields.Float('Temps Arrêt Total (h)', digits=(8, 2))
    mtbf = fields.Float('MTBF (h)', digits=(8, 2))
    mttr = fields.Float('MTTR (h)', digits=(8, 2))
    nb_incidents = fields.Integer('Nb Incidents')
    worst_stop_type = fields.Char('Cause Principale Arrêt')

    _sql_constraints = [
        ('unique_equipment_month', 'UNIQUE(equipment_id, month)',
         'Un seul enregistrement KPI par équipement et par mois.')
    ]

    @api.depends('equipment_id', 'month')
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = (rec.equipment_id.name or '') + ' — ' + (rec.month or '')

    @api.multi
    def action_refresh(self):
        """Recompute KPI values for selected records from validated register data."""
        for rec in self:
            rec._refresh_single()

    def _refresh_single(self):
        """Pull validated events and registers for this equipment×month and update KPI fields."""
        failure_codes = ['IM', 'IE', 'IA']
        try:
            year_str, month_str = self.month.split('-')
            year, month_num = int(year_str), int(month_str)
        except (ValueError, AttributeError):
            return

        date_start = '%s-%02d-01' % (year, month_num)
        if month_num == 12:
            date_end = '%s-01-01' % (year + 1,)
        else:
            date_end = '%s-%02d-01' % (year, month_num + 1)

        registers = self.env['cement.register'].search([
            ('equipment_ids', 'in', [self.equipment_id.id]),
            ('state', 'in', ['validated', 'report_generated']),
            ('date', '>=', date_start),
            ('date', '<', date_end),
        ])

        events = self.env['cement.event'].search([
            ('equipment_id', '=', self.equipment_id.id),
            ('event_type', '=', 'arret'),
            ('register_id', 'in', registers.ids),
        ])

        failures = events.filtered(
            lambda e: e.stop_type and e.stop_type.code in failure_codes)
        n_failures = len(failures)
        total_repair = sum(failures.mapped('duration_hours'))
        total_downtime = sum(events.mapped('duration_hours'))
        total_operating = sum(registers.mapped('operating_hours'))
        total_production = sum(registers.mapped('total_production'))

        oees = [r.oee for r in registers if r.oee > 0]
        avg_oee = sum(oees) / len(oees) if oees else 0.0
        avails = [r.availability_rate for r in registers]
        avg_availability = sum(avails) / len(avails) if avails else 0.0

        # Identify worst stop type by total downtime hours
        by_type = {}
        for ev in events:
            key = ev.stop_type.code if ev.stop_type else 'INCONNU'
            by_type[key] = by_type.get(key, 0.0) + ev.duration_hours
        worst = max(by_type, key=by_type.get) if by_type else ''

        self.write({
            'avg_oee': avg_oee,
            'avg_availability': avg_availability,
            'total_production': total_production,
            'total_downtime': total_downtime,
            'mtbf': total_operating / n_failures if n_failures > 0 else 0.0,
            'mttr': total_repair / n_failures if n_failures > 0 else 0.0,
            'nb_incidents': n_failures,
            'worst_stop_type': worst,
        })

    @api.model
    def refresh_month(self, month_str):
        """
        Create-or-update KPI records for all active equipment for the given month (YYYY-MM).
        Called by ir.cron or a wizard after a month closes.
        """
        equipments = self.env['cement.equipment'].search([('active', '=', True)])
        for equip in equipments:
            record = self.search([
                ('equipment_id', '=', equip.id),
                ('month', '=', month_str),
            ], limit=1)
            if not record:
                record = self.create({
                    'equipment_id': equip.id,
                    'month': month_str,
                })
            record._refresh_single()

    @api.model
    def cron_refresh_previous_month(self):
        last_month = date.today().replace(day=1) - timedelta(days=1)
        self.refresh_month(last_month.strftime('%Y-%m'))
