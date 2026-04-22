from odoo import models, fields, api


class CementConsigne(models.Model):
    _name = 'cement.consigne'
    _description = 'Consigne de Poste'
    _order = 'create_date desc'
