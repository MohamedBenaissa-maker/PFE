from odoo import models, fields, api


class CementProductionEntry(models.Model):
    _name = 'cement.production.entry'
    _description = 'Saisie de Production'


class CementStockEntry(models.Model):
    _name = 'cement.stock.entry'
    _description = 'Stock Fin de Poste par Silo'
