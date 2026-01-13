from odoo import models, fields, api
from odoo.exceptions import UserError
import base64
import copy
import io
import os
import zipfile
import xml.etree.ElementTree as ET
from odoo.modules.module import get_module_resource


class JaysamueblesLabelSheet(models.Model):
    _name = 'jaysamuebles.labels.sheet'
    _description = 'Label sheet configuration'

    _EUROSTILE_DATA_URL = None

    name = fields.Char(string='Name', required=True, default='Default sheet')
    page_width = fields.Float(string='Page width (mm)', default=210.0)
    page_height = fields.Float(string='Page height (mm)', default=297.0)
    columns = fields.Integer(string='Columns', default=2)
    rows = fields.Integer(string='Rows', default=4)
    label_width = fields.Float(string='Label width (mm)', default=70.0)
    label_height = fields.Float(string='Label height (mm)', default=35.0)
    margin_top = fields.Float(string='Top margin (mm)', default=6.0)
    margin_left = fields.Float(string='Left margin (mm)', default=6.0)
    margin_right = fields.Float(string='Right margin (mm)', default=6.0)
    margin_bottom = fields.Float(string='Bottom margin (mm)', default=6.0)
    gap_x = fields.Float(string='Horizontal label gap (mm)', default=-1.0)
    gap_y = fields.Float(string='Vertical label gap (mm)', default=-1.0)
    padding = fields.Float(string='Padding (mm)', default=2.0)

    docx_template = fields.Binary(string='DOCX Template')
    docx_template_filename = fields.Char(string='DOCX Template Filename')
    font_name = fields.Char(string='Font name', default='Eurostile')
    font_size = fields.Integer(string='Font size (general)', default=10)
    
    # Font sizes for each label element
    font_size_title = fields.Integer(string='Title font size', default=14, help='Font size for product name')
    font_size_reference = fields.Integer(string='Reference font size', default=10, help='Font size for Ref: line')
    font_size_barcode = fields.Integer(string='Barcode font size', default=10, help='Font size for Barcode: line')
    font_size_qty = fields.Integer(string='Quantity font size', default=10, help='Font size for Qty on hand: line')
    font_bold_title = fields.Boolean(string='Bold title', default=True, help='Make product name bold')

    # Spacing between rows (mm)
    spacing_after_title = fields.Float(string='Spacing after title (mm)', default=0.5)
    spacing_after_reference = fields.Float(string='Spacing after reference (mm)', default=0.5)
    spacing_after_price = fields.Float(string='Spacing after price (mm)', default=0.5)
    spacing_after_extra = fields.Float(string='Spacing after extra text (mm)', default=0.5)
    spacing_after_barcode = fields.Float(string='Spacing after barcode (mm)', default=0.5)
    spacing_after_qty = fields.Float(string='Spacing after qty (mm)', default=0.5)
    
    # Element Visibility & Content
    text_align = fields.Selection([
        ('left', 'Left'), 
        ('center', 'Center'), 
        ('right', 'Right')
    ], string='Text Align', default='center')
    
    show_price = fields.Boolean(string='Show Price', default=True)
    price_prefix = fields.Char(string='Price Prefix', default='RD$ ')
    extra_text = fields.Char(string='Extra Text', default='+ITBIS', help='Text to show below price (e.g. +ITBIS)')

    line1_source = fields.Selection([
        ('name_filtered', 'Product name (filtered)'),
        ('name_full', 'Product name (full)'),
        ('attribute', 'Product attribute'),
        ('default_code', 'Product code'),
        ('barcode', 'Barcode'),
        ('fixed', 'Fixed text'),
        ('blank', 'Blank'),
    ], string='Line 1', default='name_filtered')
    line1_attribute_name = fields.Char(string='Line 1 attribute')
    line1_fixed_text = fields.Char(string='Line 1 fixed text')
    line1_font_size = fields.Integer(string='Line 1 font size', default=14)

    line2_source = fields.Selection([
        ('name_filtered', 'Product name (filtered)'),
        ('name_full', 'Product name (full)'),
        ('attribute', 'Product attribute'),
        ('default_code', 'Product code'),
        ('barcode', 'Barcode'),
        ('fixed', 'Fixed text'),
        ('blank', 'Blank'),
    ], string='Line 2', default='blank')
    line2_attribute_name = fields.Char(string='Line 2 attribute')
    line2_fixed_text = fields.Char(string='Line 2 fixed text')
    line2_font_size = fields.Integer(string='Line 2 font size', default=10)

    line3_source = fields.Selection([
        ('name_filtered', 'Product name (filtered)'),
        ('name_full', 'Product name (full)'),
        ('attribute', 'Product attribute'),
        ('default_code', 'Product code'),
        ('barcode', 'Barcode'),
        ('fixed', 'Fixed text'),
        ('blank', 'Blank'),
    ], string='Line 3', default='default_code')
    line3_attribute_name = fields.Char(string='Line 3 attribute')
    line3_fixed_text = fields.Char(string='Line 3 fixed text')
    line3_font_size = fields.Integer(string='Line 3 font size', default=10)
    
    show_barcode = fields.Boolean(string='Show Barcode', default=False)
    show_qty = fields.Boolean(string='Show Quantity', default=False)
    
    # Font Sizes - Price
    font_size_price = fields.Integer(string='Price font size', default=16)
    font_size_extra = fields.Integer(string='Extra text font size', default=10, help='Font size for extra text like +ITBIS')

    # Preview section
    preview_product_id = fields.Many2one(
        'product.product',
        string='Preview product',
        help='Select a product to preview how the label will look'
    )
    preview_html = fields.Html(
        string='Label Preview',
        compute='_compute_preview_html',
        sanitize=False
    )
    preview_word_ids = fields.One2many(
        'jaysamuebles.labels.sheet.word',
        'sheet_id',
        string='Preview title words'
    )

    def _get_product_attribute_value(self, product, attribute_name):
        self.ensure_one()
        if not attribute_name:
            return ''
        attr_name = (attribute_name or '').strip().lower()
        if not attr_name:
            return ''

        values = []

        ptavs = getattr(product, 'product_template_attribute_value_ids', False)
        if ptavs:
            for ptav in ptavs:
                if (ptav.attribute_id.name or '').strip().lower() == attr_name:
                    values.append(ptav.name)

        pavs = getattr(product, 'attribute_value_ids', False)
        if pavs:
            for pav in pavs:
                if (pav.attribute_id.name or '').strip().lower() == attr_name:
                    values.append(pav.name)

        return ', '.join([v for v in values if v])

    def _get_line_value(self, product, source, attribute_name=None, fixed_text=None):
        self.ensure_one()
        if source == 'blank':
            return ''
        if source == 'name_filtered':
            return self._get_filtered_product_name(product)
        if source == 'name_full':
            return (product.display_name or '').strip()
        if source == 'default_code':
            return (product.default_code or '').strip()
        if source == 'barcode':
            return (product.barcode or '').strip()
        if source == 'fixed':
            return (fixed_text or '').strip()
        if source == 'attribute':
            return (self._get_product_attribute_value(product, attribute_name) or '').strip()
        return ''

    def _get_configured_text_lines(self, product):
        self.ensure_one()
        return [
            {
                'text': self._get_line_value(product, self.line1_source, self.line1_attribute_name, self.line1_fixed_text),
                'size': int(self.line1_font_size or 0) or int(self.font_size_title or 14),
                'spacing_mm': float(self.spacing_after_title or 0.0),
            },
            {
                'text': self._get_line_value(product, self.line2_source, self.line2_attribute_name, self.line2_fixed_text),
                'size': int(self.line2_font_size or 0) or int(self.font_size_reference or 10),
                'spacing_mm': float(self.spacing_after_reference or 0.0),
            },
            {
                'text': self._get_line_value(product, self.line3_source, self.line3_attribute_name, self.line3_fixed_text),
                'size': int(self.line3_font_size or 0) or int(self.font_size_reference or 10),
                'spacing_mm': 0.0,
            },
        ]

    def _sync_labels_paperformat(self):
        paperformat = self.env.ref('jaysamuebles_labels.paperformat_product_labels', raise_if_not_found=False)
        if not paperformat:
            return

        report_action = self.env.ref('jaysamuebles_labels.action_report_product_labels', raise_if_not_found=False)

        avery = self.env.ref('jaysamuebles_labels.label_sheet_avery_5434', raise_if_not_found=False)
        for record in self:
            if avery and record.id != avery.id:
                continue
            page_w = float(record.page_width or 0.0)
            page_h = float(record.page_height or 0.0)
            paperformat.sudo().write({
                'format': 'custom',
                'page_width': page_w,
                'page_height': page_h,
                'orientation': 'Portrait',
                'margin_top': 0,
                'margin_bottom': 0,
                'margin_left': 0,
                'margin_right': 0,
            })

            if report_action and report_action.paperformat_id.id != paperformat.id:
                report_action.sudo().write({'paperformat_id': paperformat.id})

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._sync_labels_paperformat()
        return records

    def write(self, vals):
        res = super().write(vals)
        self._sync_labels_paperformat()
        return res

    def action_print_test_labels(self):
        self.ensure_one()
        if not self.preview_product_id:
            raise UserError('Please select a Preview product first.')

        url = f'/labels/print-preview?product_ids={self.preview_product_id.id}&sheet_id={self.id}&test_fill=1'
        return {
            'type': 'ir.actions.act_url',
            'url': url,
            'target': 'blank',
        }

    def _generate_labels_docx(self, products):
        self.ensure_one()
        if not self.docx_template:
            raise UserError('Please upload a DOCX Template in PDF Settings first.')

        if isinstance(products, (list, tuple)):
            prod_ids = [int(pid) for pid in products if pid]
            unique = list(set(prod_ids))
            prod_recs = self.env['product.product'].browse(unique).exists()
            prod_map = {p.id: p for p in prod_recs}
            products_list = [prod_map.get(pid) for pid in prod_ids]
        else:
            products = products.filtered(lambda p: p.exists())
            products_list = list(products)

        if not products_list:
            raise UserError('No products to generate.')

        cols = self.columns or 1
        rows = self.rows or 1
        labels_per_page = cols * rows

        tpl_bytes = base64.b64decode(self.docx_template)
        zin = zipfile.ZipFile(io.BytesIO(tpl_bytes), 'r')
        try:
            doc_xml = zin.read('word/document.xml')
            tpl_files = {info.filename: zin.read(info.filename) for info in zin.infolist() if info.filename != 'word/document.xml'}
        finally:
            zin.close()

        ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        ET.register_namespace('w', ns['w'])

        root = ET.fromstring(doc_xml)
        body = root.find('w:body', ns)
        if body is None:
            raise UserError('Invalid DOCX template (missing document body).')

        sectpr = body.find('w:sectPr', ns)
        sectpr_index = None
        if sectpr is not None:
            sectpr_index = list(body).index(sectpr)

        def _body_insert(elem):
            nonlocal sectpr_index
            if sectpr_index is None:
                body.append(elem)
                return
            body.insert(sectpr_index, elem)
            sectpr_index += 1

        tbl = body.find('w:tbl', ns)
        if tbl is None:
            raise UserError('DOCX template must contain at least one table (2x5 labels).')

        tbl_template = copy.deepcopy(tbl)

        def _mm_to_twips(mm):
            return int(round((mm or 0.0) * (1440.0 / 25.4)))

        def _jc_value():
            align = (self.text_align or 'center').lower()
            if align in ('left', 'start'):
                return 'left'
            if align in ('right', 'end'):
                return 'right'
            return 'center'

        def _apply_tc_alignment(tc):
            tcpr = tc.find('w:tcPr', ns)
            if tcpr is None:
                tcpr = ET.SubElement(tc, f"{{{ns['w']}}}tcPr")
            valign = tcpr.find('w:vAlign', ns)
            if valign is None:
                valign = ET.SubElement(tcpr, f"{{{ns['w']}}}vAlign")
            valign.set(f"{{{ns['w']}}}val", 'center')

        def _make_p(text, bold=False, size_px=None, spacing_after_mm=None):
            p = ET.Element(f"{{{ns['w']}}}p")
            ppr = ET.SubElement(p, f"{{{ns['w']}}}pPr")
            jc = ET.SubElement(ppr, f"{{{ns['w']}}}jc")
            jc.set(f"{{{ns['w']}}}val", _jc_value())

            if spacing_after_mm is not None:
                sp = ET.SubElement(ppr, f"{{{ns['w']}}}spacing")
                sp.set(f"{{{ns['w']}}}after", str(_mm_to_twips(spacing_after_mm)))

            r = ET.SubElement(p, f"{{{ns['w']}}}r")
            rpr = ET.SubElement(r, f"{{{ns['w']}}}rPr")
            rfonts = ET.SubElement(rpr, f"{{{ns['w']}}}rFonts")
            font_name = self.font_name or 'Eurostile'
            rfonts.set(f"{{{ns['w']}}}ascii", font_name)
            rfonts.set(f"{{{ns['w']}}}hAnsi", font_name)
            rfonts.set(f"{{{ns['w']}}}cs", font_name)
            rfonts.set(f"{{{ns['w']}}}eastAsia", font_name)

            if size_px:
                half_points = int(round(float(size_px) * 2.0))
                sz = ET.SubElement(rpr, f"{{{ns['w']}}}sz")
                sz.set(f"{{{ns['w']}}}val", str(half_points))
                szcs = ET.SubElement(rpr, f"{{{ns['w']}}}szCs")
                szcs.set(f"{{{ns['w']}}}val", str(half_points))

            if bold:
                ET.SubElement(rpr, f"{{{ns['w']}}}b")

            t = ET.SubElement(r, f"{{{ns['w']}}}t")
            if text is None:
                text = ''
            if text.startswith(' ') or text.endswith(' ') or '\n' in text or '  ' in text:
                t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            t.text = text
            return p

        def _clear_and_fill_tc(tc, product):
            for child in list(tc):
                if child.tag != f"{{{ns['w']}}}tcPr":
                    tc.remove(child)

            _apply_tc_alignment(tc)

            if not product:
                tc.append(_make_p(''))
                return

            # Title (filtered) and Reference
            title = self._get_filtered_product_name(product)
            ref = product.default_code or ''
            tc.append(_make_p(title or (product.display_name or ''), bold=False, size_px=self.font_size_title or 14, spacing_after_mm=self.spacing_after_title or 0.0))
            tc.append(_make_p(ref, bold=False, size_px=self.font_size_reference or 10, spacing_after_mm=self.spacing_after_reference or 0.0))

            if self.show_price:
                price = product.list_price or 0.0
                price_str = f"{self.price_prefix or ''}{price:,.0f}".strip()
                tc.append(_make_p(price_str, bold=True, size_px=self.font_size_price or 16, spacing_after_mm=self.spacing_after_price or 0.0))
                if self.extra_text:
                    tc.append(_make_p(self.extra_text, bold=False, size_px=(self.font_size_extra or self.font_size_reference or 10), spacing_after_mm=self.spacing_after_extra or 0.0))
            else:
                tc.append(_make_p(''))

        def _fill_table(tbl_node, page_products):
            trs = tbl_node.findall('./w:tr', ns)
            if len(trs) < rows:
                raise UserError('DOCX template table must have %s rows for labels.' % rows)

            label_cells = []
            for tr in trs[:rows]:
                tcs = tr.findall('./w:tc', ns)
                if len(tcs) < cols:
                    raise UserError('DOCX template table must have %s columns for labels.' % cols)
                label_cells.extend(tcs[:cols])

            if len(label_cells) < labels_per_page:
                raise UserError('DOCX template table does not have enough cells for %s labels.' % labels_per_page)

            for i in range(labels_per_page):
                tc = label_cells[i]
                prod = page_products[i] if i < len(page_products) else False
                _clear_and_fill_tc(tc, prod)

        total_pages = (len(products_list) + labels_per_page - 1) // labels_per_page
        for page_index in range(total_pages):
            start = page_index * labels_per_page
            page_products = products_list[start:start + labels_per_page]

            if page_index == 0:
                _fill_table(tbl, page_products)
                continue

            page_break_p = ET.Element(f"{{{ns['w']}}}p")
            r = ET.SubElement(page_break_p, f"{{{ns['w']}}}r")
            br = ET.SubElement(r, f"{{{ns['w']}}}br")
            br.set(f"{{{ns['w']}}}type", 'page')
            _body_insert(page_break_p)

            new_tbl = copy.deepcopy(tbl_template)
            _fill_table(new_tbl, page_products)
            _body_insert(new_tbl)

        out_doc_xml = ET.tostring(root, encoding='utf-8', xml_declaration=True)

        out_buf = io.BytesIO()
        zout = zipfile.ZipFile(out_buf, 'w', compression=zipfile.ZIP_DEFLATED)
        try:
            zout.writestr('word/document.xml', out_doc_xml)
            for fn, content in tpl_files.items():
                zout.writestr(fn, content)
        finally:
            zout.close()

        return out_buf.getvalue()

    def _get_effective_gap_x(self):
        self.ensure_one()
        if self.gap_x is not None and self.gap_x >= 0:
            return self.gap_x
        cols = self.columns or 1
        if cols <= 1:
            return 0.0
        margin_right = self.margin_right if self.margin_right is not None else (self.margin_left or 0.0)
        avail = (self.page_width or 0.0) - (self.margin_left or 0.0) - (margin_right or 0.0)
        remaining = avail - cols * (self.label_width or 0.0)
        return max(0.0, remaining / (cols - 1))

    def _get_effective_gap_y(self):
        self.ensure_one()
        if self.gap_y is not None and self.gap_y >= 0:
            return self.gap_y
        rows = self.rows or 1
        if rows <= 1:
            return 0.0
        margin_bottom = self.margin_bottom if self.margin_bottom is not None else (self.margin_top or 0.0)
        avail = (self.page_height or 0.0) - (self.margin_top or 0.0) - (margin_bottom or 0.0)
        remaining = avail - rows * (self.label_height or 0.0)
        return max(0.0, remaining / (rows - 1))

    @api.depends('preview_product_id', 'label_width', 'label_height',
                 'page_width', 'page_height', 'columns', 'rows',
                 'margin_top', 'margin_left', 'margin_right', 'margin_bottom', 'gap_x', 'gap_y',
                 'font_name', 'font_size_title', 'font_size_reference',
                 'font_size_barcode', 'font_size_qty', 'font_bold_title', 'padding',
                 'spacing_after_title', 'spacing_after_reference', 'spacing_after_price',
                 'spacing_after_extra', 'spacing_after_barcode', 'spacing_after_qty',
                 'text_align', 'show_price', 'price_prefix', 'extra_text',
                 'show_barcode', 'show_qty', 'font_size_price', 'font_size_extra',
                 'preview_word_ids.include', 'preview_word_ids.word', 'preview_word_ids.sequence')
    def _compute_preview_html(self):
        for record in self:
            if not record.preview_product_id:
                record.preview_html = '''
                <div style="padding: 20px; text-align: center; color: #888; border: 2px dashed #ccc; border-radius: 8px;">
                    <p style="margin: 0;">👆 Selecciona un producto arriba para ver la vista previa del label</p>
                </div>
                '''
                continue

            product = record.preview_product_id
            
            # Convert mm to pixels (approximately 3.78 px per mm for screen)
            page_width_px = record.page_width * 3.78
            page_height_px = record.page_height * 3.78
            label_width_px = record.label_width * 3.78
            label_height_px = record.label_height * 3.78
            padding_px = record.padding * 3.78
            margin_top_px = record.margin_top * 3.78
            margin_left_px = record.margin_left * 3.78
            margin_right_px = record.margin_right * 3.78
            margin_bottom_px = record.margin_bottom * 3.78

            gap_x_mm = record._get_effective_gap_x()
            gap_y_mm = record._get_effective_gap_y()
            gap_x_px = gap_x_mm * 3.78
            gap_y_px = gap_y_mm * 3.78

            spacing_title_mm = record.spacing_after_title or 0.0
            spacing_reference_mm = record.spacing_after_reference or 0.0
            spacing_price_mm = record.spacing_after_price or 0.0
            spacing_extra_mm = record.spacing_after_extra or 0.0
            spacing_barcode_mm = record.spacing_after_barcode or 0.0
            spacing_qty_mm = record.spacing_after_qty or 0.0
            
            font_family = record.font_name or 'Eurostile'
            text_align = record.text_align

            # Title (filtered name) and reference
            title_text = record._get_filtered_product_name(product)
            content_html = f'''
                <div style="font-size: {record.font_size_title}px; font-weight: normal; margin-bottom: {spacing_title_mm}mm; line-height: 1.2; overflow: hidden; white-space: normal;">
                    {title_text or (product.display_name or 'Product Name')}
                </div>
                <div style="font-size: {record.font_size_reference}px; font-weight: normal; margin-bottom: {spacing_reference_mm}mm;">
                    {product.default_code or 'N/A'}
                </div>
            '''
            
            if record.show_price:
                price = product.list_price
                price_str = f"{record.price_prefix}{price:,.0f}" if record.price_prefix else f"{price:,.0f}"
                content_html += f'''
                    <div style="font-size: {record.font_size_price}px; font-weight: bold; margin: 0 0 {spacing_price_mm}mm 0; display: block; padding: 0 5px; line-height: 1;">
                        <span style="white-space: nowrap;">{price_str}</span>
                    </div>
                '''
                if record.extra_text:
                    extra_size = record.font_size_extra or record.font_size_reference
                    content_html += f'''
                        <div style="font-size: {extra_size}px; font-weight: normal; margin: 0 0 {spacing_extra_mm}mm 0; line-height: 1;">
                            {record.extra_text}
                        </div>
                    '''

            if record.show_barcode:
                content_html += f'''
                    <div style="font-size: {record.font_size_barcode}px; margin: 0 0 {spacing_barcode_mm}mm 0;">
                        <strong>Barcode:</strong> {product.barcode or 'N/A'}
                    </div>
                '''
                
            if record.show_qty:
                content_html += f'''
                    <div style="font-size: {record.font_size_qty}px; margin: 0 0 {spacing_qty_mm}mm 0;">
                        <strong>Qty:</strong> {product.qty_available:.0f}
                    </div>
                '''
            
            # Build a full page preview with multiple labels (columns x rows)
            labels_per_page = (record.columns or 1) * (record.rows or 1)
            labels_html = ''
            for _ in range(labels_per_page):
                labels_html += f'''
                    <div style="
                        width: {label_width_px}px;
                        height: {label_height_px}px;
                        border: 2px solid #222;
                        border-radius: 4px;
                        padding: {padding_px}px;
                        font-family: "{font_family}", sans-serif;
                        background: white;
                        overflow: hidden;
                        text-align: {text_align};
                    ">
                        {content_html}
                    </div>
                '''

            content_w_px = (record.columns or 1) * label_width_px + ((record.columns or 1) - 1) * gap_x_px
            content_h_px = (record.rows or 1) * label_height_px + ((record.rows or 1) - 1) * gap_y_px
            pad_left_px = margin_left_px + max(0.0, (page_width_px - (margin_left_px + margin_right_px) - content_w_px) / 2.0)
            pad_top_px = margin_top_px + max(0.0, (page_height_px - (margin_top_px + margin_bottom_px) - content_h_px) / 2.0)

            record.preview_html = f'''
            <div style="display: flex; flex-direction: column; align-items: center; padding: 20px; background: #f5f5f5; border-radius: 8px;">
                <div style="margin-bottom: 10px; color: #666; font-size: 12px;">
                    📏 Hoja: {record.page_width} x {record.page_height} mm - Labels: {record.columns} x {record.rows}
                </div>
                <div style="
                    width: {page_width_px}px;
                    height: {page_height_px}px;
                    border: 2px solid #222;
                    border-radius: 4px;
                    font-family: {font_family}, sans-serif;
                    background: white;
                    overflow: hidden;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.15);
                    text-align: {text_align};
                    box-sizing: border-box;
                    padding-top: {pad_top_px}px;
                    padding-left: {pad_left_px}px;
                    display: grid;
                    grid-template-columns: repeat({record.columns or 1}, {label_width_px}px);
                    grid-column-gap: {gap_x_px}px;
                    grid-row-gap: {gap_y_px}px;
                ">
                    {labels_html}
                </div>
            </div>
            '''

    def _get_eurostile_data_url(self):
        if JaysamueblesLabelSheet._EUROSTILE_DATA_URL:
            return JaysamueblesLabelSheet._EUROSTILE_DATA_URL

        font_path = get_module_resource('jaysamuebles_labels', 'static', 'src', 'fonts', 'EUROSTI_0.TTF')
        if not font_path:
            JaysamueblesLabelSheet._EUROSTILE_DATA_URL = ''
            return JaysamueblesLabelSheet._EUROSTILE_DATA_URL

        with open(font_path, 'rb') as f:
            font_b64 = base64.b64encode(f.read()).decode('ascii')
        JaysamueblesLabelSheet._EUROSTILE_DATA_URL = f"data:font/truetype;base64,{font_b64}"
        return JaysamueblesLabelSheet._EUROSTILE_DATA_URL

    def _get_filtered_product_name(self, product):
        """Return the product name filtered according to the sheet's
        per-word configuration.

        The configuration is based on the words of the preview product name:
        each word has a position (sequence) and an "include" flag. For any
        given product, we apply the same word positions, so the user can
        effectively choose things like "use only the first 2 words" or
        "skip the 3rd word".
        """
        self.ensure_one()
        full_name = (product.display_name or '').strip()
        if not full_name:
            return ''

        words = full_name.split()

        # If there is no explicit configuration, keep the full name
        if not self.preview_word_ids:
            return full_name

        included_indexes = [
            word.sequence - 1
            for word in self.preview_word_ids
            if word.include and word.sequence
        ]

        if not included_indexes:
            return full_name

        filtered_words = [
            word
            for idx, word in enumerate(words)
            if idx in included_indexes
        ]

        return ' '.join(filtered_words) or full_name

    @api.onchange('preview_product_id')
    def _onchange_preview_product_id(self):
        """When the preview product changes, regenerate the list of
        title words so the user can select which ones to include.
        """
        for record in self:
            # Clear existing words
            record.preview_word_ids = [(5, 0, 0)]

            if not record.preview_product_id:
                continue

            name = (record.preview_product_id.display_name or '').strip()
            if not name:
                continue

            words = name.split()
            values = []
            for idx, word in enumerate(words, start=1):
                values.append((0, 0, {
                    'sequence': idx,
                    'word': word,
                    'include': True,
                }))

            record.preview_word_ids = values


class JaysamueblesLabelSheetWord(models.Model):
    _name = 'jaysamuebles.labels.sheet.word'
    _description = 'Label sheet title word configuration'

    sheet_id = fields.Many2one(
        'jaysamuebles.labels.sheet',
        string='Sheet',
        ondelete='cascade',
    )
    sequence = fields.Integer(string='Order')
    word = fields.Char(string='Word')
    include = fields.Boolean(string='Include in title', default=True)


