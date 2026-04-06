from odoo import models, fields, api
import random
import string


class ResPartner(models.Model):
    _inherit = 'res.partner'

    dsm_points = fields.Integer(string='Points fidelite', default=0)
    dsm_niveau = fields.Selection([
        ('bronze', 'Bronze'),
        ('silver', 'Silver'),
        ('gold', 'Gold'),
        ('platine', 'Platine'),
    ], string='Niveau', default='bronze', compute='_compute_niveau', store=True)
    dsm_num_carte = fields.Char(string='N Carte DSM', readonly=True, copy=False)
    dsm_genre_favori = fields.Selection([
        ('roman', 'Roman'),
        ('policier', 'Policier'),
        ('sci-fi', 'Sci-Fi'),
        ('jeunesse', 'Jeunesse'),
        ('biographie', 'Biographie'),
        ('bd', 'BD'),
    ], string='Genre favori')
    dsm_auteur_favori = fields.Char(string='Auteur favori')
    dsm_date_naissance = fields.Date(string='Date de naissance')
    dsm_membre_depuis = fields.Date(string='Membre depuis', default=fields.Date.today)
    dsm_solde = fields.Float(string='Solde DH', compute='_compute_solde')

    dsm_historique_ids = fields.One2many(
        'dsm.historique.points', 'partner_id',
        string='Historique des points'
    )
    dsm_notification_ids = fields.One2many(
        'dsm.notification', 'partner_id',
        string='Notifications'
    )

    @api.depends('dsm_points')
    def _compute_niveau(self):
        for rec in self:
            pts = rec.dsm_points
            if pts >= 2000:
                rec.dsm_niveau = 'platine'
            elif pts >= 1000:
                rec.dsm_niveau = 'gold'
            elif pts >= 500:
                rec.dsm_niveau = 'silver'
            else:
                rec.dsm_niveau = 'bronze'

    @api.depends('dsm_points')
    def _compute_solde(self):
        for rec in self:
            rec.dsm_solde = rec.dsm_points * 0.1

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('dsm_num_carte'):
                vals['dsm_num_carte'] = self._generer_num_carte()
        return super().create(vals_list)

    def _generer_num_carte(self):
        while True:
            num = ''.join(random.choices(string.digits, k=4))
            if not self.search([('dsm_num_carte', '=', num)]):
                return num

    def action_ajouter_points(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Ajouter des points',
            'res_model': 'dsm.ajout.points.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_partner_id': self.id},
        }
