from odoo import models, fields, api


class CementEvent(models.Model):
    _name = 'cement.event'
    _description = 'Événement Machine'
    _order = 'start_datetime asc'
