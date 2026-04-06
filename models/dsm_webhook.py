from odoo import models, fields, api
import requests
import logging

_logger = logging.getLogger(__name__)

WEBHOOK_URL = "http://localhost:3000"

def envoyer_webhook(endpoint, data):
    try:
        response = requests.post(
            f"{WEBHOOK_URL}{endpoint}",
            json=data,
            timeout=5
        )
        _logger.info(f"Webhook {endpoint} envoyé: {response.status_code}")
    except Exception as e:
        _logger.warning(f"Webhook {endpoint} échoué: {e}")


class ProductTemplateWebhook(models.Model):
    _inherit = 'product.template'

    def write(self, vals):
        res = super().write(vals)
        # Déclencher webhook si champ important modifié
        champs_importants = ['name', 'list_price', 'active', 'description_sale', 'categ_id']
        if any(champ in vals for champ in champs_importants):
            for product in self:
                envoyer_webhook('/webhook/produit', {
                    'action': 'update',
                    'id': product.id,
                    'name': product.name,
                    'list_price': product.list_price,
                    'active': product.active,
                    'description_sale': product.description_sale or '',
                    'categ_id': product.categ_id.name if product.categ_id else '',
                    'qty_available': product.qty_available,
                })
        return res

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for product in records:
            envoyer_webhook('/webhook/produit', {
                'action': 'create',
                'id': product.id,
                'name': product.name,
                'list_price': product.list_price,
                'active': product.active,
                'description_sale': product.description_sale or '',
                'categ_id': product.categ_id.name if product.categ_id else '',
                'qty_available': product.qty_available,
            })
        return records

    def unlink(self):
        for product in self:
            envoyer_webhook('/webhook/produit', {
                'action': 'delete',
                'id': product.id,
                'name': product.name,
            })
        return super().unlink()


class ResPartnerWebhook(models.Model):
    _inherit = 'res.partner'

    def write(self, vals):
        res = super().write(vals)
        champs_dsm = ['dsm_points', 'dsm_niveau', 'dsm_num_carte']
        if any(champ in vals for champ in champs_dsm):
            for partner in self:
                envoyer_webhook('/webhook/points', {
                    'partner_id': partner.id,
                    'dsm_num_carte': partner.dsm_num_carte,
                    'points_apres': partner.dsm_points,
                    'points_gagnes': vals.get('dsm_points', 0),
                    'description': 'Mise à jour points DSM',
                })
        return res
