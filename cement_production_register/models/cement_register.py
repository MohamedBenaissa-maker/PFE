from odoo import models, fields, api
from odoo.exceptions import ValidationError


class CementRegister(models.Model):
    _name = 'cement.register'
    _description = 'Registre de Poste'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, shift_type desc'
    _rec_name = 'display_name'

    # ─── Identity ───────────────────────────────────────────────
    name = fields.Char('Référence', readonly=True, copy=False, default='/')
    display_name = fields.Char(compute='_compute_display_name', store=True)
    date = fields.Date('Date', required=True, default=fields.Date.today,
                       track_visibility='onchange')
    shift_type = fields.Selection([
        ('matin', 'Matin (06h00 - 14h00)'),
        ('apres_midi', 'Après-Midi (14h00 - 22h00)'),
        ('nuit', 'Nuit (22h00 - 06h00)'),
    ], 'Type de Poste', required=True, track_visibility='onchange')
    shift_start = fields.Datetime('Heure Début Poste', required=True)
    shift_end = fields.Datetime('Heure Fin Poste', required=True)

    # ─── Actors ─────────────────────────────────────────────────
    line_id = fields.Many2one('cement.line', 'Ligne de Production', required=True)
    shift_group_id = fields.Many2one('cement.shift.group', 'Groupe', required=True)
    chef_poste_id = fields.Many2one('hr.employee', 'Chef de Poste',
                                    required=True, track_visibility='onchange')
    operator_ids = fields.Many2many('hr.employee', string='Opérateurs')
    created_by = fields.Many2one('res.users', 'Saisi par', default=lambda self: self.env.user,
                                 readonly=True)

    # ─── State Machine ──────────────────────────────────────────
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('in_progress', 'En Cours'),
        ('chef_validation', 'Validation Chef de Poste'),
        ('validated', 'Validé'),
        ('report_generated', 'Rapport Généré'),
        ('cancelled', 'Annulé'),
    ], 'État', default='draft', track_visibility='onchange')

    # ─── Equipment & Events ─────────────────────────────────────
    equipment_ids = fields.Many2many('cement.equipment', string='Équipements du Poste',
                                     domain="[('line_id','=',line_id)]")
    event_ids = fields.One2many('cement.event', 'register_id', 'Événements Machines')

    # ─── Production Entries ─────────────────────────────────────
    production_entry_ids = fields.One2many('cement.production.entry', 'register_id',
                                           'Saisies de Production')
    stock_entry_ids = fields.One2many('cement.stock.entry', 'register_id',
                                      'Stocks Fin de Poste')

    # ─── Instructions ───────────────────────────────────────────
    consigne_ids = fields.One2many('cement.consigne', 'register_id', 'Consignes')
    remarques = fields.Text('Remarques Générales')
    incoming_consigne = fields.Text('Consignes Reçues (Poste Précédent)')

    # ─── Direct Refs (Phase 2 - PFE Enhancement) ────────────────
    silo_id = fields.Many2one('cement.silo', 'Silo Principal',
                              domain="[('line_id','=',line_id)]")
    zone_id = fields.Many2one('cement.zone', 'Zone',
                              domain="[('line_id','=',line_id)]")
    product_id = fields.Many2one('product.product', 'Produit Principal')
    notebook_type_id = fields.Many2one('cement.notebook.type', 'Type Carnet')
    attachment_ids = fields.Many2many(
        'ir.attachment',
        'cement_register_attachment_rel',
        'register_id', 'attachment_id',
        string='Pièces Jointes')
    attachment_count = fields.Integer(
        'Nombre Pièces Jointes',
        compute='_compute_attachment_count', store=True)

    @api.depends('attachment_ids')
    def _compute_attachment_count(self):
        for rec in self:
            rec.attachment_count = len(rec.attachment_ids)

    # ─── Computed KPIs ──────────────────────────────────────────
    total_production = fields.Float('Production Totale (tonnes)',
                                    compute='_compute_kpis', store=True, digits=(12, 2))
    total_downtime_hours = fields.Float('Temps Arrêt Total (h)',
                                        compute='_compute_kpis', store=True, digits=(6, 2))
    operating_hours = fields.Float('Heures Fonctionnement',
                                   compute='_compute_kpis', store=True, digits=(6, 2))
    availability_rate = fields.Float('Taux Disponibilité (%)',
                                     compute='_compute_kpis', store=True)
    oee = fields.Float('OEE (%)', compute='_compute_kpis', store=True)

    # ─── Validation & Report ────────────────────────────────────
    chef_validation_date = fields.Datetime('Date Validation Chef', readonly=True)
    chef_signature = fields.Char('Signature Chef de Poste', readonly=True)
    daily_report_id = fields.Many2one('cement.daily.report', 'Rapport Journalier',
                                      readonly=True)
    pdf_report = fields.Binary('Rapport PDF', attachment=True, readonly=True)
    pdf_filename = fields.Char('Nom Fichier PDF', readonly=True)

    @api.model
    def create(self, vals):
        if vals.get('name', '/') == '/':
            seq = self.env['ir.sequence'].next_by_code('cement.register')
            vals['name'] = seq or '/'
        rec = super(CementRegister, self).create(vals)
        # Phase 2 PFE: auto-create "Started" daily report on draft creation
        rec._ensure_started_report()
        return rec

    def _ensure_started_report(self):
        """Create or update a daily report in 'started' state when a draft
        register is created. This pre-validated report is the starting point
        and will be promoted to 'generated' when shifts are validated."""
        for rec in self:
            if not rec.date or not rec.line_id:
                continue
            existing = self.env['cement.daily.report'].search([
                ('date', '=', rec.date),
                ('line_id', '=', rec.line_id.id),
            ], limit=1)
            if existing:
                if existing.state == 'draft':
                    existing.write({'state': 'started'})
                if not rec.daily_report_id:
                    rec.daily_report_id = existing.id
            else:
                report = self.env['cement.daily.report'].create({
                    'date': rec.date,
                    'line_id': rec.line_id.id,
                    'state': 'started',
                })
                rec.daily_report_id = report.id

    @api.depends('name', 'line_id', 'date', 'shift_type')
    def _compute_display_name(self):
        shift_labels = {
            'matin': 'Matin',
            'apres_midi': 'Après-Midi',
            'nuit': 'Nuit',
        }
        for rec in self:
            parts = []
            if rec.name and rec.name != '/':
                parts.append(rec.name)
            if rec.line_id:
                parts.append(rec.line_id.name)
            if rec.date:
                parts.append(str(rec.date))
            if rec.shift_type:
                parts.append(shift_labels.get(rec.shift_type, rec.shift_type))
            rec.display_name = ' — '.join(parts) if parts else '/'

    @api.depends('production_entry_ids.quantity_produced',
                 'event_ids.duration_hours', 'event_ids.event_type',
                 'shift_start', 'shift_end')
    def _compute_kpis(self):
        for rec in self:
            rec.total_production = sum(
                rec.production_entry_ids.mapped('quantity_produced'))
            stop_events = rec.event_ids.filtered(lambda e: e.event_type == 'arret')
            rec.total_downtime_hours = sum(stop_events.mapped('duration_hours'))
            shift_dur = 8.0
            if rec.shift_start and rec.shift_end:
                delta = fields.Datetime.from_string(rec.shift_end) - \
                        fields.Datetime.from_string(rec.shift_start)
                shift_dur = delta.total_seconds() / 3600.0
            rec.operating_hours = max(shift_dur - rec.total_downtime_hours, 0.0)
            rec.availability_rate = (rec.operating_hours / shift_dur * 100) if shift_dur > 0 else 0.0
            theoretical = sum(
                e.theoretical_capacity for e in rec.equipment_ids if e.theoretical_capacity > 0)
            theoretical_total = theoretical * rec.operating_hours
            performance = (rec.total_production / theoretical_total * 100) \
                if theoretical_total > 0 else 100.0
            quality = 100.0
            rec.oee = (rec.availability_rate / 100) * (min(performance, 100) / 100) * \
                      (quality / 100) * 100

    # ─── Workflow Actions ────────────────────────────────────────
    @api.multi
    def action_start(self):
        self.write({'state': 'in_progress'})

    @api.multi
    def action_submit_validation(self):
        self._validate_before_submit()
        self.write({'state': 'chef_validation'})

    @api.multi
    def action_chef_validate(self):
        self._check_completeness()
        self.write({
            'state': 'validated',
            'chef_validation_date': fields.Datetime.now(),
            'chef_signature': self.env.user.name,
        })
        self._check_daily_report_trigger()

    @api.multi
    def action_cancel(self):
        self.write({'state': 'cancelled'})

    @api.multi
    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def _validate_before_submit(self):
        for rec in self:
            if not rec.production_entry_ids:
                raise ValidationError(
                    "Veuillez saisir au moins une entrée de production avant de soumettre.")
            empty_qty = rec.production_entry_ids.filtered(
                lambda p: not p.quantity_produced and p.equipment_id.zone_id.zone_type == 'ciment')
            if empty_qty:
                raise ValidationError(
                    "Quantité manquante pour : "
                    + ", ".join(empty_qty.mapped('equipment_id.name')))
            self._check_time_overlaps()

    def _check_time_overlaps(self):
        for rec in self:
            events_by_equip = {}
            for ev in rec.event_ids.filtered(
                    lambda e: e.event_type == 'arret' and e.start_datetime and e.end_datetime):
                events_by_equip.setdefault(ev.equipment_id.id, []).append(ev)
            for equip_id, evs in events_by_equip.items():
                evs_sorted = sorted(evs, key=lambda e: e.start_datetime)
                for i in range(len(evs_sorted) - 1):
                    if evs_sorted[i].end_datetime > evs_sorted[i + 1].start_datetime:
                        raise ValidationError(
                            "Chevauchement d'horaires détecté sur "
                            + evs_sorted[i].equipment_id.name
                            + " entre " + str(evs_sorted[i].start_datetime)
                            + " et " + str(evs_sorted[i + 1].start_datetime) + ".")

    def _check_completeness(self):
        for rec in self:
            if not rec.chef_poste_id:
                raise ValidationError("Le Chef de Poste doit être renseigné.")
            for stock_entry in rec.stock_entry_ids:
                if stock_entry.stock_end_tonnes is False or stock_entry.stock_end_tonnes < 0:
                    raise ValidationError(
                        "Stock fin de poste manquant pour silo " + stock_entry.silo_id.name + ".")

    def _check_daily_report_trigger(self):
        for rec in self:
            day_registers = self.search([
                ('date', '=', rec.date),
                ('line_id', '=', rec.line_id.id),
                ('state', 'in', ['validated', 'report_generated']),
            ])
            validated_shifts = set(day_registers.mapped('shift_type'))
            if {'matin', 'apres_midi', 'nuit'}.issubset(validated_shifts):
                self._generate_daily_report(rec.date, rec.line_id)

    def _generate_daily_report(self, date, line):
        existing = self.env['cement.daily.report'].search([
            ('date', '=', date), ('line_id', '=', line.id)])
        if not existing:
            report = self.env['cement.daily.report'].create({
                'date': date,
                'line_id': line.id,
            })
            report._compute_daily_totals()
            report.action_generate_pdf()
