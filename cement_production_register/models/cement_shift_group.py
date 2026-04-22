from odoo import models, fields, api


class CementShiftGroup(models.Model):
    _name = 'cement.shift.group'
    _description = 'Groupe de Quart'

    name = fields.Char('Nom du Groupe', required=True)
    code = fields.Char('Code', required=True)
    chef_poste_id = fields.Many2one('hr.employee', 'Chef de Poste Principal')
    operator_ids = fields.Many2many('hr.employee', string='Opérateurs')
    color = fields.Integer('Couleur Kanban', default=0)
    active = fields.Boolean(default=True)
    rotation_ids = fields.One2many('cement.shift.rotation', 'group_id', 'Planning Rotations')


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
         "Un groupe ne peut avoir qu'un seul poste par jour.")
    ]
