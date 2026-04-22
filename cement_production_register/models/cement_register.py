from odoo import models, fields, api


class CementRegister(models.Model):
    _name = 'cement.register'
    _description = 'Registre de Poste'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, shift_type desc'
