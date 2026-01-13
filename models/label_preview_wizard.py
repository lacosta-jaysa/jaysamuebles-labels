from odoo import models, fields
import base64


class JaysamueblesLabelsPreviewWizard(models.TransientModel):
    _name = 'jaysamuebles.labels.preview.wizard'
    _description = 'Preview label sheet selection'

    report_id = fields.Many2one('jaysamuebles.labels.report', string='Report', required=True)
    sheet_id = fields.Many2one(
        'jaysamuebles.labels.sheet',
        string='Label Sheet',
        required=True,
        default=lambda self: (self.env.ref('jaysamuebles_labels.label_sheet_avery_5434', raise_if_not_found=False) or self.env['jaysamuebles.labels.sheet']).id,
    )

    def action_print_labels(self):
        self.ensure_one()
        product_ids = self.report_id.product_ids.ids
        if not product_ids:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'No products',
                    'message': 'Please add at least one product before previewing.',
                    'sticky': False,
                },
            }
        # Save selected sheet to report for history
        self.report_id.sheet_id = self.sheet_id
        
        # Build URL to print preview controller
        product_ids_str = ','.join(map(str, product_ids))
        url = f'/labels/print-preview?product_ids={product_ids_str}&sheet_id={self.sheet_id.id}'
        
        # Open in new window for automatic print dialog
        return {
            'type': 'ir.actions.act_url',
            'url': url,
            'target': 'blank',
        }

    def action_download_docx(self):
        self.ensure_one()

        products = self.report_id.product_ids
        if not products:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'No products',
                    'message': 'Please add at least one product before generating DOCX.',
                    'sticky': False,
                },
            }

        copies = int(self.report_id.copies or 1)
        if copies < 1:
            copies = 1

        product_ids_list = []
        for p in products:
            product_ids_list.extend([p.id] * copies)

        docx_bytes = self.sheet_id._generate_labels_docx(product_ids_list)

        filename = f"labels_{fields.Datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        attachment = self.env['ir.attachment'].sudo().create({
            'name': filename,
            'type': 'binary',
            'datas': base64.b64encode(docx_bytes).decode('ascii'),
            'mimetype': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }
