from odoo import models, fields
import base64


class JaysamueblesLabelsReport(models.Model):
    _name = 'jaysamuebles.labels.report'
    _description = 'Generated Labels PDF'

    name = fields.Char(string='Name', default=lambda self: 'Labels %s' % fields.Datetime.now(), required=True)
    product_ids = fields.Many2many('product.product', string='Products')
    copies = fields.Integer(string='Copies per product', default=1)
    pdf_file = fields.Binary('PDF File', readonly=True)
    create_date = fields.Datetime(string='Created on', readonly=True)
    sheet_id = fields.Many2one('jaysamuebles.labels.sheet', string='Label Sheet', help='Sheet template used for label layout')

    def action_generate_pdf(self):
        self.ensure_one()
        # Open transient wizard with report_id in context
        action = self.env.ref('jaysamuebles_labels.action_labels_preview_wizard').read()[0]

        # Determine default sheet by product category keywords
        sheet_default = self.env.ref('jaysamuebles_labels.label_sheet_avery_5434', raise_if_not_found=False)
        sheet_sillas = self.env.ref('jaysamuebles_labels.label_sheet_avery_5434_sillas', raise_if_not_found=False)
        sheet_mobiliario = self.env.ref('jaysamuebles_labels.label_sheet_avery_5434_mobiliario', raise_if_not_found=False)

        first_product = self.product_ids[:1]
        if first_product:
            cat = first_product.categ_id
            cat_name = (getattr(cat, 'complete_name', None) or getattr(cat, 'name', '') or '').lower()
            if 'silla' in cat_name and sheet_sillas:
                sheet_default = sheet_sillas
            elif 'mobili' in cat_name and sheet_mobiliario:
                sheet_default = sheet_mobiliario

        action['context'] = {
            'default_report_id': self.id,
            'default_sheet_id': sheet_default.id if sheet_default else False,
        }
        return action

    def action_download_pdf(self):
        return {
            'type': 'ir.actions.act_url',
            'url': '/web/content/%s/pdf_file/%s?download=true' % (self.id, self._name),
            'target': 'self',
        }
