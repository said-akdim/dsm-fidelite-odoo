from odoo import models, fields


class PosConfig(models.Model):
    _inherit = 'pos.config'

    dsm_fidelite_active = fields.Boolean(
        string='Activer carte DSM',
        default=True
    )
    dsm_points_par_dh = fields.Integer(
        string='Points par DH',
        default=10
    )


class PosOrder(models.Model):
    _inherit = 'pos.order'

    dsm_num_carte = fields.Char(string='Carte DSM client')
    dsm_points_gagnes = fields.Integer(string='Points DSM gagnes')

    def action_pos_order_paid(self):
        res = super().action_pos_order_paid()
        for order in self:
            if order.dsm_num_carte:
                partner = self.env['res.partner'].search([
                    ('dsm_num_carte', '=', order.dsm_num_carte)
                ], limit=1)
                if partner:
                    points = int(order.amount_total * 10)
                    points_avant = partner.dsm_points
                    partner.dsm_points += points
                    order.dsm_points_gagnes = points
                    self.env['dsm.historique.points'].create({
                        'partner_id': partner.id,
                        'points': points,
                        'type': 'achat',
                        'description': 'Vente POS ' + order.name,
                        'points_avant': points_avant,
                        'points_apres': partner.dsm_points,
                    })
                    self.env['dsm.notification'].create({
                        'partner_id': partner.id,
                        'titre': 'Achat en caisse DSM',
                        'message': str(points) + ' points gagnes. Total : ' + str(order.amount_total) + ' DH',
                        'type': 'points',
                    })
        return res
