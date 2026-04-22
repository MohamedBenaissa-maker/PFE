from datetime import timedelta

from odoo import models, fields, api


class ShiftRotationWizard(models.TransientModel):
    _name = 'cement.shift.rotation.wizard'
    _description = 'Assistant Planification Rotations'

    start_date = fields.Date('Date de Début', required=True, default=fields.Date.today)
    nb_cycles = fields.Integer('Nombre de Cycles (12 jours)', default=4)
    line_id = fields.Many2one('cement.line', 'Ligne', required=True)
    group_a_start = fields.Selection([
        ('matin', 'Matin'),
        ('apres_midi', 'Après-Midi'),
        ('nuit', 'Nuit'),
        ('repos', 'Repos'),
    ], 'Groupe A commence en', required=True, default='matin')

    @api.multi
    def action_generate_rotations(self):
        """
        9-Day Rotation Logic:
        The 4 groups rotate so that 3 are always active (Matin, Après-Midi, Nuit)
        and 1 is on Repos. Every 3 days the schedule shifts by one position.

        Full 12-day block per group:
          Days 0-2:  Nuit
          Days 3-5:  Matin
          Days 6-8:  Après-Midi
          Days 9-11: Repos
        Each group starts offset by 3 days from the previous.
        """
        self.ensure_one()
        groups = self.env['cement.shift.group'].search([], order='code asc')
        base_offsets = {'A': 0, 'B': 3, 'C': 6, 'D': 9}
        cycle_length = 12  # 9 active + 3 rest
        total_days = self.nb_cycles * cycle_length

        start_date = fields.Date.from_string(self.start_date)

        # Remove existing rotations in the generated window to allow clean regeneration
        end_date = fields.Date.to_string(start_date + timedelta(days=total_days - 1))
        existing = self.env['cement.shift.rotation'].search([
            ('date', '>=', self.start_date),
            ('date', '<=', end_date),
            ('group_id', 'in', groups.ids),
        ])
        existing.unlink()

        vals_list = []
        for group in groups:
            offset = base_offsets.get(group.code, 0)
            for day_num in range(total_days):
                current_date = start_date + timedelta(days=day_num)
                pos = (day_num + offset) % cycle_length
                if pos < 3:
                    shift = 'nuit'
                elif pos < 6:
                    shift = 'matin'
                elif pos < 9:
                    shift = 'apres_midi'
                else:
                    shift = 'repos'
                vals_list.append({
                    'group_id': group.id,
                    'date': fields.Date.to_string(current_date),
                    'shift_type': shift,
                    'line_id': self.line_id.id,
                })

        # Batch create for performance
        for vals in vals_list:
            self.env['cement.shift.rotation'].create(vals)

        return {'type': 'ir.actions.act_window_close'}
