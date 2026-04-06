from odoo import models, fields, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    dsm_points_gagnes = fields.Integer(
        string='Points fidelite gagnes',
        compute='_compute_points_gagnes',
        store=True
    )
    dsm_points_attribues = fields.Boolean(
        string='Points attribues',
        default=False
    )

    @api.depends('amount_total')
    def _compute_points_gagnes(self):
        for order in self:
            order.dsm_points_gagnes = int(order.amount_total * 10)

    def action_confirm(self):
        res = super().action_confirm()
        for order in self:
            if order.partner_id and not order.dsm_points_attribues:
                self._attribuer_points(order)
        return res

    def _attribuer_points(self, order):
        partner = order.partner_id
        points = order.dsm_points_gagnes
        if points <= 0:
            return
        points_avant = partner.dsm_points
        partner.dsm_points += points
        order.dsm_points_attribues = True
        if not partner.dsm_num_carte:
            partner.dsm_num_carte = partner._generer_num_carte()
        self.env['dsm.historique.points'].create({
            'partner_id': partner.id,
            'points': points,
            'type': 'achat',
            'description': 'Commande ' + order.name,
            'sale_order_id': order.id,
            'points_avant': points_avant,
            'points_apres': partner.dsm_points,
        })
        self.env['dsm.notification'].create({
            'partner_id': partner.id,
            'titre': 'Points fidelite DSM',
            'message': 'Commande ' + order.name + ' Total : ' + str(order.amount_total) + ' DH',
            'type': 'points',
        })
