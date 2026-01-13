from odoo import http
from odoo.http import request, Response
import base64
import hashlib
import time


class LabelReportController(http.Controller):
    
    @http.route('/labels/pdf-content/<string:token>', type='http', auth='user')
    def pdf_content(self, token, **kwargs):
        """Serve the PDF content for embedding in iframe"""
        try:
            # Get PDF from session using token
            session_key = f'label_pdf_{token}'
            pdf_data = request.session.get(session_key)
            
            if not pdf_data:
                return Response("<h1>Error</h1><p>PDF not found or expired</p>", status=404)
            
            pdf_bytes = base64.b64decode(pdf_data)
            
            # Return PDF with headers that allow inline display
            headers = [
                ('Content-Type', 'application/pdf'),
                ('Content-Disposition', 'inline; filename="labels.pdf"'),
                ('Content-Length', str(len(pdf_bytes))),
                ('Cache-Control', 'no-cache, no-store, must-revalidate'),
            ]
            
            return Response(pdf_bytes, headers=headers)
            
        except Exception as e:
            import traceback
            error_msg = traceback.format_exc()
            return Response(f"<h1>Error</h1><pre>{error_msg}</pre>", mimetype='text/html', status=500)
    
    @http.route('/labels/print-preview', type='http', auth='user')
    def print_preview(self, product_ids=None, sheet_id=None, test_fill=None, **kwargs):
        """Generate PDF and display in HTML for printing"""
        try:
            if not product_ids:
                return Response("<h1>Error</h1><p>No products to print</p>", mimetype='text/html')
            
            # Parse product IDs
            product_ids_list = [int(id) for id in product_ids.split(',') if id]
            sheet_id_int = int(sheet_id) if sheet_id else 0
            
            if not product_ids_list:
                return Response("<h1>Error</h1><p>No products to print</p>", mimetype='text/html')
            
            # Get report and generate PDF
            env = request.env
            report = env.ref('jaysamuebles_labels.action_report_product_labels')

            if test_fill and product_ids_list and sheet_id_int:
                sheet = env['jaysamuebles.labels.sheet'].browse(sheet_id_int).exists()
                if sheet:
                    labels_per_page = (sheet.columns or 1) * (sheet.rows or 1)
                    product_ids_list = [product_ids_list[0]] * max(1, labels_per_page)
            
            # Render PDF with sheet_id in context
            pdf_content, _ = report.with_context(sheet_id=sheet_id_int)._render_qweb_pdf(
                'jaysamuebles_labels.action_report_product_labels',
                res_ids=product_ids_list,
            )

            # Serve PDF directly (inline) so printing uses the report paperformat
            headers = [
                ('Content-Type', 'application/pdf'),
                ('Content-Disposition', 'inline; filename="labels.pdf"'),
                ('Content-Length', str(len(pdf_content))),
                ('Cache-Control', 'no-cache, no-store, must-revalidate'),
            ]
            return Response(pdf_content, headers=headers)
            
        except Exception as e:
            import traceback
            error_msg = traceback.format_exc()
            return Response(f"<h1>Error</h1><pre>{error_msg}</pre>", mimetype='text/html')
