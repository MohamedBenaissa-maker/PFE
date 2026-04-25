from odoo import models, fields, api
from odoo.exceptions import UserError


class ReportDailyWizard(models.TransientModel):
    _name = 'cement.report.daily.wizard'
    _description = 'Assistant Rapport Journalier'

    date = fields.Date('Date du Rapport', required=True, default=fields.Date.today)
    line_id = fields.Many2one('cement.line', 'Ligne de Production', required=True)

    @api.multi
    def action_generate(self):
        self.ensure_one()
        Report = self.env['cement.daily.report']
        existing = Report.search([
            ('date', '=', self.date),
            ('line_id', '=', self.line_id.id),
        ], limit=1)
        if existing:
            existing._compute_daily_totals()
            existing.action_generate_pdf()
            report = existing
        else:
            registers = self.env['cement.register'].search([
                ('date', '=', self.date),
                ('line_id', '=', self.line_id.id),
                ('state', 'in', ['validated', 'report_generated']),
            ])
            if not registers:
                raise UserError(
                    "Aucun registre validé trouvé pour la ligne %s à la date %s.\n"
                    "Veuillez valider au moins un registre de poste avant de générer le rapport."
                    % (self.line_id.name, self.date)
                )
            report = Report.create({
                'date': self.date,
                'line_id': self.line_id.id,
            })
            report._compute_daily_totals()
            report.action_generate_pdf()

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'cement.daily.report',
            'res_id': report.id,
            'view_mode': 'form',
            'target': 'current',
        }
