from odoo import models, fields, api
from odoo.exceptions import ValidationError


class CementProductionEntry(models.Model):
    _name = 'cement.production.entry'
    _description = 'Saisie de Production'

    register_id = fields.Many2one('cement.register', 'Registre', required=True,
                                  ondelete='cascade')
    equipment_id = fields.Many2one('cement.equipment', 'Équipement', required=True)
    product_id = fields.Many2one('product.product', 'Produit Fabriqué', required=True)
    silo_id = fields.Many2one('cement.silo', 'Silo de Destination', required=True)

    operating_hours_input = fields.Float('Heures Fonctionnement (saisie)', digits=(6, 2))
    downtime_hours_input = fields.Float('Heures Arrêt (saisie)', digits=(6, 2))

    quantity_produced = fields.Float('Quantité Produite (tonnes)', digits=(12, 2), required=True)
    quantity_start = fields.Float('Stock Début Poste (tonnes)', digits=(12, 2))
    quantity_end = fields.Float('Stock Fin Poste (tonnes)', digits=(12, 2))

    realisation = fields.Float('Réalisation (%)', compute='_compute_realisation', store=True)

    target_quantity = fields.Float('Objectif (tonnes)', digits=(12, 2))

    product_changed = fields.Boolean('Changement Produit Détecté', default=False)
    quantity_before_change = fields.Float('Qté Finale Avant Changement (t)', digits=(12, 2))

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


class CementStockEntry(models.Model):
    _name = 'cement.stock.entry'
    _description = 'Stock Fin de Poste par Silo'

    register_id = fields.Many2one('cement.register', 'Registre', required=True,
                                  ondelete='cascade')
    silo_id = fields.Many2one('cement.silo', 'Silo', required=True)
    product_id = fields.Many2one('product.product', 'Produit',
                                 related='silo_id.product_id', readonly=True)

    stock_start_tonnes = fields.Float('Stock Début Poste (t)', digits=(12, 2))
    stock_end_tonnes = fields.Float('Stock Fin de Poste (t)', digits=(12, 2), required=True)
    stock_difference = fields.Float('Variation (t)', compute='_compute_diff', store=True)

    @api.depends('stock_start_tonnes', 'stock_end_tonnes')
    def _compute_diff(self):
        for rec in self:
            rec.stock_difference = rec.stock_end_tonnes - rec.stock_start_tonnes
