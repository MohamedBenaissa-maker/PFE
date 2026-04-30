from odoo import models, fields, api
from odoo.exceptions import ValidationError


# =====================================================================
# KPI TYPE CATALOG
# Reference table for all KPI types operators can input
# =====================================================================
class CementKpiType(models.Model):
    _name = 'cement.kpi.type'
    _description = 'Type de KPI (Catalogue)'
    _order = 'category, sequence, name'

    name = fields.Char('Nom', required=True, translate=True)
    code = fields.Char('Code', required=True, size=16)
    sequence = fields.Integer('Séquence', default=10)
    category = fields.Selection([
        ('disponibilite', 'Disponibilité'),
        ('performance', 'Performance'),
        ('qualite', 'Qualité'),
        ('panne', 'Panne / Incident'),
        ('casse', 'Casse Machine'),
        ('oee', 'OEE'),
        ('autre', 'Autre'),
    ], 'Catégorie', required=True, default='performance')
    unit = fields.Selection([
        ('pct', '%'),
        ('hours', 'Heures'),
        ('count', 'Nombre'),
        ('tonnes', 'Tonnes'),
        ('kwh', 'kWh'),
        ('text', 'Texte'),
    ], 'Unité', required=True, default='pct')
    target_min = fields.Float('Objectif Min', help="Valeur cible minimale (alerte si en-dessous)")
    target_max = fields.Float('Objectif Max', help="Valeur cible maximale (alerte si au-dessus)")
    description = fields.Text('Description')
    color = fields.Integer('Couleur', default=0)
    active = fields.Boolean('Actif', default=True)

    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Le code doit être unique.'),
    ]


# =====================================================================
# HOURLY KPI ENTRY — saisie horaire (24 heures du poste)
# =====================================================================
class CementKpiHourEntry(models.Model):
    _name = 'cement.kpi.hour.entry'
    _description = 'KPI Horaire (Heure Rapport)'
    _order = 'date desc, hour desc'
    _inherit = ['mail.thread']
    _rec_name = 'display_name'

    display_name = fields.Char(compute='_compute_display_name', store=True)
    date = fields.Date('Date', required=True, default=fields.Date.today)
    hour = fields.Selection(
        [(str(h), '%02d:00' % h) for h in range(24)],
        'Heure', required=True, default='8')
    register_id = fields.Many2one('cement.register', 'Registre Lié',
                                  ondelete='cascade')
    line_id = fields.Many2one('cement.line', 'Ligne',
                              related='register_id.line_id', store=True)
    equipment_id = fields.Many2one('cement.equipment', 'Équipement',
                                   domain="[('line_id','=',line_id)]")
    kpi_type_id = fields.Many2one('cement.kpi.type', 'Type KPI', required=True)
    kpi_value = fields.Float('Valeur', required=True, digits=(12, 2))
    kpi_unit = fields.Selection(related='kpi_type_id.unit', string='Unité',
                                readonly=True)
    target_min = fields.Float(related='kpi_type_id.target_min', readonly=True)
    target_max = fields.Float(related='kpi_type_id.target_max', readonly=True)
    variance_pct = fields.Float('Écart (%)', compute='_compute_variance', store=True)
    status = fields.Selection([
        ('ok', 'Conforme'),
        ('warning', 'Alerte'),
        ('critical', 'Critique'),
    ], 'Statut', compute='_compute_variance', store=True)
    observation = fields.Text('Observation')
    user_id = fields.Many2one('res.users', 'Saisi par',
                              default=lambda s: s.env.user)
    pdca_cycle_id = fields.Many2one('cement.pdca.cycle', 'Cycle PDCA Lié',
                                    ondelete='set null')

    @api.depends('date', 'hour', 'kpi_type_id', 'equipment_id')
    def _compute_display_name(self):
        for rec in self:
            parts = []
            if rec.date:
                parts.append(str(rec.date))
            if rec.hour:
                parts.append('%sh' % rec.hour.zfill(2))
            if rec.equipment_id:
                parts.append(rec.equipment_id.name)
            if rec.kpi_type_id:
                parts.append(rec.kpi_type_id.name)
            rec.display_name = ' — '.join(parts) if parts else '/'

    @api.depends('kpi_value', 'kpi_type_id.target_min', 'kpi_type_id.target_max')
    def _compute_variance(self):
        for rec in self:
            tmin = rec.kpi_type_id.target_min or 0.0
            tmax = rec.kpi_type_id.target_max or 0.0
            val = rec.kpi_value or 0.0
            # Variance vs target midpoint
            if tmax > 0:
                target = (tmin + tmax) / 2.0 if tmin > 0 else tmax
                rec.variance_pct = ((val - target) / target * 100) if target else 0.0
            else:
                rec.variance_pct = 0.0
            # Status
            if tmax > 0 and val > tmax * 1.10:
                rec.status = 'critical'
            elif tmin > 0 and val < tmin * 0.90:
                rec.status = 'critical'
            elif (tmax > 0 and val > tmax) or (tmin > 0 and val < tmin):
                rec.status = 'warning'
            else:
                rec.status = 'ok'


# =====================================================================
# EVENT-BASED KPI ENTRY — saisie liée à un événement précis
# =====================================================================
class CementKpiEventEntry(models.Model):
    _name = 'cement.kpi.event.entry'
    _description = 'KPI Événementiel (Event Rapport)'
    _order = 'create_date desc'
    _inherit = ['mail.thread']
    _rec_name = 'display_name'

    display_name = fields.Char(compute='_compute_display_name', store=True)
    event_id = fields.Many2one('cement.event', 'Événement Machine',
                               required=True, ondelete='cascade')
    equipment_id = fields.Many2one('cement.equipment', 'Équipement',
                                   related='event_id.equipment_id', store=True)
    register_id = fields.Many2one('cement.register', 'Registre',
                                  related='event_id.register_id', store=True)
    event_datetime = fields.Datetime('Date/Heure Événement',
                                     related='event_id.start_datetime', store=True)
    kpi_type_id = fields.Many2one('cement.kpi.type', 'Type KPI', required=True)
    kpi_value = fields.Float('Valeur', required=True, digits=(12, 2))
    kpi_unit = fields.Selection(related='kpi_type_id.unit', string='Unité',
                                readonly=True)
    variance_pct = fields.Float('Écart (%)', compute='_compute_variance', store=True)
    status = fields.Selection([
        ('ok', 'Conforme'),
        ('warning', 'Alerte'),
        ('critical', 'Critique'),
    ], 'Statut', compute='_compute_variance', store=True)
    root_cause = fields.Text('Cause Racine')
    corrective_action = fields.Text('Action Corrective')
    observation = fields.Text('Observation')
    user_id = fields.Many2one('res.users', 'Saisi par',
                              default=lambda s: s.env.user)
    pdca_cycle_id = fields.Many2one('cement.pdca.cycle', 'Cycle PDCA Lié',
                                    ondelete='set null')

    @api.depends('event_id', 'kpi_type_id')
    def _compute_display_name(self):
        for rec in self:
            parts = []
            if rec.event_id:
                parts.append(rec.event_id.display_name or rec.event_id.event_type)
            if rec.kpi_type_id:
                parts.append(rec.kpi_type_id.name)
            rec.display_name = ' — '.join(parts) if parts else '/'

    @api.depends('kpi_value', 'kpi_type_id.target_min', 'kpi_type_id.target_max')
    def _compute_variance(self):
        for rec in self:
            tmin = rec.kpi_type_id.target_min or 0.0
            tmax = rec.kpi_type_id.target_max or 0.0
            val = rec.kpi_value or 0.0
            if tmax > 0:
                target = (tmin + tmax) / 2.0 if tmin > 0 else tmax
                rec.variance_pct = ((val - target) / target * 100) if target else 0.0
            else:
                rec.variance_pct = 0.0
            if tmax > 0 and val > tmax * 1.10:
                rec.status = 'critical'
            elif tmin > 0 and val < tmin * 0.90:
                rec.status = 'critical'
            elif (tmax > 0 and val > tmax) or (tmin > 0 and val < tmin):
                rec.status = 'warning'
            else:
                rec.status = 'ok'


# =====================================================================
# PDCA CYCLE — Cycle Deming (Plan / Do / Check / Act)
# Roue d'amélioration continue
# =====================================================================
class CementPdcaCycle(models.Model):
    _name = 'cement.pdca.cycle'
    _description = 'Cycle PDCA Deming (Plan-Do-Check-Act)'
    _order = 'date_start desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    name = fields.Char('Référence', required=True,
                       default=lambda s: s.env['ir.sequence'].next_by_code(
                           'cement.pdca.cycle') or 'PDCA/NEW')
    title = fields.Char('Titre du Cycle', required=True,
                        help="Ex: Amélioration disponibilité Broyeur Cru")
    line_id = fields.Many2one('cement.line', 'Ligne')
    equipment_id = fields.Many2one('cement.equipment', 'Équipement',
                                   domain="[('line_id','=',line_id)]")
    kpi_type_id = fields.Many2one('cement.kpi.type', 'KPI Cible',
                                  required=True)
    date_start = fields.Date('Date Début', required=True,
                             default=fields.Date.today)
    date_end = fields.Date('Date Fin Prévue')
    responsible_id = fields.Many2one('res.users', 'Responsable',
                                     default=lambda s: s.env.user, required=True)

    state = fields.Selection([
        ('plan', '1. Plan (Planifier)'),
        ('do', '2. Do (Réaliser)'),
        ('check', '3. Check (Vérifier)'),
        ('act', '4. Act (Améliorer)'),
        ('done', 'Terminé'),
        ('cancelled', 'Annulé'),
    ], 'Phase', default='plan', required=True, track_visibility='onchange')

    # ─── PLAN ────────────────────────────────────────────────────
    plan_objective = fields.Text('Objectif',
                                 help="Quel résultat voulons-nous atteindre ?")
    plan_target_value = fields.Float('Valeur Cible')
    plan_actions = fields.Text('Actions Planifiées')
    plan_resources = fields.Text('Ressources Nécessaires')

    # ─── DO ──────────────────────────────────────────────────────
    do_actions_taken = fields.Text('Actions Réalisées')
    do_actual_value = fields.Float('Valeur Réelle Mesurée')
    do_start_date = fields.Datetime('Date Début Réalisation')
    do_end_date = fields.Datetime('Date Fin Réalisation')

    # ─── CHECK ───────────────────────────────────────────────────
    check_variance = fields.Float('Écart (Cible - Réel)',
                                  compute='_compute_check_metrics', store=True)
    check_variance_pct = fields.Float("Écart (%)",
                                      compute='_compute_check_metrics', store=True)
    check_realization_pct = fields.Float('Taux de Réalisation (%)',
                                         compute='_compute_check_metrics', store=True)
    check_status = fields.Selection([
        ('success', 'Réussi'),
        ('partial', 'Partiel'),
        ('failed', 'Échoué'),
    ], 'Statut Vérification', compute='_compute_check_metrics', store=True)
    check_observations = fields.Text('Observations')
    check_root_cause = fields.Text('Cause Racine (si écart)')

    # ─── ACT ─────────────────────────────────────────────────────
    act_corrective_actions = fields.Text('Actions Correctives')
    act_lessons_learned = fields.Text('Leçons Apprises')
    act_next_cycle_id = fields.Many2one('cement.pdca.cycle', 'Cycle Suivant')
    act_standardization = fields.Text('Standardisation',
                                      help="Comment intégrer ces améliorations dans les standards ?")

    # ─── KPI Entries Linked ──────────────────────────────────────
    hour_entry_ids = fields.One2many('cement.kpi.hour.entry', 'pdca_cycle_id',
                                     'KPI Horaires Liés')
    event_entry_ids = fields.One2many('cement.kpi.event.entry', 'pdca_cycle_id',
                                      'KPI Événementiels Liés')
    hour_entry_count = fields.Integer(compute='_compute_entry_counts')
    event_entry_count = fields.Integer(compute='_compute_entry_counts')

    @api.depends('hour_entry_ids', 'event_entry_ids')
    def _compute_entry_counts(self):
        for rec in self:
            rec.hour_entry_count = len(rec.hour_entry_ids)
            rec.event_entry_count = len(rec.event_entry_ids)

    @api.depends('plan_target_value', 'do_actual_value')
    def _compute_check_metrics(self):
        for rec in self:
            target = rec.plan_target_value or 0.0
            actual = rec.do_actual_value or 0.0
            rec.check_variance = target - actual
            rec.check_variance_pct = ((actual - target) / target * 100) \
                if target else 0.0
            rec.check_realization_pct = (actual / target * 100) if target else 0.0
            if rec.check_realization_pct >= 95:
                rec.check_status = 'success'
            elif rec.check_realization_pct >= 70:
                rec.check_status = 'partial'
            else:
                rec.check_status = 'failed'

    # ─── Workflow Actions ────────────────────────────────────────
    @api.multi
    def action_start_do(self):
        for rec in self:
            if not rec.plan_objective or not rec.plan_target_value:
                raise ValidationError(
                    "Veuillez compléter l'objectif et la valeur cible avant de démarrer la phase DO.")
            rec.write({
                'state': 'do',
                'do_start_date': fields.Datetime.now(),
            })

    @api.multi
    def action_start_check(self):
        for rec in self:
            if not rec.do_actions_taken:
                raise ValidationError(
                    "Veuillez décrire les actions réalisées avant de passer au CHECK.")
            rec.write({
                'state': 'check',
                'do_end_date': fields.Datetime.now(),
            })

    @api.multi
    def action_start_act(self):
        self.write({'state': 'act'})

    @api.multi
    def action_done(self):
        self.write({'state': 'done'})

    @api.multi
    def action_cancel(self):
        self.write({'state': 'cancelled'})

    @api.multi
    def action_reset(self):
        self.write({'state': 'plan'})

    @api.multi
    def action_create_next_cycle(self):
        self.ensure_one()
        new = self.copy({
            'name': self.env['ir.sequence'].next_by_code('cement.pdca.cycle') or 'PDCA/NEW',
            'title': '%s (suite)' % self.title,
            'state': 'plan',
            'date_start': fields.Date.today(),
            'plan_target_value': self.do_actual_value,
            'do_actual_value': 0.0,
        })
        self.act_next_cycle_id = new.id
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'cement.pdca.cycle',
            'res_id': new.id,
            'view_mode': 'form',
            'target': 'current',
        }
