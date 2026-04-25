from odoo import models, fields, api
from odoo.exceptions import ValidationError


class CementEvent(models.Model):
    _name = 'cement.event'
    _description = 'Événement Machine'
    _order = 'start_datetime asc'

    register_id = fields.Many2one('cement.register', 'Registre', required=True,
                                  ondelete='cascade')
    equipment_id = fields.Many2one('cement.equipment', 'Équipement', required=True,
                                   domain="[('line_id','=', parent.line_id)]")
    event_type = fields.Selection([
        ('arret', 'Arrêt'),
        ('demarrage', 'Démarrage'),
        ('delestage', 'Délestage'),
        ('en_service', 'En Service (Reprise)'),
        ('renassage', 'Rénassage (Changement Type Ciment)'),
        ('vidange', 'Vidange'),
    ], "Type d'Événement", required=True)

    # ─── Common Fields ───────────────────────────────────────────
    start_datetime = fields.Datetime('Date/Heure Début', required=True)
    end_datetime = fields.Datetime('Date/Heure Fin')
    duration_hours = fields.Float('Durée (h)', compute='_compute_duration', store=True)

    # ─── ARRET specific ──────────────────────────────────────────
    stop_type = fields.Many2one('cement.incident.type', "Type d'Arrêt")
    incident_sub_type = fields.Selection([
        # IM — Incident Mécanique
        ('palier', 'Palier'),
        ('roulement', 'Roulement'),
        ('accouplement', 'Accouplement'),
        ('blindage', 'Blindage'),
        ('tuyauterie', 'Tuyauterie'),
        ('vanne', 'Vanne'),
        ('pompe', 'Pompe'),
        ('ventilateur', 'Ventilateur'),
        ('reducteur', 'Réducteur'),
        # IE — Incident Électrique
        ('moteur', 'Moteur'),
        ('variateur', 'Variateur'),
        ('transformateur', 'Transformateur'),
        ('cable', 'Câble / Connexion'),
        ('contacteur', 'Contacteur / Disjoncteur'),
        # IA — Incident Automatisme
        ('capteur', 'Capteur / Sonde'),
        ('automate', 'Automate / PLC'),
        ('reseau', 'Réseau Communication'),
        ('interface', 'Interface Opérateur (IHM)'),
        # IPF — Incident Process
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
    renassage_qty_finale = fields.Float('Quantité Finale Avant Changement (tonnes)', digits=(10, 2))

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

    @api.constrains('product_before', 'product_after', 'event_type', 'start_datetime')
    def _check_renassage_rule(self):
        """
        Rénassage rule: N→R requires a prior vidange (same register, same equipment,
        before this event's start_datetime). R→N is always allowed.
        Product codes ending in 'R' = Résistance Rapide (premium), 'N' = Normal.
        """
        for rec in self:
            if rec.event_type != 'renassage' or not (rec.product_before and rec.product_after):
                continue
            before_code = (rec.product_before.default_code or '').upper()
            after_code = (rec.product_after.default_code or '').upper()
            if not (before_code.endswith('N') and after_code.endswith('R')):
                continue
            prior_vidange = self.search([
                ('register_id', '=', rec.register_id.id),
                ('equipment_id', '=', rec.equipment_id.id),
                ('event_type', '=', 'vidange'),
                ('start_datetime', '<', rec.start_datetime),
                ('id', '!=', rec.id),
            ], limit=1)
            if not prior_vidange:
                raise ValidationError(
                    "Rénassage INTERDIT : Passage N -> R non autorisé sans vidange préalable.\n"
                    "La qualité R ne peut être produite qu'après vidange complète du broyeur.\n"
                    "Veuillez créer un événement Vidange (sur le même équipement, "
                    "avant cet horaire) avant ce changement de type.")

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
                        "Le type d'arrêt '" + rec.stop_type.name
                        + "' exige la sélection d'une sous-catégorie d'incident.")
                if rec.stop_type.requires_description and not rec.description:
                    raise ValidationError(
                        "Le type d'arrêt '" + rec.stop_type.name
                        + "' exige une description obligatoire.")
            if rec.event_type == 'vidange' and not rec.vidange_cause:
                raise ValidationError("La cause de vidange est obligatoire.")

    @api.onchange('stop_type')
    def _onchange_stop_type(self):
        if self.stop_type and self.stop_type.code in ['IM', 'IE', 'IA']:
            return {
                'warning': {
                    'title': 'Incident Technique Détecté',
                    'message': (
                        "Un incident de type '" + self.stop_type.name + "' a été enregistré.\n"
                        "Souhaitez-vous créer automatiquement un bon de travail maintenance ?"
                        "\n(Cliquez sur 'Créer BT Maintenance' après la sauvegarde.)"
                    )
                }
            }

    @api.multi
    def action_create_maintenance_request(self):
        self.ensure_one()
        if self.maintenance_request_id or 'maintenance.request' not in self.env:
            return
        mr = self.env['maintenance.request'].create({
            'name': "[" + self.stop_type.code + "] " + self.equipment_id.name
                    + " - " + str(fields.Date.today()),
            'description': self.description or '',
            'maintenance_type': 'corrective',
        })
        self.maintenance_request_id = mr.id
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'maintenance.request',
            'res_id': mr.id,
            'view_mode': 'form',
        }
