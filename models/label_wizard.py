from odoo import models, fields, api
import base64


class ProductLabelWizard(models.TransientModel):
    _name = 'product.label.wizard'
    _description = 'Wizard to print product labels'

    product_ids = fields.Many2many('product.product', string='Products')
    copies = fields.Integer(string='Copies per product', default=1)

    def action_print_labels(self):
        """Render the labels PDF, create a `jaysamuebles.labels.report` record
        storing the generated PDF and open its form view."""
        if not self.product_ids:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'No products',
                    'message': 'Please select at least one product to print labels.',
                    'sticky': False,
                },
            }
        report = self.env.ref('jaysamuebles_labels.action_report_product_labels')
        pdf_bytes, _ = report._render_qweb_pdf(
            'jaysamuebles_labels.action_report_product_labels',
            res_ids=self.product_ids.ids,
        )
        pdf_b64 = base64.b64encode(pdf_bytes).decode('ascii')

        report_rec = self.env['jaysamuebles.labels.report'].create({
            'name': 'Labels %s' % fields.Datetime.now(),
            'product_ids': [(6, 0, self.product_ids.ids)],
            'copies': self.copies,
            'pdf_file': pdf_b64,
        })

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'jaysamuebles.labels.report',
            'view_mode': 'form',
            'res_id': report_rec.id,
            'target': 'current',
        }
