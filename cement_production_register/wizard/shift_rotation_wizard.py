from odoo import models, fields, api


class ShiftRotationWizard(models.TransientModel):
    _name = 'cement.shift.rotation.wizard'
    _description = 'Assistant Planification Rotation'
