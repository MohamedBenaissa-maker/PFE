from odoo import models, fields, api


class CementShiftGroup(models.Model):
    _name = 'cement.shift.group'
    _description = 'Groupe de Quart'


class CementShiftRotation(models.Model):
    _name = 'cement.shift.rotation'
    _description = 'Rotation de Poste'
    _order = 'date asc'
