from odoo import models, fields, api


class CementConsigne(models.Model):
    _name = 'cement.consigne'
    _description = 'Consigne de Poste'
    _order = 'create_date desc'

    register_id = fields.Many2one('cement.register', 'Registre', required=True,
                                  ondelete='cascade')
    consigne_type = fields.Selection([
        ('safety', 'Sécurité'),
        ('quality', 'Qualité'),
        ('production', 'Production'),
        ('maintenance', 'Maintenance'),
        ('handover', 'Passation de Consigne'),
        ('other', 'Autre'),
    ], 'Type', required=True, default='handover')
    content = fields.Text('Contenu Consigne', required=True)
    priority = fields.Selection([
        ('normal', 'Normal'),
        ('important', 'Important'),
        ('urgent', 'Urgent'),
    ], 'Priorité', default='normal')
    author_id = fields.Many2one('res.users', 'Auteur', default=lambda self: self.env.user,
                                readonly=True)
    acknowledged = fields.Boolean('Acquitté par Chef Poste Suivant', default=False)
    acknowledged_by = fields.Many2one('res.users', 'Acquitté par', readonly=True)
    acknowledged_date = fields.Datetime('Date Acquittement', readonly=True)

    @api.multi
    def action_acknowledge(self):
        self.write({
            'acknowledged': True,
            'acknowledged_by': self.env.user.id,
            'acknowledged_date': fields.Datetime.now(),
        })
