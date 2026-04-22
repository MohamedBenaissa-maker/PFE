from odoo import models, fields, api


class CementKpiEquipment(models.Model):
    _name = 'cement.kpi.equipment'
    _description = 'KPI Équipement (OEE / MTBF / MTTR)'
    _order = 'date desc'
