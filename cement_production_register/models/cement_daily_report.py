from odoo import models, fields, api


class CementDailyReport(models.Model):
    _name = 'cement.daily.report'
    _description = 'Rapport Journalier de Production'
    _inherit = ['mail.thread']
    _order = 'date desc'
