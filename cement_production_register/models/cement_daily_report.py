import base64
import json

from odoo import models, fields, api


class CementDailyReport(models.Model):
    _name = 'cement.daily.report'
    _description = 'Rapport Journalier de Production'
    _inherit = ['mail.thread']
    _order = 'date desc'

    name = fields.Char('Référence', compute='_compute_name', store=True)
    date = fields.Date('Date', required=True)
    line_id = fields.Many2one('cement.line', 'Ligne', required=True)
    register_ids = fields.One2many('cement.register', 'daily_report_id', 'Registres')

    # Consolidated Totals
    total_production_day = fields.Float('Production Journalière Totale (t)',
                                        compute='_compute_daily_totals', store=True)
    total_downtime_day = fields.Float('Temps Arrêt Journalier (h)',
                                      compute='_compute_daily_totals', store=True)
    avg_oee_day = fields.Float('OEE Moyen Journée (%)',
                                compute='_compute_daily_totals', store=True)
    total_incidents = fields.Integer("Nombre d'Incidents",
                                     compute='_compute_daily_totals', store=True)
    downtime_by_type = fields.Text('Détail Arrêts par Type (JSON)',
                                   compute='_compute_daily_totals', store=True)

    # PDF
    pdf_report = fields.Binary('Rapport PDF', attachment=True)
    pdf_filename = fields.Char('Nom Fichier')
    generation_date = fields.Datetime('Date Génération', readonly=True)
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('started', 'Démarré'),
        ('generated', 'Généré'),
        ('sent', 'Envoyé'),
    ], default='draft', track_visibility='onchange')

    # ─── Phase 2 PFE: pre-validated "started" report ────────────
    is_started = fields.Boolean(
        'Pré-validé (Démarré)',
        compute='_compute_is_started', store=True,
        help="Vrai si au moins un poste brouillon existe pour cette date/ligne, "
             "sans poste validé.")

    @api.depends('register_ids.state')
    def _compute_is_started(self):
        for rec in self:
            states = set(rec.register_ids.mapped('state'))
            has_validated = bool(states & {'validated', 'report_generated'})
            has_draft = bool(states & {'draft', 'in_progress', 'chef_validation'})
            rec.is_started = has_draft and not has_validated

    @api.depends('date', 'line_id')
    def _compute_name(self):
        for rec in self:
            rec.name = "RPT-" + (rec.line_id.code or '') + "-" + str(rec.date or '')

    @api.depends('register_ids.total_production', 'register_ids.total_downtime_hours',
                 'register_ids.oee', 'register_ids.event_ids')
    def _compute_daily_totals(self):
        for rec in self:
            regs = rec.register_ids.filtered(
                lambda r: r.state in ['validated', 'report_generated'])
            rec.total_production_day = sum(regs.mapped('total_production'))
            rec.total_downtime_day = sum(regs.mapped('total_downtime_hours'))
            oees = [r.oee for r in regs if r.oee > 0]
            rec.avg_oee_day = sum(oees) / len(oees) if oees else 0.0
            all_events = regs.mapped('event_ids').filtered(
                lambda e: e.event_type == 'arret')
            rec.total_incidents = len(all_events.filtered(
                lambda e: e.stop_type and e.stop_type.category == 'incident'))
            breakdown = {}
            for ev in all_events:
                key = ev.stop_type.code if ev.stop_type else 'INCONNU'
                breakdown[key] = breakdown.get(key, 0) + ev.duration_hours
            rec.downtime_by_type = json.dumps(breakdown)

    @api.multi
    def action_generate_pdf(self):
        self.ensure_one()
        report_action = self.env.ref('cement_production_register.action_report_daily')
        pdf_content, _ = report_action.render_qweb_pdf(self.ids)
        filename = "Rapport_Journalier_" + (self.line_id.code or '') + "_" + str(self.date) + ".pdf"
        self.write({
            'pdf_report': base64.b64encode(pdf_content),
            'pdf_filename': filename,
            'generation_date': fields.Datetime.now(),
            'state': 'generated',
        })
        self._notify_managers()
        return True

    def _notify_managers(self):
        template = self.env.ref(
            'cement_production_register.email_template_daily_report', False)
        if template:
            template.send_mail(self.id, force_send=True)
