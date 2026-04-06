from odoo import models, fields, api


class DsmHistoriquePoints(models.Model):
    _name = 'dsm.historique.points'
    _description = 'Historique des points DSM'
    _order = 'date desc'

    partner_id = fields.Many2one('res.partner', string='Client', required=True, ondelete='cascade')
    date = fields.Datetime(string='Date', default=fields.Datetime.now)
    points = fields.Integer(string='Points', required=True)
    type = fields.Selection([
        ('achat', 'Achat'),
        ('bonus', 'Bonus'),
        ('anniversaire', 'Anniversaire'),
        ('parrainage', 'Parrainage'),
        ('manuel', 'Manuel'),
    ], string='Type', default='achat')
    description = fields.Char(string='Description')
    sale_order_id = fields.Many2one('sale.order', string='Commande liee')
    points_avant = fields.Integer(string='Points avant')
    points_apres = fields.Integer(string='Points apres')


class DsmNotification(models.Model):
    _name = 'dsm.notification'
    _description = 'Notifications App DSM'
    _order = 'date_creation desc'

    partner_id = fields.Many2one('res.partner', string='Client', required=True)
    titre = fields.Char(string='Titre', required=True)
    message = fields.Text(string='Message', required=True)
    lu = fields.Boolean(string='Lu', default=False)
    date_creation = fields.Datetime(string='Date', default=fields.Datetime.now)
    type = fields.Selection([
        ('points', 'Points'),
        ('offre', 'Offre'),
        ('evenement', 'Evenement'),
        ('anniversaire', 'Anniversaire'),
        ('nouveau_livre', 'Nouveau livre'),
    ], string='Type', default='points')

    def marquer_lu(self):
        self.lu = True


class DsmAjoutPointsWizard(models.TransientModel):
    _name = 'dsm.ajout.points.wizard'
    _description = 'Wizard ajout points DSM'

    partner_id = fields.Many2one('res.partner', string='Client', required=True)
    points = fields.Integer(string='Points a ajouter', required=True)
    raison = fields.Char(string='Raison', required=True)
    type = fields.Selection([
        ('bonus', 'Bonus'),
        ('anniversaire', 'Anniversaire'),
        ('parrainage', 'Parrainage'),
        ('manuel', 'Manuel'),
    ], string='Type', default='manuel')

    def valider(self):
        partner = self.partner_id
        points_avant = partner.dsm_points
        partner.dsm_points += self.points
        self.env['dsm.historique.points'].create({
            'partner_id': partner.id,
            'points': self.points,
            'type': self.type,
            'description': self.raison,
            'points_avant': points_avant,
            'points_apres': partner.dsm_points,
        })
        self.env['dsm.notification'].create({
            'partner_id': partner.id,
            'titre': 'Bonus points DSM',
            'message': self.raison,
            'type': 'points',
        })
