from odoo import models, fields, api


class ReportDailyWizard(models.TransientModel):
    _name = 'cement.report.daily.wizard'
    _description = 'Assistant Rapport Journalier'
