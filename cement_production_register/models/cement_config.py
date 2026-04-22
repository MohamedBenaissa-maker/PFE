from odoo import models, fields, api


class CementLine(models.Model):
    _name = 'cement.line'
    _description = 'Ligne de Production'


class CementZone(models.Model):
    _name = 'cement.zone'
    _description = 'Zone de Production'


class CementEquipment(models.Model):
    _name = 'cement.equipment'
    _description = 'Équipement Industriel'
    _inherit = ['mail.thread', 'mail.activity.mixin']


class CementSilo(models.Model):
    _name = 'cement.silo'
    _description = 'Silo de Stockage'


class CementIncidentType(models.Model):
    _name = 'cement.incident.type'
    _description = "Type d'Arrêt / Incident"
