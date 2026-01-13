from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError
import base64


@tagged('-standard', 'jaysamuebles_labels')
class TestLabelSheet(TransactionCase):
    
    def setUp(self):
        super().setUp()
        # Create test label sheet
        self.label_sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'Test Sheet',
            'page_width': 210.0,
            'page_height': 297.0,
            'columns': 2,
            'rows': 4,
            'label_width': 70.0,
            'label_height': 35.0,
        })
    
    def test_sheet_creation_defaults(self):
        """Test label sheet creation with default values"""
        sheet = self.env['jaysamuebles.labels.sheet'].create({})
        
        self.assertEqual(sheet.name, 'Default sheet', "Default name should be 'Default sheet'")
        self.assertEqual(sheet.page_width, 210.0, "Default page width should be 210.0")
        self.assertEqual(sheet.page_height, 297.0, "Default page height should be 297.0")
        self.assertEqual(sheet.columns, 2, "Default columns should be 2")
        self.assertEqual(sheet.rows, 4, "Default rows should be 4")
        self.assertEqual(sheet.label_width, 70.0, "Default label width should be 70.0")
        self.assertEqual(sheet.label_height, 35.0, "Default label height should be 35.0")
        self.assertEqual(sheet.font_name, 'Eurostile', "Default font should be Eurostile")
        self.assertEqual(sheet.font_size, 10, "Default font size should be 10")
        self.assertTrue(sheet.font_bold_title, "Title should be bold by default")
    
    def test_sheet_creation_custom_values(self):
        """Test label sheet creation with custom values"""
        sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'Custom Sheet',
            'page_width': 297.0,
            'page_height': 210.0,
            'columns': 3,
            'rows': 5,
            'label_width': 80.0,
            'label_height': 40.0,
            'font_name': 'Arial',
            'font_size': 12,
            'font_bold_title': False,
        })
        
        self.assertEqual(sheet.name, 'Custom Sheet')
        self.assertEqual(sheet.page_width, 297.0)
        self.assertEqual(sheet.page_height, 210.0)
        self.assertEqual(sheet.columns, 3)
        self.assertEqual(sheet.rows, 5)
        self.assertEqual(sheet.label_width, 80.0)
        self.assertEqual(sheet.label_height, 40.0)
        self.assertEqual(sheet.font_name, 'Arial')
        self.assertEqual(sheet.font_size, 12)
        self.assertFalse(sheet.font_bold_title)
    
    def test_font_sizes_configuration(self):
        """Test individual font size configuration"""
        sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'Font Test Sheet',
            'font_size_title': 16,
            'font_size_reference': 12,
            'font_size_barcode': 14,
            'font_size_qty': 11,
        })
        
        self.assertEqual(sheet.font_size_title, 16)
        self.assertEqual(sheet.font_size_reference, 12)
        self.assertEqual(sheet.font_size_barcode, 14)
        self.assertEqual(sheet.font_size_qty, 11)
    
    def test_spacing_configuration(self):
        """Test spacing configuration"""
        sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'Spacing Test Sheet',
            'spacing_after_title': 1.0,
            'spacing_after_reference': 0.8,
            'spacing_after_price': 0.6,
            'spacing_after_extra': 0.4,
            'spacing_after_barcode': 0.2,
        })
        
        self.assertEqual(sheet.spacing_after_title, 1.0)
        self.assertEqual(sheet.spacing_after_reference, 0.8)
        self.assertEqual(sheet.spacing_after_price, 0.6)
        self.assertEqual(sheet.spacing_after_extra, 0.4)
        self.assertEqual(sheet.spacing_after_barcode, 0.2)
    
    def test_margins_configuration(self):
        """Test margins configuration"""
        sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'Margins Test Sheet',
            'margin_top': 10.0,
            'margin_left': 15.0,
            'margin_right': 12.0,
            'margin_bottom': 8.0,
        })
        
        self.assertEqual(sheet.margin_top, 10.0)
        self.assertEqual(sheet.margin_left, 15.0)
        self.assertEqual(sheet.margin_right, 12.0)
        self.assertEqual(sheet.margin_bottom, 8.0)
    
    def test_gap_configuration(self):
        """Test gap configuration"""
        sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'Gap Test Sheet',
            'gap_x': 2.0,
            'gap_y': 3.0,
        })
        
        self.assertEqual(sheet.gap_x, 2.0)
        self.assertEqual(sheet.gap_y, 3.0)
    
    def test_negative_dimensions_validation(self):
        """Test validation for negative dimensions"""
        with self.assertRaises(ValidationError):
            self.env['jaysamuebles.labels.sheet'].create({
                'name': 'Invalid Sheet',
                'page_width': -10.0,
            })
        
        with self.assertRaises(ValidationError):
            self.env['jaysamuebles.labels.sheet'].create({
                'name': 'Invalid Sheet',
                'label_width': -5.0,
            })
    
    def test_zero_dimensions_validation(self):
        """Test validation for zero dimensions"""
        with self.assertRaises(ValidationError):
            self.env['jaysamuebles.labels.sheet'].create({
                'name': 'Invalid Sheet',
                'columns': 0,
            })
        
        with self.assertRaises(ValidationError):
            self.env['jaysamuebles.labels.sheet'].create({
                'name': 'Invalid Sheet',
                'rows': 0,
            })
    
    def test_docx_template_upload(self):
        """Test DOCX template upload"""
        # Create a dummy DOCX file content
        docx_content = b'dummy docx content'
        docx_b64 = base64.b64encode(docx_content).decode('ascii')
        
        sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'DOCX Test Sheet',
            'docx_template': docx_b64,
            'docx_template_filename': 'test_template.docx',
        })
        
        self.assertEqual(sheet.docx_template_filename, 'test_template.docx')
        self.assertTrue(sheet.docx_template)
    
    def test_padding_configuration(self):
        """Test padding configuration"""
        sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'Padding Test Sheet',
            'padding': 5.0,
        })
        
        self.assertEqual(sheet.padding, 5.0)
