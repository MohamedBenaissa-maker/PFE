🏭 MASTER DEVELOPMENT PROMPT
Odoo 11 Custom Module — Système de Gestion des Registres de Production (Cimenterie)
PFE – Génie des Données | Prompt complet & auto-suffisant pour génération de code

0. MISSION STATEMENT
   Build a fully functional Odoo 11 custom addon module named cement_production_register that digitizes and automates the shift production registers (registres de poste) of a two-line cement factory. The module must extend Odoo 11's existing mrp (Manufacturing) module, integrate with stock, mail, hr, and base, and introduce advanced KPI dashboards, automated PDF reporting, OEE tracking, MTBF/MTTR analytics, and a shift rotation scheduler.

The module must be production-ready, installable via Odoo's module manager, and follow Odoo 11 coding standards (Python 3, ORM v8/v9 style, QWeb reports, access groups via CSV).

1. TECHNICAL STACK & CONSTRAINTS
   Item
   Specification
   Odoo version
   11.0 (Community or Enterprise)
   Python
   3.5+
   Database
   PostgreSQL
   Frontend
   OWL not required — use standard Odoo 11 JS widgets
   PDF Engine
   wkhtmltopdf via QWeb (ir.actions.report)
   Dependencies
   base, mail, mrp, stock, hr, board
   Module technical name
   cement_production_register
   Module display name
   "Registre de Production Cimenterie"
   Version
   11.0.1.0.0

2. COMPLETE FILE STRUCTURE
   cement_production_register/

├── **init**.py

├── **manifest**.py

│

├── models/

│ ├── **init**.py

│ ├── cement_config.py # Lines, Zones, Equipment, Silos, Incident Types

│ ├── cement_shift_group.py # Shift groups & rotation schedule

│ ├── cement_register.py # Core shift register (main model)

│ ├── cement_event.py # Machine events (stops, starts, etc.)

│ ├── cement_production.py # Production & stock entries

│ ├── cement_consigne.py # Shift instructions/consignes

│ ├── cement_daily_report.py # Daily consolidated report

│ └── cement_kpi.py # OEE / MTBF / MTTR computed analytics

│

├── views/

│ ├── cement_config_views.xml

│ ├── cement_shift_views.xml

│ ├── cement_register_views.xml

│ ├── cement_event_views.xml

│ ├── cement_production_views.xml

│ ├── cement_daily_report_views.xml

│ ├── cement_kpi_dashboard_views.xml

│ └── cement_menu.xml

│

├── wizard/

│ ├── **init**.py

│ ├── report_daily_wizard.py

│ └── shift_rotation_wizard.py

│

├── report/

│ ├── cement_register_report.xml # ir.actions.report declaration

│ ├── cement_register_report_template.xml # QWeb HTML/PDF template

│ ├── cement_daily_report.xml

│ └── cement_daily_report_template.xml

│

├── security/

│ ├── cement_security.xml # res.groups definitions

│ └── ir.model.access.csv # model-level CRUD permissions

│

├── data/

│ ├── cement_lines_data.xml # Pre-load Ligne 1 & 2, zones, equipment

│ ├── cement_incident_types_data.xml

│ └── cement_shift_schedule_data.xml

│

└── static/

    └── description/

        └── icon.png

3.  MODULE MANIFEST (**manifest**.py)
    {

        'name': 'Registre de Production Cimenterie',

        'version': '11.0.1.0.0',

        'summary': 'Gestion numérique des registres de poste pour cimenterie',

        'description': """

            Module de gestion des registres de production pour cimenterie.

            - Suivi des postes (matin, après-midi, nuit)

            - Gestion des événements machines (arrêts, démarrages, incidents)

            - Saisie production et stocks par silo

            - Calcul OEE, MTBF, MTTR par équipement

            - Génération automatique de rapports PDF journaliers

            - Tableau de bord KPI temps réel

            - Planification des rotations de groupes

        """,

        'author': 'PFE Data Engineering',

        'category': 'Manufacturing',

        'depends': ['base', 'mail', 'mrp', 'stock', 'hr', 'board'],

        'data': [

            'security/cement_security.xml',

            'security/ir.model.access.csv',

            'data/cement_lines_data.xml',

            'data/cement_incident_types_data.xml',

            'data/cement_shift_schedule_data.xml',

            'views/cement_config_views.xml',

            'views/cement_shift_views.xml',

            'views/cement_register_views.xml',

            'views/cement_event_views.xml',

            'views/cement_production_views.xml',

            'views/cement_daily_report_views.xml',

            'views/cement_kpi_dashboard_views.xml',

            'views/cement_menu.xml',

            'report/cement_register_report.xml',

            'report/cement_register_report_template.xml',

            'report/cement_daily_report.xml',

            'report/cement_daily_report_template.xml',

            'wizard/report_daily_wizard_view.xml',

            'wizard/shift_rotation_wizard_view.xml',

        ],

        'installable': True,

        'application': True,

        'auto_install': False,

}

4. SECURITY GROUPS (security/cement_security.xml)
   Define 5 groups inheriting from base.group_user:

<record id="group_cement_operator" model="res.groups">

    <field name="name">Opérateur</field>

    <field name="category_id" ref="base.module_category_manufacturing"/>

</record>

<record id="group_cement_chef_poste" model="res.groups">

    <field name="name">Chef de Poste</field>

    <field name="implied_ids" eval="[(4, ref('group_cement_operator'))]"/>

</record>

<record id="group_cement_chef_service" model="res.groups">

    <field name="name">Chef de Service</field>

    <field name="implied_ids" eval="[(4, ref('group_cement_chef_poste'))]"/>

</record>

<record id="group_cement_chef_departement" model="res.groups">

    <field name="name">Chef de Département</field>

    <field name="implied_ids" eval="[(4, ref('group_cement_chef_service'))]"/>

</record>

<record id="group_cement_admin" model="res.groups">

    <field name="name">Administrateur Cimenterie</field>

    <field name="implied_ids" eval="[(4, ref('group_cement_chef_departement'))]"/>

</record>
Access Matrix (ir.model.access.csv)
Model
Operator
Chef Poste
Chef Service
Chef Dept
Admin
cement.line
R
R
CRUD
R
CRUD
cement.zone
R
R
CRUD
R
CRUD
cement.equipment
R
R
CRUD
R
CRUD
cement.silo
R
R
CRUD
R
CRUD
cement.shift.group
R
R
CRUD
R
CRUD
cement.shift.rotation
R
R
CRUD
R
CRUD
cement.register
CR
CRUD
CRUD
R
CRUD
cement.event
CR
CRUD
CRUD
R
CRUD
cement.production.entry
CR
CRUD
CRUD
R
CRUD
cement.stock.entry
CR
CRUD
CRUD
R
CRUD
cement.consigne
R
CRUD
CRUD
R
CRUD
cement.daily.report
R
R
R
R
CRUD
cement.kpi.equipment
R
R
R
R
CRUD

5.  COMPLETE DATA MODELS
    5.1 cement.line (Production Lines)
    class CementLine(models.Model):

        _name = 'cement.line'

        _description = 'Ligne de Production'

        _rec_name = 'name'

        name = fields.Char('Nom', required=True)          # "Ligne 1", "Ligne 2"

        code = fields.Char('Code', required=True)          # "L1", "L2"

        active = fields.Boolean(default=True)

        zone_ids = fields.One2many('cement.zone', 'line_id', 'Zones')

        equipment_ids = fields.One2many('cement.equipment', 'line_id', 'Équipements')

        color = fields.Integer('Couleur')

        description = fields.Text('Description')

    5.2 cement.zone (Production Zones)
    class CementZone(models.Model):

        _name = 'cement.zone'

        _description = 'Zone de Production'

        name = fields.Char('Nom', required=True)       # "Zone Cru", "Zone Ciment", "Zone Cuisson"

        code = fields.Char('Code', required=True)       # "CRU", "CIM", "CUI"

        line_id = fields.Many2one('cement.line', 'Ligne', required=True, ondelete='cascade')

        zone_type = fields.Selection([

            ('cru', 'Zone Cru (Broyage Matières Premières)'),

            ('cuisson', 'Zone Cuisson (Four / Clinkerisation)'),

            ('ciment', 'Zone Ciment (Broyage Ciment)'),

            ('stockage', 'Zone Stockage / Expédition'),

        ], 'Type de Zone', required=True)

        equipment_ids = fields.One2many('cement.equipment', 'zone_id', 'Équipements')

        active = fields.Boolean(default=True)

    5.3 cement.equipment (Machines / Equipment)
    class CementEquipment(models.Model):

        _name = 'cement.equipment'

        _description = 'Équipement Industriel'

        _inherit = ['mail.thread', 'mail.activity.mixin']

        name = fields.Char('Nom', required=True)

        # e.g. "BC1", "BC2", "BC3", "VRM1", "VRM2", "Four L1", "BK1 L1", etc.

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

        ], 'Type d\'Équipement', required=True)

        theoretical_capacity = fields.Float('Capacité Théorique (t/h)', digits=(10,2))

        silo_ids = fields.Many2many('cement.silo', string='Silos de Sortie')

        product_ids = fields.Many2many('product.product', string='Produits Finis Associés')

        active = fields.Boolean(default=True)

        # KPI fields (computed and stored)

        mtbf = fields.Float('MTBF (h)', compute='_compute_kpis', store=True)

        mttr = fields.Float('MTTR (h)', compute='_compute_kpis', store=True)

        total_failures = fields.Integer('Nombre de Pannes', compute='_compute_kpis', store=True)

        total_downtime = fields.Float('Temps Arrêt Total (h)', compute='_compute_kpis', store=True)

        availability_rate = fields.Float('Taux Disponibilité (%)', compute='_compute_kpis', store=True)

        @api.depends('event_ids.event_type', 'event_ids.duration_hours', 'event_ids.state')

        def _compute_kpis(self):

            """

            Recompute MTBF, MTTR, availability from all validated events on this equipment.

            MTBF = Total operating time / Number of mechanical or electrical failures

            MTTR = Total repair downtime / Number of repairs

            """

            for rec in self:

                events = self.env['cement.event'].search([

                    ('equipment_id', '=', rec.id),

                    ('event_type', '=', 'arret'),

                    ('register_id.state', 'in', ['validated', 'report_generated']),

                ])

                failure_types = ['IM', 'IE', 'IA']

                failures = events.filtered(lambda e: e.stop_type in failure_types)

                n_failures = len(failures)

                total_repair = sum(failures.mapped('duration_hours'))

                total_all_downtime = sum(events.mapped('duration_hours'))

                # Operating time estimate from validated registers

                registers = self.env['cement.register'].search([

                    ('equipment_ids', 'in', rec.id),

                    ('state', 'in', ['validated', 'report_generated']),

                ])

                total_operating = sum(r.operating_hours for r in registers)

                rec.total_failures = n_failures

                rec.total_downtime = total_all_downtime

                rec.mtbf = (total_operating / n_failures) if n_failures > 0 else 0.0

                rec.mttr = (total_repair / n_failures) if n_failures > 0 else 0.0

                shift_hours = max(total_operating + total_all_downtime, 1)

                rec.availability_rate = ((shift_hours - total_all_downtime) / shift_hours) * 100

    5.4 cement.silo (Storage Silos)
    class CementSilo(models.Model):

        _name = 'cement.silo'

        _description = 'Silo de Stockage'

        name = fields.Char('Nom', required=True)          # "Silo 1 CEM I", "Silo 2 CEM II"

        code = fields.Char('Code', required=True)

        line_id = fields.Many2one('cement.line', 'Ligne')

        product_id = fields.Many2one('product.product', 'Produit Fini Stocké')

        capacity_tonnes = fields.Float('Capacité (tonnes)', digits=(10,2))

        warning_threshold_pct = fields.Float('Seuil Alerte (%)', default=85.0)

        current_stock = fields.Float('Stock Actuel (tonnes)', compute='_compute_current_stock', store=True)

        fill_percentage = fields.Float('Remplissage (%)', compute='_compute_current_stock', store=True)

        state = fields.Selection([

            ('normal', 'Normal'),

            ('warning', 'Alerte Stock Plein'),

            ('full', 'Stock Plein'),

        ], compute='_compute_current_stock', store=True)

        active = fields.Boolean(default=True)

        @api.depends('stock_entry_ids.stock_end_tonnes')

        def _compute_current_stock(self):

            for rec in self:

                last_entry = self.env['cement.stock.entry'].search([

                    ('silo_id', '=', rec.id),

                    ('register_id.state', 'in', ['validated', 'report_generated']),

                ], order='register_id.date desc, register_id.shift_type desc', limit=1)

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

    5.5 cement.incident.type (Stop/Event Type Reference)
    class CementIncidentType(models.Model):

        _name = 'cement.incident.type'

        _description = 'Type d\'Arrêt / Incident'

        code = fields.Char('Code', required=True)      # AP, PM, IM, IE, IA, IPF, ArrP, EU, EA, SP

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

        color = fields.Integer('Couleur')  # for kanban display

# Pre-load in data/cement_incident_types_data.xml:

# AP | Arrêt Programmé | programmed

# PM | Planifier Maintenance | maintenance

# IM | Incident Mécanique | incident | requires_dropdown=True

# IE | Incident Électrique | incident | requires_dropdown=True

# IA | Incident Automatisme | incident | requires_dropdown=True

# IPF | Incident Process Fabrication| process | requires_dropdown=True

# ArrP| Arrêt Procédé | process

# EU | Externe Usine | external | requires_description=True

# EA | Externe Atelier | external | requires_description=True

# SP | Stock Plein | stock

5.6 cement.shift.group (Shift Groups A, B, C, D)
class CementShiftGroup(models.Model):

    _name = 'cement.shift.group'

    _description = 'Groupe de Quart'

    name = fields.Char('Nom du Groupe', required=True)    # "Groupe A", "Groupe B", etc.

    code = fields.Char('Code', required=True)              # A, B, C, D

    chef_poste_id = fields.Many2one('hr.employee', 'Chef de Poste Principal')

    operator_ids = fields.Many2many('hr.employee', string='Opérateurs')

    color = fields.Integer('Couleur Kanban', default=0)

    active = fields.Boolean(default=True)

    rotation_ids = fields.One2many('cement.shift.rotation', 'group_id', 'Planning Rotations')

5.7 cement.shift.rotation (9-Day Rotation Schedule)
class CementShiftRotation(models.Model):

    _name = 'cement.shift.rotation'

    _description = 'Rotation de Poste'

    _order = 'date asc'

    group_id = fields.Many2one('cement.shift.group', 'Groupe', required=True, ondelete='cascade')

    date = fields.Date('Date', required=True)

    shift_type = fields.Selection([

        ('matin', 'Matin (06h00 - 14h00)'),

        ('apres_midi', 'Après-Midi (14h00 - 22h00)'),

        ('nuit', 'Nuit (22h00 - 06h00)'),

        ('repos', 'Repos'),

    ], 'Type de Poste', required=True)

    line_id = fields.Many2one('cement.line', 'Ligne Affectée')

    register_id = fields.Many2one('cement.register', 'Registre Lié', readonly=True)

    _sql_constraints = [

        ('unique_group_date', 'UNIQUE(group_id, date)',

         'Un groupe ne peut avoir qu\'un seul poste par jour.')

    ]

5.8 cement.register (MAIN MODEL — Core Shift Register)
This is the central model of the entire module.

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

    # ─── Computed KPIs ──────────────────────────────────────────

    total_production = fields.Float('Production Totale (tonnes)',

                                     compute='_compute_kpis', store=True, digits=(12,2))

    total_downtime_hours = fields.Float('Temps Arrêt Total (h)',

                                         compute='_compute_kpis', store=True, digits=(6,2))

    operating_hours = fields.Float('Heures Fonctionnement',

                                    compute='_compute_kpis', store=True, digits=(6,2))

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

        return super().create(vals)

    @api.depends('production_entry_ids.quantity_produced',

                 'event_ids.duration_hours', 'event_ids.event_type',

                 'shift_start', 'shift_end')

    def _compute_kpis(self):

        for rec in self:

            rec.total_production = sum(

                rec.production_entry_ids.mapped('quantity_produced'))

            stop_events = rec.event_ids.filtered(lambda e: e.event_type == 'arret')

            rec.total_downtime_hours = sum(stop_events.mapped('duration_hours'))

            shift_dur = 8.0  # default

            if rec.shift_start and rec.shift_end:

                delta = fields.Datetime.from_string(rec.shift_end) - \

                        fields.Datetime.from_string(rec.shift_start)

                shift_dur = delta.total_seconds() / 3600.0

            rec.operating_hours = max(shift_dur - rec.total_downtime_hours, 0.0)

            rec.availability_rate = (rec.operating_hours / shift_dur * 100) if shift_dur > 0 else 0.0

            # OEE = Availability × Performance × Quality

            # Performance = actual production / (theoretical capacity × operating hours)

            theoretical = sum(

                e.theoretical_capacity for e in rec.equipment_ids if e.theoretical_capacity > 0)

            theoretical_total = theoretical * rec.operating_hours

            performance = (rec.total_production / theoretical_total * 100) \

                if theoretical_total > 0 else 100.0

            quality = 100.0  # No rejects tracked → assume 100% quality for now

            rec.oee = (rec.availability_rate / 100) * (min(performance, 100) / 100) * \

                      (quality / 100) * 100

    # ─── Workflow Actions ────────────────────────────────────────

    @api.multi

    def action_start(self):

        """Operator starts the shift register."""

        self.write({'state': 'in_progress'})

    @api.multi

    def action_submit_validation(self):

        """Operator submits to Chef de Poste for validation."""

        self._validate_before_submit()

        self.write({'state': 'chef_validation'})

    @api.multi

    def action_chef_validate(self):

        """Chef de Poste validates the register."""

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

        """Business rule validations before submission."""

        for rec in self:

            # Rule 1: At least one production entry required

            if not rec.production_entry_ids:

                raise ValidationError(

                    "Veuillez saisir au moins une entrée de production avant de soumettre.")

            # Rule 2: No empty quantity

            empty_qty = rec.production_entry_ids.filtered(

                lambda p: not p.quantity_produced and p.equipment_id.zone_id.zone_type == 'ciment')

            if empty_qty:

                raise ValidationError(

                    f"Quantité manquante pour : "

                    f"{', '.join(empty_qty.mapped('equipment_id.name'))}")

            # Rule 3: Check time overlaps on same equipment

            self._check_time_overlaps()

    def _check_time_overlaps(self):

        """Detect overlapping events on the same equipment."""

        for rec in self:

            events_by_equip = {}

            for ev in rec.event_ids.filtered(

                    lambda e: e.event_type == 'arret' and e.start_datetime and e.end_datetime):

                equip_id = ev.equipment_id.id

                events_by_equip.setdefault(equip_id, []).append(ev)

            for equip_id, evs in events_by_equip.items():

                evs_sorted = sorted(evs, key=lambda e: e.start_datetime)

                for i in range(len(evs_sorted) - 1):

                    if evs_sorted[i].end_datetime > evs_sorted[i+1].start_datetime:

                        raise ValidationError(

                            f"Chevauchement d'horaires détecté sur {evs_sorted[i].equipment_id.name} "

                            f"entre {evs_sorted[i].start_datetime} et {evs_sorted[i+1].start_datetime}.")

    def _check_completeness(self):

        """Chef de Poste completeness check."""

        for rec in self:

            if not rec.chef_poste_id:

                raise ValidationError("Le Chef de Poste doit être renseigné.")

            for stock_entry in rec.stock_entry_ids:

                if stock_entry.stock_end_tonnes is False or stock_entry.stock_end_tonnes < 0:

                    raise ValidationError(

                        f"Stock fin de poste manquant pour silo {stock_entry.silo_id.name}.")

    def _check_daily_report_trigger(self):

        """After validating, check if all 3 shifts of the day are validated → generate daily report."""

        for rec in self:

            day_registers = self.search([

                ('date', '=', rec.date),

                ('line_id', '=', rec.line_id.id),

                ('state', 'in', ['validated', 'report_generated']),

            ])

            validated_shifts = set(day_registers.mapped('shift_type'))

            all_shifts = {'matin', 'apres_midi', 'nuit'}

            if all_shifts.issubset(validated_shifts):

                self._generate_daily_report(rec.date, rec.line_id)

    def _generate_daily_report(self, date, line):

        """Create or update the daily consolidated report."""

        existing = self.env['cement.daily.report'].search([

            ('date', '=', date), ('line_id', '=', line.id)])

        if not existing:

            report = self.env['cement.daily.report'].create({

                'date': date,

                'line_id': line.id,

            })

            report._compute_daily_totals()

            report.action_generate_pdf()

5.9 cement.event (Machine Events)
class CementEvent(models.Model):

    _name = 'cement.event'

    _description = 'Événement Machine'

    _order = 'start_datetime asc'

    register_id = fields.Many2one('cement.register', 'Registre', required=True,

                                   ondelete='cascade')

    equipment_id = fields.Many2one('cement.equipment', 'Équipement', required=True,

                                    domain="[('line_id','=', parent.line_id)]")

    event_type = fields.Selection([

        ('arret', '🔴 Arrêt'),

        ('demarrage', '🟢 Démarrage'),

        ('delestage', '🟡 Délestage'),

        ('en_service', '🔵 En Service (Reprise)'),

        ('renassage', '🟣 Rénassage (Changement Type Ciment)'),

        ('vidange', '⚪ Vidange'),

    ], 'Type d\'Événement', required=True)

    # ─── Common Fields ───────────────────────────────────────────

    start_datetime = fields.Datetime('Date/Heure Début', required=True)

    end_datetime = fields.Datetime('Date/Heure Fin')   # Not required for démarrage

    duration_hours = fields.Float('Durée (h)', compute='_compute_duration', store=True)

    # ─── ARRET specific ──────────────────────────────────────────

    stop_type = fields.Many2one('cement.incident.type', 'Type d\'Arrêt')

    incident_sub_type = fields.Selection([

        # For IM (Incident Mécanique)

        ('palier', 'Palier'),

        ('roulement', 'Roulement'),

        ('accouplement', 'Accouplement'),

        ('blindage', 'Blindage'),

        ('tuyauterie', 'Tuyauterie'),

        ('vanne', 'Vanne'),

        ('pompe', 'Pompe'),

        ('ventilateur', 'Ventilateur'),

        ('reducteur', 'Réducteur'),

        # For IE (Incident Électrique)

        ('moteur', 'Moteur'),

        ('variateur', 'Variateur'),

        ('transformateur', 'Transformateur'),

        ('cable', 'Câble / Connexion'),

        ('contacteur', 'Contacteur / Disjoncteur'),

        # For IA (Incident Automatisme)

        ('capteur', 'Capteur / Sonde'),

        ('automate', 'Automate / PLC'),

        ('reseau', 'Réseau Communication'),

        ('interface', 'Interface Opérateur (IHM)'),

        # For IPF (Incident Process)

        ('surchauffe', 'Surchauffe'),

        ('blocage', 'Blocage Matière'),

        ('colmatage', 'Colmatage'),

        ('vibrations', 'Vibrations Excessives'),

        ('qualite', 'Non-Conformité Qualité'),

    ], 'Sous-Type Incident')

    description = fields.Text('Description / Cause')

    # ─── DEMARRAGE / EN SERVICE specific ─────────────────────────

    storage_location_id = fields.Many2one('cement.silo', 'Silo de Stockage Sortie')

    product_out_id = fields.Many2one('product.product', 'Type Produit en Sortie')

    # ─── DELESTAGE specific ───────────────────────────────────────

    delestage_type = fields.Selection([

        ('total', 'Délestage Total'),

        ('partiel', 'Délestage Partiel'),

    ], 'Type Délestage')

    # ─── RENASSAGE specific ───────────────────────────────────────

    product_before = fields.Many2one('product.product', 'Produit Avant Rénassage')

    product_after = fields.Many2one('product.product', 'Produit Après Rénassage')

    renassage_qty_finale = fields.Float('Quantité Finale Avant Changement (tonnes)', digits=(10,2))

    # ─── VIDANGE specific ────────────────────────────────────────

    vidange_cause = fields.Text('Cause Vidange')

    # ─── Maintenance Integration ─────────────────────────────────

    maintenance_request_id = fields.Many2one('maintenance.request', 'Bon de Travail Lié',

                                              readonly=True)

    @api.depends('start_datetime', 'end_datetime')

    def _compute_duration(self):

        for rec in self:

            if rec.start_datetime and rec.end_datetime:

                delta = fields.Datetime.from_string(rec.end_datetime) - \

                        fields.Datetime.from_string(rec.start_datetime)

                rec.duration_hours = delta.total_seconds() / 3600.0

            else:

                rec.duration_hours = 0.0

    @api.constrains('product_before', 'product_after', 'event_type')

    def _check_renassage_rule(self):

        """

        Rénassage Business Rule:

        R → N : AUTORISÉ (downgrade de qualité supérieure vers normale)

        N → R : INTERDIT  (upgrade interdit sans vidange préalable)

        Product codes ending in 'R' = Résistance Rapide (premium)

        Product codes ending in 'N' = Normal

        """

        for rec in self:

            if rec.event_type == 'renassage' and rec.product_before and rec.product_after:

                before_code = (rec.product_before.default_code or '').upper()

                after_code = (rec.product_after.default_code or '').upper()

                before_is_N = before_code.endswith('N')

                after_is_R = after_code.endswith('R')

                if before_is_N and after_is_R:

                    raise ValidationError(

                        "⛔ Rénassage INTERDIT : Passage N → R non autorisé.\n"

                        "La qualité R ne peut être produite qu'après vidange complète du broyeur.\n"

                        "Veuillez créer un événement Vidange avant ce changement de type.")

    @api.constrains('end_datetime', 'start_datetime')

    def _check_datetime_order(self):

        for rec in self:

            if rec.start_datetime and rec.end_datetime:

                if rec.end_datetime <= rec.start_datetime:

                    raise ValidationError(

                        "L'heure de fin doit être postérieure à l'heure de début.")

    @api.constrains('stop_type', 'description', 'incident_sub_type')

    def _check_stop_required_fields(self):

        for rec in self:

            if rec.event_type == 'arret' and rec.stop_type:

                if rec.stop_type.requires_dropdown and not rec.incident_sub_type:

                    raise ValidationError(

                        f"Le type d'arrêt '{rec.stop_type.name}' exige la sélection "

                        f"d'une sous-catégorie d'incident.")

                if rec.stop_type.requires_description and not rec.description:

                    raise ValidationError(

                        f"Le type d'arrêt '{rec.stop_type.name}' exige une description obligatoire.")

            if rec.event_type == 'vidange' and not rec.vidange_cause:

                raise ValidationError("La cause de vidange est obligatoire.")

    @api.onchange('stop_type')

    def _onchange_stop_type(self):

        """Automatically create maintenance request for mechanical/electrical incidents."""

        if self.stop_type and self.stop_type.code in ['IM', 'IE', 'IA']:

            return {

                'warning': {

                    'title': '🔧 Incident Technique Détecté',

                    'message': (

                        f"Un incident de type '{self.stop_type.name}' a été enregistré.\n"

                        "Souhaitez-vous créer automatiquement un bon de travail maintenance ?"

                        "\n(Cliquez sur 'Créer BT Maintenance' après la sauvegarde.)"

                    )

                }

            }

    @api.multi

    def action_create_maintenance_request(self):

        """Create a maintenance.request linked to this incident event."""

        self.ensure_one()

        if not self.maintenance_request_id:

            mr = self.env['maintenance.request'].create({

                'name': f"[{self.stop_type.code}] {self.equipment_id.name} - "

                        f"{fields.Date.today()}",

                'equipment_id': self.equipment_id.id,  # If mrp.equipment linked

                'description': self.description or '',

                'maintenance_type': 'corrective',

            })

            self.maintenance_request_id = mr.id

        return {

            'type': 'ir.actions.act_window',

            'res_model': 'maintenance.request',

            'res_id': self.maintenance_request_id.id,

            'view_mode': 'form',

        }

5.10 cement.production.entry (Production Quantities)
class CementProductionEntry(models.Model):

    _name = 'cement.production.entry'

    _description = 'Saisie de Production'

    register_id = fields.Many2one('cement.register', 'Registre', required=True,

                                   ondelete='cascade')

    equipment_id = fields.Many2one('cement.equipment', 'Équipement', required=True)

    product_id = fields.Many2one('product.product', 'Produit Fabriqué', required=True)

    silo_id = fields.Many2one('cement.silo', 'Silo de Destination', required=True)

    # Time-based input

    operating_hours_input = fields.Float('Heures Fonctionnement (saisie)', digits=(6,2))

    downtime_hours_input = fields.Float('Heures Arrêt (saisie)', digits=(6,2))

    # Production quantities

    quantity_produced = fields.Float('Quantité Produite (tonnes)', digits=(12,2), required=True)

    quantity_start = fields.Float('Stock Début Poste (tonnes)', digits=(12,2))

    quantity_end = fields.Float('Stock Fin Poste (tonnes)', digits=(12,2))

    realisation = fields.Float('Réalisation (%)', compute='_compute_realisation', store=True)

    # Target

    target_quantity = fields.Float('Objectif (tonnes)', digits=(12,2))

    # Product change tracking

    product_changed = fields.Boolean('Changement Produit Détecté', default=False)

    quantity_before_change = fields.Float('Qté Finale Avant Changement (t)', digits=(12,2))

    @api.depends('quantity_produced', 'target_quantity')

    def _compute_realisation(self):

        for rec in self:

            rec.realisation = (rec.quantity_produced / rec.target_quantity * 100) \

                if rec.target_quantity > 0 else 0.0

    @api.constrains('quantity_produced')

    def _check_quantity_not_negative(self):

        for rec in self:

            if rec.quantity_produced < 0:

                raise ValidationError("La quantité produite ne peut pas être négative.")

5.11 cement.stock.entry (End-of-Shift Silo Stock)
class CementStockEntry(models.Model):

    _name = 'cement.stock.entry'

    _description = 'Stock Fin de Poste par Silo'

    register_id = fields.Many2one('cement.register', 'Registre', required=True,

                                   ondelete='cascade')

    silo_id = fields.Many2one('cement.silo', 'Silo', required=True)

    product_id = fields.Many2one('product.product', 'Produit', related='silo_id.product_id',

                                  readonly=True)

    stock_start_tonnes = fields.Float('Stock Début Poste (t)', digits=(12,2))

    stock_end_tonnes = fields.Float('Stock Fin de Poste (t)', digits=(12,2), required=True)

    stock_difference = fields.Float('Variation (t)', compute='_compute_diff', store=True)

    @api.depends('stock_start_tonnes', 'stock_end_tonnes')

    def _compute_diff(self):

        for rec in self:

            rec.stock_difference = rec.stock_end_tonnes - rec.stock_start_tonnes

5.12 cement.consigne (Shift Instructions)
class CementConsigne(models.Model):

    _name = 'cement.consigne'

    _description = 'Consigne de Poste'

    _order = 'create_date desc'

    register_id = fields.Many2one('cement.register', 'Registre', required=True,

                                   ondelete='cascade')

    consigne_type = fields.Selection([

        ('safety', '🦺 Sécurité'),

        ('quality', '📊 Qualité'),

        ('production', '🏭 Production'),

        ('maintenance', '🔧 Maintenance'),

        ('handover', '🔄 Passation de Consigne'),

        ('other', '📋 Autre'),

    ], 'Type', required=True, default='handover')

    content = fields.Text('Contenu Consigne', required=True)

    priority = fields.Selection([

        ('normal', 'Normal'),

        ('important', 'Important'),

        ('urgent', 'Urgent'),

    ], 'Priorité', default='normal')

    author_id = fields.Many2one('res.users', 'Auteur', default=lambda self: self.env.user,

                                 readonly=True)

    acknowledged = fields.Boolean('Acquitté par Chef Poste Suivant', default=False)

    acknowledged_by = fields.Many2one('res.users', 'Acquitté par', readonly=True)

    acknowledged_date = fields.Datetime('Date Acquittement', readonly=True)

    @api.multi

    def action_acknowledge(self):

        self.write({

            'acknowledged': True,

            'acknowledged_by': self.env.user.id,

            'acknowledged_date': fields.Datetime.now(),

        })

5.13 cement.daily.report (Consolidated Daily Report)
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

    total_incidents = fields.Integer('Nombre d\'Incidents',

                                      compute='_compute_daily_totals', store=True)

    downtime_by_type = fields.Text('Détail Arrêts par Type (JSON)',

                                    compute='_compute_daily_totals', store=True)

    # PDF

    pdf_report = fields.Binary('Rapport PDF', attachment=True)

    pdf_filename = fields.Char('Nom Fichier')

    generation_date = fields.Datetime('Date Génération', readonly=True)

    state = fields.Selection([

        ('draft', 'Brouillon'),

        ('generated', 'Généré'),

        ('sent', 'Envoyé'),

    ], default='draft', track_visibility='onchange')

    @api.depends('date', 'line_id')

    def _compute_name(self):

        for rec in self:

            rec.name = f"RPT-{rec.line_id.code or ''}-{rec.date or ''}"

    @api.depends('register_ids.total_production', 'register_ids.total_downtime_hours',

                 'register_ids.oee', 'register_ids.event_ids')

    def _compute_daily_totals(self):

        import json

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

            # Downtime breakdown by stop type

            breakdown = {}

            for ev in all_events:

                key = ev.stop_type.code if ev.stop_type else 'INCONNU'

                breakdown[key] = breakdown.get(key, 0) + ev.duration_hours

            rec.downtime_by_type = json.dumps(breakdown)

    @api.multi

    def action_generate_pdf(self):

        """Generate and store the daily PDF report."""

        self.ensure_one()

        report_action = self.env.ref('cement_production_register.action_report_daily')

        pdf_content, _ = report_action.render_qweb_pdf(self.ids)

        filename = f"Rapport_Journalier_{self.line_id.code}_{self.date}.pdf"

        self.write({

            'pdf_report': base64.b64encode(pdf_content),

            'pdf_filename': filename,

            'generation_date': fields.Datetime.now(),

            'state': 'generated',

        })

        self._notify_managers()

        return True

    def _notify_managers(self):

        """Send email notification to Chef de Service and Chef de Département."""

        template = self.env.ref(

            'cement_production_register.email_template_daily_report', False)

        if template:

            template.send_mail(self.id, force_send=True)

6.  SHIFT ROTATION WIZARD (wizard/shift_rotation_wizard.py)
    class ShiftRotationWizard(models.TransientModel):

        _name = 'cement.shift.rotation.wizard'

        _description = 'Assistant Planification Rotations'

        start_date = fields.Date('Date de Début', required=True, default=fields.Date.today)

        nb_cycles = fields.Integer('Nombre de Cycles (9 jours)', default=4)

        line_id = fields.Many2one('cement.line', 'Ligne', required=True)

        group_a_start = fields.Selection([

            ('matin', 'Matin'), ('apres_midi', 'Après-Midi'), ('nuit', 'Nuit'), ('repos', 'Repos')

        ], 'Groupe A commence en', required=True, default='matin')

        @api.multi

        def action_generate_rotations(self):

            """

            9-Day Rotation Logic:

            The 4 groups rotate so that 3 are always active (Matin, Après-Midi, Nuit)

            and 1 is on Repos. Every 3 days the schedule shifts by one position.

            Cycle pattern (for 1 group over 9 active days):

            Days 1-3: Nuit  → Days 4-6: Matin  → Days 7-9: Après-Midi

            (then 3 days Repos before next cycle)

            Full 12-day block (9 work + 3 rest) per group.

            """

            groups = self.env['cement.shift.group'].search([], order='code asc')

            shift_order = ['nuit', 'matin', 'apres_midi', 'repos']

            base_offsets = {'A': 0, 'B': 3, 'C': 6, 'D': 9}

            existing = self.env['cement.shift.rotation'].search([

                ('date', '>=', self.start_date),

                ('group_id', 'in', groups.ids),

            ])

            existing.unlink()

            from datetime import timedelta

            cycle_length = 12  # 9 active + 3 rest

            total_days = self.nb_cycles * cycle_length

            for group in groups:

                offset = base_offsets.get(group.code, 0)

                for day_num in range(total_days):

                    current_date = self.start_date + timedelta(days=day_num)

                    pos = (day_num + offset) % cycle_length

                    if pos < 3:

                        shift = 'nuit'

                    elif pos < 6:

                        shift = 'matin'

                    elif pos < 9:

                        shift = 'apres_midi'

                    else:

                        shift = 'repos'

                    self.env['cement.shift.rotation'].create({

                        'group_id': group.id,

                        'date': current_date,

                        'shift_type': shift,

                        'line_id': self.line_id.id,

                    })

            return {'type': 'ir.actions.act_window_close'}

7.  PDF REPORT TEMPLATE SPECIFICATION
    Register-level Report (report/cement_register_report_template.xml)
    The QWeb template cement_production_register.report_register_document must produce a professional A4 PDF with the following sections:

Header:

Factory logo (top left)
Title: "REGISTRE DE POSTE — [LINE NAME]"
Date, Shift Type, Shift Group
Chef de Poste name and signature field
Document reference number

Section 1 — Personnel & Shift Info

Table: Group | Shift | Start Time | End Time
List of operators on duty

Section 2 — Machine Events Table | Time Start | Time End | Duration | Equipment | Event Type | Stop Type | Sub-Type | Description |

Color-coded rows: red=arret, green=demarrage, yellow=delestage, blue=en_service

Section 3 — Production Summary Table | Equipment | Product | Silo | Target (t) | Produced (t) | Achievement % | Op. Hours | Downtime |

Total row at bottom
Bold any line with achievement < 80%

Section 4 — Silo Stock Levels | Silo | Product | Stock Start (t) | Stock End (t) | Variation | Fill % |

Flag silo if fill > 85%

Section 5 — KPI Box

Large colored boxes: OEE | Availability | Production Total | Downtime Total

Section 6 — Consignes & Instructions

Numbered list of consignes with priority indicator

Section 7 — Remarks

Free text field

Footer:

"Rapport généré automatiquement le [datetime]"
Chef de Poste signature | Chef de Service visa
Daily Consolidated Report (report/cement_daily_report_template.xml)
The QWeb template cement_production_register.report_daily_document must produce:

Header:

Title: "RAPPORT JOURNALIER — [LINE] — [DATE]"

Section 1 — Daily KPI Summary

Total Production for the day
Average OEE for the day
Total Downtime Hours
Number of Incidents

Section 2 — Shift-by-Shift Comparison Table | Shift | Group | Chef Poste | Production (t) | OEE (%) | Downtime (h) | Incidents |

Section 3 — Incident Log (All 3 Shifts) | Time | Equipment | Zone | Stop Type | Sub-Type | Duration (h) | Description |

Sorted by duration descending (worst first)

Section 4 — Downtime Pareto (Top 5 Stop Types) | Rank | Stop Code | Stop Name | Total Hours | % of Total Downtime |

Section 5 — Production by Equipment | Equipment | Zone | Product | Produced Today (t) | Target (t) | Achievement % |

Section 6 — Silo Stock Status | Silo | Product | Stock at End of Day (t) | Capacity (t) | Fill % | Status |

Section 7 — Consignes for Next Day

All unacknowledged consignes

8. KPI DASHBOARD
   cement_kpi_dashboard_views.xml
   Create an Odoo 11 Dashboard view using board.board with the following elements:

Panel 1 — Live Production Today

Widget: cement_today_production showing total tonnes produced today per line
Source: cement.register filtered by today's date, state validated

Panel 2 — Equipment Availability (%) — Gauges

One gauge per active equipment showing current availability rate
Color: Green > 80%, Yellow 60-80%, Red < 60%

Panel 3 — OEE Trend (Last 30 Days)

Line chart: x=date, y=avg OEE per day per line
Source: cement.register group_by date, avg oee

Panel 4 — Downtime Pareto (Current Month)

Bar chart: x=stop_type code, y=total hours
Source: cement.event filtered by current month, event_type=arret

Panel 5 — MTBF/MTTR Table

Table: Equipment | MTBF (h) | MTTR (h) | Nb Pannes | Disponibilité %
Sorted by MTBF ascending (worst reliability first)

Panel 6 — Silo Status

Progress bars for each silo: fill percentage vs capacity
Color: Green normal, Orange warning, Red full

Panel 7 — Shift Rotation Calendar

14-day calendar showing which group works which shift
Color-coded by group

Panel 8 — Monthly Production Target vs Actual

Combined bar+line chart: bars=actual production per day, line=cumulative target

9. ADVANCED FEATURES SPECIFICATION
   9.1 OEE Calculation Engine
   Implement OEE per register AND per equipment per month:

OEE = Availability × Performance × Quality

Availability (%) = Operating Hours / Planned Hours × 100

Performance (%) = min(Actual Production / (Theoretical Capacity × Operating Hours) × 100, 100)

Quality (%) = 100% (until reject tracking is implemented)

World-class target: OEE ≥ 85%

Store monthly OEE summary in cement.kpi.equipment model:

class CementKpiEquipment(models.Model):

    _name = 'cement.kpi.equipment'

    _description = 'KPI Mensuel Équipement'

    equipment_id = fields.Many2one('cement.equipment', required=True)

    month = fields.Char('Mois (YYYY-MM)', required=True)

    avg_oee = fields.Float('OEE Moyen (%)')

    avg_availability = fields.Float('Disponibilité Moyenne (%)')

    total_production = fields.Float('Production Totale (t)')

    total_downtime = fields.Float('Temps Arrêt Total (h)')

    mtbf = fields.Float('MTBF (h)')

    mttr = fields.Float('MTTR (h)')

    nb_incidents = fields.Integer('Nb Incidents')

    worst_stop_type = fields.Char('Cause Principale Arrêt')

9.2 Automatic Alert System
Implement ir.cron scheduled action running every 30 minutes:

Check all silos with fill > warning_threshold_pct → post message on silo record + email Chef de Service
Check any event where duration_hours > 4 (major incident) → send email to Chef de Département
Check if shift register not created within 1 hour of shift start → send reminder email to Chef de Poste
9.3 Production Cumulation Tracker
Add computed fields on cement.equipment:

production_today = fields.Float(compute='\_compute_cumulations')

production_week = fields.Float(compute='\_compute_cumulations')

production_month = fields.Float(compute='\_compute_cumulations')

production_year = fields.Float(compute='\_compute_cumulations')
9.4 Shift Handover Digital Workflow
When a new register is created for a shift, automatically:

Fetch the previous shift's consignes that are unacknowledged
Copy them as incoming_consigne text into the new register
Require the new Chef de Poste to acknowledge each one before they can submit for validation
9.5 Sequence Configuration
Add to data/cement_lines_data.xml:

<record id="seq_cement_register" model="ir.sequence">

    <field name="name">Registre de Poste Cimenterie</field>

    <field name="code">cement.register</field>

    <field name="prefix">REG/%(year)s/%(month)s/</field>

    <field name="padding">4</field>

    <field name="company_id" eval="False"/>

</record>
9.6 Email Template
<record id="email_template_daily_report" model="mail.template">

    <field name="name">Rapport Journalier Cimenterie</field>

    <field name="model_id" ref="model_cement_daily_report"/>

    <field name="subject">📊 Rapport Journalier ${object.line_id.name} — ${object.date}</field>

    <field name="body_html"><!-- Full HTML email with KPI summary table and PDF attachment --></field>

    <field name="attachment_ids" eval="[]"/>

    <!-- Auto-attach the generated PDF -->

</record>
9.7 Access Control Rules (Record Rules)
<!-- Operators can only see registers of their own shift group -->

<record id="rule_register_operator" model="ir.rule">

    <field name="name">Opérateur — Voir propre groupe seulement</field>

    <field name="model_id" ref="model_cement_register"/>

    <field name="groups" eval="[(4, ref('group_cement_operator'))]"/>

    <field name="domain_force">

        [('shift_group_id.operator_ids.user_ids', 'in', [user.id])]

    </field>

</record>

10. INITIAL DATA (data/cement_lines_data.xml)
    Pre-load the complete factory structure:

<!-- LIGNE 1 -->

<record id="ligne_1" model="cement.line">

    <field name="name">Ligne 1</field>

    <field name="code">L1</field>

</record>

<record id="zone_cru_l1" model="cement.zone">

    <field name="name">Zone Cru</field><field name="code">CRU-L1</field>

    <field name="line_id" ref="ligne_1"/><field name="zone_type">cru</field>

</record>

<record id="zone_cuisson_l1" model="cement.zone">

    <field name="name">Zone Cuisson</field><field name="code">CUI-L1</field>

    <field name="line_id" ref="ligne_1"/><field name="zone_type">cuisson</field>

</record>

<record id="zone_ciment_l1" model="cement.zone">

    <field name="name">Zone Ciment</field><field name="code">CIM-L1</field>

    <field name="line_id" ref="ligne_1"/><field name="zone_type">ciment</field>

</record>

<!-- Zone Cru L1 Equipment -->

<record id="bc1" model="cement.equipment">

    <field name="name">BC1</field><field name="code">BC1</field>

    <field name="line_id" ref="ligne_1"/><field name="zone_id" ref="zone_cru_l1"/>

    <field name="equipment_type">ball_mill_cru</field>

    <field name="theoretical_capacity">120.0</field>

</record>

<record id="bc2" model="cement.equipment">

    <field name="name">BC2</field><field name="code">BC2</field>

    <field name="line_id" ref="ligne_1"/><field name="zone_id" ref="zone_cru_l1"/>

    <field name="equipment_type">ball_mill_cru</field>

    <field name="theoretical_capacity">120.0</field>

</record>

<record id="bc3" model="cement.equipment">

    <field name="name">BC3</field><field name="code">BC3</field>

    <field name="line_id" ref="ligne_1"/><field name="zone_id" ref="zone_cru_l1"/>

    <field name="equipment_type">ball_mill_cru</field>

    <field name="theoretical_capacity">110.0</field>

</record>

<!-- Zone Cuisson L1 -->

<record id="four_l1" model="cement.equipment">

    <field name="name">Four Ligne 1</field><field name="code">FOUR-L1</field>

    <field name="line_id" ref="ligne_1"/><field name="zone_id" ref="zone_cuisson_l1"/>

    <field name="equipment_type">kiln</field>

    <field name="theoretical_capacity">3500.0</field>

</record>

<!-- Zone Ciment L1 -->

<record id="bk1_l1" model="cement.equipment">

    <field name="name">BK1 Ligne 1</field><field name="code">BK1-L1</field>

    <field name="line_id" ref="ligne_1"/><field name="zone_id" ref="zone_ciment_l1"/>

    <field name="equipment_type">ball_mill_ciment</field>

    <field name="theoretical_capacity">80.0</field>

</record>

<record id="bk2_l1" model="cement.equipment">

    <field name="name">BK2 Ligne 1</field><field name="code">BK2-L1</field>

    <field name="line_id" ref="ligne_1"/><field name="zone_id" ref="zone_ciment_l1"/>

    <field name="equipment_type">ball_mill_ciment</field>

    <field name="theoretical_capacity">80.0</field>

</record>

<!-- LIGNE 2 -->

<record id="ligne_2" model="cement.line">

    <field name="name">Ligne 2</field><field name="code">L2</field>

</record>

<record id="zone_cru_l2" model="cement.zone">

    <field name="name">Zone Cru</field><field name="code">CRU-L2</field>

    <field name="line_id" ref="ligne_2"/><field name="zone_type">cru</field>

</record>

<record id="zone_cuisson_l2" model="cement.zone">

    <field name="name">Zone Cuisson</field><field name="code">CUI-L2</field>

    <field name="line_id" ref="ligne_2"/><field name="zone_type">cuisson</field>

</record>

<record id="zone_ciment_l2" model="cement.zone">

    <field name="name">Zone Ciment</field><field name="code">CIM-L2</field>

    <field name="line_id" ref="ligne_2"/><field name="zone_type">ciment</field>

</record>

<!-- Zone Cru L2 Equipment -->

<record id="vrm1" model="cement.equipment">

    <field name="name">VRM1</field><field name="code">VRM1</field>

    <field name="line_id" ref="ligne_2"/><field name="zone_id" ref="zone_cru_l2"/>

    <field name="equipment_type">vrm</field>

    <field name="theoretical_capacity">280.0</field>

</record>

<record id="vrm2" model="cement.equipment">

    <field name="name">VRM2</field><field name="code">VRM2</field>

    <field name="line_id" ref="ligne_2"/><field name="zone_id" ref="zone_cru_l2"/>

    <field name="equipment_type">vrm</field>

    <field name="theoretical_capacity">280.0</field>

</record>

<!-- Zone Cuisson L2 -->

<record id="four_l2" model="cement.equipment">

    <field name="name">Four Ligne 2</field><field name="code">FOUR-L2</field>

    <field name="line_id" ref="ligne_2"/><field name="zone_id" ref="zone_cuisson_l2"/>

    <field name="equipment_type">kiln</field>

    <field name="theoretical_capacity">4500.0</field>

</record>

<!-- Zone Ciment L2 -->

<record id="bk1_l2" model="cement.equipment">

    <field name="name">BK1 Ligne 2</field><field name="code">BK1-L2</field>

    <field name="line_id" ref="ligne_2"/><field name="zone_id" ref="zone_ciment_l2"/>

    <field name="equipment_type">ball_mill_ciment</field><field name="theoretical_capacity">90.0</field>

</record>

<record id="bk2_l2" model="cement.equipment">

    <field name="name">BK2 Ligne 2</field><field name="code">BK2-L2</field>

    <field name="line_id" ref="ligne_2"/><field name="zone_id" ref="zone_ciment_l2"/>

    <field name="equipment_type">ball_mill_ciment</field><field name="theoretical_capacity">90.0</field>

</record>

<record id="bk3_l2" model="cement.equipment">

    <field name="name">BK3 Ligne 2</field><field name="code">BK3-L2</field>

    <field name="line_id" ref="ligne_2"/><field name="zone_id" ref="zone_ciment_l2"/>

    <field name="equipment_type">ball_mill_ciment</field><field name="theoretical_capacity">85.0</field>

</record>

<!-- SHIFT GROUPS -->

<record id="group_a" model="cement.shift.group">

    <field name="name">Groupe A</field><field name="code">A</field><field name="color">1</field>

</record>

<record id="group_b" model="cement.shift.group">

    <field name="name">Groupe B</field><field name="code">B</field><field name="color">4</field>

</record>

<record id="group_c" model="cement.shift.group">

    <field name="name">Groupe C</field><field name="code">C</field><field name="color">10</field>

</record>

<record id="group_d" model="cement.shift.group">

    <field name="name">Groupe D</field><field name="code">D</field><field name="color">11</field>

</record>

11. MENU STRUCTURE (views/cement_menu.xml)
<!-- Top-level Application Menu -->

<menuitem id="menu_cement_root" name="Cimenterie" sequence="10"

          web_icon="cement_production_register,static/description/icon.png"/>

<!-- Level 1 Menus -->

<menuitem id="menu_cement_registers" name="📋 Registres de Poste"

          parent="menu_cement_root" sequence="10"/>

<menuitem id="menu_cement_reports" name="📊 Rapports"

          parent="menu_cement_root" sequence="20"/>

<menuitem id="menu_cement_kpi" name="📈 Tableaux de Bord"

          parent="menu_cement_root" sequence="30"/>

<menuitem id="menu_cement_planning" name="📅 Planning Rotations"

          parent="menu_cement_root" sequence="40"/>

<menuitem id="menu_cement_config" name="⚙️ Configuration"

          parent="menu_cement_root" sequence="50"/>

<!-- Registres submenu -->

<menuitem id="menu_cement_register_new" name="Nouveau Registre"

          parent="menu_cement_registers"

          action="action_cement_register_form" sequence="10"/>

<menuitem id="menu_cement_register_list" name="Tous les Registres"

          parent="menu_cement_registers"

          action="action_cement_register_list" sequence="20"/>

<menuitem id="menu_cement_register_today" name="Registres Aujourd'hui"

          parent="menu_cement_registers"

          action="action_cement_register_today" sequence="30"/>

<!-- Rapports submenu -->

<menuitem id="menu_cement_daily_reports" name="Rapports Journaliers"

          parent="menu_cement_reports"

          action="action_cement_daily_report" sequence="10"/>

<!-- Configuration submenu -->

<menuitem id="menu_cement_lines" name="Lignes & Zones"

          parent="menu_cement_config" action="action_cement_line" sequence="10"/>

<menuitem id="menu_cement_equipment" name="Équipements"

          parent="menu_cement_config" action="action_cement_equipment" sequence="20"/>

<menuitem id="menu_cement_silos" name="Silos"

          parent="menu_cement_config" action="action_cement_silo" sequence="30"/>

<menuitem id="menu_cement_groups" name="Groupes de Poste"

          parent="menu_cement_config" action="action_cement_shift_group" sequence="40"/>

<menuitem id="menu_cement_incident_types" name="Types d'Arrêt"

          parent="menu_cement_config" action="action_cement_incident_type" sequence="50"/>

12. VIEW SPECIFICATIONS
    Register Form View (cement_register_views.xml)
    The main form for cement.register must have:

Status bar: Draft → En Cours → Validation Chef → Validé → Rapport Généré
Header buttons:
Démarrer Poste (state=draft → in_progress, visible to Operator)
Soumettre Validation (in_progress → chef_validation)
Valider ✔ (chef_validation → validated, visible to Chef de Poste only)
Générer PDF (button to manually trigger PDF)
Annuler (danger button)
Main tabs:
Informations Générales: date, shift_type, line_id, shift_group_id, chef_poste_id, operator_ids, shift_start/end
Événements Machines: one2many tree+form for cement.event with inline editing. Color rows based on event_type using decoration-danger, decoration-success, decoration-warning
Production & Stock: two-column layout — left: cement.production.entry tree, right: cement.stock.entry tree
Consignes: one2many for cement.consigne with priority stars, type badge
KPIs du Poste: read-only computed field display — OEE gauge, availability, total production, downtime
Remarques: full-width text field
Chatter: mail.thread widget at bottom
Equipment Form View
Must show: all technical fields + tabs for Events History, Monthly KPI table, MTBF/MTTR trend
KPI Dashboard View
Use ir.ui.view with type=board containing <board> with <column> elements hosting <action> widgets.

13. BUSINESS RULES COMPLETE CHECKLIST
    Implement and test ALL of the following constraints:

#

Rule
Where Implemented
1
Quantity field empty → block validation
\_validate_before_submit()
2
End time < start time → error
\_check_datetime_order constraint
3
Overlapping events on same machine → error
\_check_time_overlaps()
4
Product change on same machine → save final qty first
product_changed field + onchange
5
Rénassage N→R → blocked with explanation
\_check_renassage_rule constraint
6
Vidange without cause → blocked
\_check_stop_required_fields
7
IM/IE/IA without sub-type → blocked
\_check_stop_required_fields
8
EU/EA without description → blocked
\_check_stop_required_fields
9
Daily PDF generated only when all 3 shifts validated
\_check_daily_report_trigger()
10
Silo stock negative → warning
cement.stock.entry constraint
11
Chef de Poste can only validate own group's register
Record rule
12
Operator cannot validate (only submit)
Group-based button visibility

14. IMPLEMENTATION ORDER (for the AI code generator)
    Implement strictly in this order to avoid dependency errors:

**manifest**.py and module skeleton
security/cement_security.xml (groups)
models/cement_config.py (Line, Zone, Equipment, Silo, IncidentType)
security/ir.model.access.csv
data/cement_lines_data.xml (all factory data)
data/cement_incident_types_data.xml
models/cement_shift_group.py
models/cement_register.py (without compute dependencies first)
models/cement_event.py
models/cement_production.py
models/cement_consigne.py
models/cement_daily_report.py
models/cement_kpi.py
wizard/shift_rotation_wizard.py + view
views/cement_config_views.xml
views/cement_shift_views.xml
views/cement_register_views.xml
views/cement_event_views.xml
views/cement_production_views.xml
views/cement_daily_report_views.xml
views/cement_kpi_dashboard_views.xml
views/cement_menu.xml
report/cement_register_report.xml + template
report/cement_daily_report.xml + template
Sequences, email templates, cron jobs
Unit tests in tests/

15. TESTING REQUIREMENTS
    Implement tests/test_cement_register.py with TransactionCase tests covering:

test_create_register_sequence: verify auto-sequence generation
test_renassage_rule_N_to_R_blocked: verify ValidationError is raised
test_renassage_rule_R_to_N_allowed: verify no error
test_time_overlap_detection: create two overlapping arrêt events, verify error
test_daily_report_trigger: validate 3 shifts, verify daily report created
test_oee_computation: create register with known data, verify OEE formula
test_silo_fill_warning: add stock entry that fills silo > threshold, verify state='warning'
test_operator_cannot_validate: verify Operator user cannot call action_chef_validate
test_stop_type_requires_subtype: verify IM without sub-type raises ValidationError

16. GLOSSARY (for domain understanding)
    Term
    Meaning
    BC (Broyeur Cru)
    Ball Mill used for grinding raw materials (limestone, clay, iron ore) into raw meal (farine)
    VRM (Vertical Roller Mill)
    More efficient raw material grinding technology used in Line 2
    Four (Kiln)
    Rotary kiln that burns raw meal at 1450°C to produce clinker
    Clinker
    Intermediate product (dark nodules) produced by kiln, input to cement mills
    BK (Broyeur Ciment/Klinkeur)
    Ball mill that grinds clinker + gypsum + additives into final cement
    CEM I 42.5 R
    Pure Portland cement, high early strength (Résistance) — premium grade
    CEM I 42.5 N
    Pure Portland cement, normal strength — standard grade
    CEM II
    Blended cement with limestone or other additions
    Rénassage
    Changing cement type being produced in a mill
    Vidange
    Complete emptying and cleaning of a mill before changing product type
    Délestage
    Load shedding / power reduction event
    Registre de Poste
    Shift logbook — the core document tracking everything in an 8-hour shift
    Farine Crue
    Raw meal — output of raw mills (BC/VRM), input to kiln
    Chef de Poste
    Shift Supervisor responsible for validating the register
    MTBF
    Mean Time Between Failures (higher = more reliable)
    MTTR
    Mean Time To Repair (lower = faster maintenance)
    OEE
    Overall Equipment Effectiveness = Availability × Performance × Quality

End of Master Development Prompt — Total specifications cover: 13 models, 5 security groups, 8 views, 2 QWeb PDF templates, 1 dashboard, 1 wizard, 16 business rules, 9 unit tests, and 5 advanced KPI features.
