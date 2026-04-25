from odoo import models, fields, api


class CementLine(models.Model):
    _name = 'cement.line'
    _description = 'Ligne de Production'
    _rec_name = 'name'

    name = fields.Char('Nom', required=True)
    code = fields.Char('Code', required=True)
    active = fields.Boolean(default=True)
    zone_ids = fields.One2many('cement.zone', 'line_id', 'Zones')
    equipment_ids = fields.One2many('cement.equipment', 'line_id', 'Équipements')
    color = fields.Integer('Couleur')
    description = fields.Text('Description')


class CementZone(models.Model):
    _name = 'cement.zone'
    _description = 'Zone de Production'

    name = fields.Char('Nom', required=True)
    code = fields.Char('Code', required=True)
    line_id = fields.Many2one('cement.line', 'Ligne', required=True, ondelete='cascade')
    zone_type = fields.Selection([
        ('cru', 'Zone Cru (Broyage Matières Premières)'),
        ('cuisson', 'Zone Cuisson (Four / Clinkerisation)'),
        ('ciment', 'Zone Ciment (Broyage Ciment)'),
        ('stockage', 'Zone Stockage / Expédition'),
    ], 'Type de Zone', required=True)
    equipment_ids = fields.One2many('cement.equipment', 'zone_id', 'Équipements')
    active = fields.Boolean(default=True)


class CementEquipment(models.Model):
    _name = 'cement.equipment'
    _description = 'Équipement Industriel'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char('Nom', required=True)
    code = fields.Char('Code', required=True)
    line_id = fields.Many2one('cement.line', 'Ligne', required=True)
    zone_id = fields.Many2one('cement.zone', 'Zone', required=True)
    equipment_type = fields.Selection([
        ('ball_mill_cru', 'Broyeur Cru (Ball Mill)'),
        ('vrm', 'Broyeur Vertical (VRM)'),
        ('kiln', 'Four Rotatif (Kiln)'),
        ('ball_mill_ciment', 'Broyeur Ciment (Ball Mill)'),
        ('cooler', 'Refroidisseur Clinker'),
        ('crusher', 'Concasseur'),
        ('elevator', 'Élévateur'),
        ('separator', 'Séparateur'),
        ('filter', 'Filtre / Dépoussiéreur'),
        ('other', 'Autre'),
    ], "Type d'Équipement", required=True)
    theoretical_capacity = fields.Float('Capacité Théorique (t/h)', digits=(10, 2))
    silo_ids = fields.Many2many('cement.silo', string='Silos de Sortie')
    product_ids = fields.Many2many('product.product', string='Produits Finis Associés')
    active = fields.Boolean(default=True)

    # Inverse of cement.event.equipment_id — needed for @api.depends trigger
    event_ids = fields.One2many('cement.event', 'equipment_id', 'Événements')

    # Stored KPI fields — recomputed from validated events
    mtbf = fields.Float('MTBF (h)', compute='_compute_kpis', store=True)
    mttr = fields.Float('MTTR (h)', compute='_compute_kpis', store=True)
    total_failures = fields.Integer('Nombre de Pannes', compute='_compute_kpis', store=True)
    total_downtime = fields.Float('Temps Arrêt Total (h)', compute='_compute_kpis', store=True)
    availability_rate = fields.Float('Taux Disponibilité (%)', compute='_compute_kpis', store=True)

    @api.depends(
        'event_ids.event_type',
        'event_ids.duration_hours',
        'event_ids.register_id.state',
    )
    def _compute_kpis(self):
        failure_codes = ['IM', 'IE', 'IA']
        for rec in self:
            events = self.env['cement.event'].search([
                ('equipment_id', '=', rec.id),
                ('event_type', '=', 'arret'),
                ('register_id.state', 'in', ['validated', 'report_generated']),
            ])
            failures = events.filtered(
                lambda e: e.stop_type and e.stop_type.code in failure_codes
            )
            n_failures = len(failures)
            total_repair = sum(failures.mapped('duration_hours'))
            total_all_downtime = sum(events.mapped('duration_hours'))

            registers = self.env['cement.register'].search([
                ('equipment_ids', 'in', [rec.id]),
                ('state', 'in', ['validated', 'report_generated']),
            ])
            total_operating = sum(r.operating_hours for r in registers)

            rec.total_failures = n_failures
            rec.total_downtime = total_all_downtime
            rec.mtbf = (total_operating / n_failures) if n_failures > 0 else 0.0
            rec.mttr = (total_repair / n_failures) if n_failures > 0 else 0.0
            shift_hours = max(total_operating + total_all_downtime, 1)
            rec.availability_rate = ((shift_hours - total_all_downtime) / shift_hours) * 100


class CementSilo(models.Model):
    _name = 'cement.silo'
    _description = 'Silo de Stockage'

    name = fields.Char('Nom', required=True)
    code = fields.Char('Code', required=True)
    line_id = fields.Many2one('cement.line', 'Ligne')
    product_id = fields.Many2one('product.product', 'Produit Fini Stocké')
    capacity_tonnes = fields.Float('Capacité (tonnes)', digits=(10, 2))
    warning_threshold_pct = fields.Float('Seuil Alerte (%)', default=85.0)
    active = fields.Boolean(default=True)

    # Inverse of cement.stock.entry.silo_id — drives _compute_current_stock
    stock_entry_ids = fields.One2many('cement.stock.entry', 'silo_id', 'Saisies Stock')

    current_stock = fields.Float(
        'Stock Actuel (tonnes)', compute='_compute_current_stock', store=True)
    fill_percentage = fields.Float(
        'Remplissage (%)', compute='_compute_current_stock', store=True)
    state = fields.Selection([
        ('normal', 'Normal'),
        ('warning', 'Alerte Stock Plein'),
        ('full', 'Stock Plein'),
    ], compute='_compute_current_stock', store=True)

    @api.depends('stock_entry_ids.stock_end_tonnes')
    def _compute_current_stock(self):
        for rec in self:
            last_register = self.env['cement.register'].search([
                ('state', 'in', ['validated', 'report_generated']),
                ('stock_entry_ids.silo_id', '=', rec.id),
            ], order='date desc, shift_type desc', limit=1)
            last_entry = last_register.stock_entry_ids.filtered(
                lambda e: e.silo_id.id == rec.id)[:1]
            stock = last_entry.stock_end_tonnes if last_entry else 0.0
            rec.current_stock = stock
            pct = (stock / rec.capacity_tonnes * 100) if rec.capacity_tonnes > 0 else 0.0
            rec.fill_percentage = pct
            if pct >= 100:
                rec.state = 'full'
            elif pct >= rec.warning_threshold_pct:
                rec.state = 'warning'
            else:
                rec.state = 'normal'


class CementIncidentType(models.Model):
    _name = 'cement.incident.type'
    _description = "Type d'Arrêt / Incident"

    code = fields.Char('Code', required=True)
    name = fields.Char('Libellé', required=True)
    category = fields.Selection([
        ('programmed', 'Arrêt Programmé'),
        ('maintenance', 'Maintenance'),
        ('incident', 'Incident'),
        ('process', 'Process'),
        ('external', 'Externe'),
        ('stock', 'Stock'),
    ], 'Catégorie', required=True)
    requires_description = fields.Boolean('Description Obligatoire')
    requires_dropdown = fields.Boolean('Sous-catégorie Obligatoire')
    color = fields.Integer('Couleur')
