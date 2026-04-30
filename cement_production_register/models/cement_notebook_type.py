from odoo import models, fields


class CementNotebookType(models.Model):
    _name = 'cement.notebook.type'
    _description = 'Type de Carnet (Classification Registres)'
    _order = 'category, name'
    _rec_name = 'name'

    name = fields.Char('Nom', required=True, translate=True)
    code = fields.Char('Code', required=True, size=16)
    description = fields.Text('Description')
    category = fields.Selection([
        ('reseau', 'Type Réseau'),
        ('entite', 'Type Entité'),
        ('equipement', 'Type Équipement'),
        ('autre', 'Autre'),
    ], string='Catégorie', required=True, default='equipement')
    color = fields.Integer('Couleur', default=0)
    active = fields.Boolean('Actif', default=True)

    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)',
         'Le code du type de carnet doit être unique.'),
    ]
