from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError


@tagged('-standard', 'jaysamuebles_labels')
class TestLabelReport(TransactionCase):
    
    def setUp(self):
        super().setUp()
        # Create test products
        self.product_1 = self.env['product.product'].create({
            'name': 'Test Chair',
            'default_code': 'TC001',
        })
        self.product_2 = self.env['product.product'].create({
            'name': 'Test Table',
            'default_code': 'TT001',
        })
        
        # Create label sheet
        self.label_sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'Test Sheet',
            'page_width': 210.0,
            'page_height': 297.0,
            'columns': 2,
            'rows': 4,
            'label_width': 70.0,
            'label_height': 35.0,
        })
        
        # Create report
        self.report = self.env['jaysamuebles.labels.report'].create({
            'name': 'Test Report',
            'product_ids': [(6, 0, [self.product_1.id, self.product_2.id])],
            'copies': 1,
            'sheet_id': self.label_sheet.id,
        })
    
    def test_report_creation(self):
        """Test report creation with default values"""
        report = self.env['jaysamuebles.labels.report'].create({})
        self.assertTrue(report.name.startswith('Labels'), "Default name should start with 'Labels'")
        self.assertEqual(report.copies, 1, "Default copies should be 1")
        self.assertFalse(report.product_ids, "Product IDs should be empty by default")
    
    def test_report_with_products(self):
        """Test report creation with products and sheet"""
        self.assertEqual(len(self.report.product_ids), 2, "Report should have 2 products")
        self.assertEqual(self.report.copies, 1, "Report should have 1 copy")
        self.assertEqual(self.report.sheet_id, self.label_sheet, "Report should have label sheet")
    
    def test_name_default_value(self):
        """Test default name generation"""
        report = self.env['jaysamuebles.labels.report'].create({})
        self.assertTrue(report.name.startswith('Labels '), "Name should start with 'Labels '")
        self.assertIn(str(report.create_date.year), report.name, "Name should contain year")
    
    def test_action_generate_pdf(self):
        """Test PDF generation action"""
        result = self.report.action_generate_pdf()
        
        self.assertEqual(result['type'], 'ir.actions.act_window')
        self.assertEqual(result['res_model'], 'jaysamuebles.labels.preview.wizard')
        self.assertIn('context', result)
        
        context = result['context']
        self.assertEqual(context['default_report_id'], self.report.id)
        self.assertEqual(context['default_sheet_id'], self.label_sheet.id)
    
    def test_action_download_pdf(self):
        """Test PDF download action"""
        result = self.report.action_download_pdf()
        
        self.assertEqual(result['type'], 'ir.actions.act_url')
        self.assertIn('/web/content/', result['url'])
        self.assertIn('download=true', result['url'])
        self.assertEqual(result['target'], 'self')
    
    def test_sheet_selection_by_category_chair(self):
        """Test automatic sheet selection for chair category"""
        # Create chair category
        chair_category = self.env['product.category'].create({
            'name': 'Sillas',
        })
        
        # Create product with chair category
        chair_product = self.env['product.product'].create({
            'name': 'Test Chair Product',
            'categ_id': chair_category.id,
        })
        
        # Create report with chair product
        chair_report = self.env['jaysamuebles.labels.report'].create({
            'product_ids': [(6, 0, [chair_product.id])],
        })
        
        result = chair_report.action_generate_pdf()
        context = result['context']
        
        # Should select chair-specific sheet if available
        self.assertIn('default_sheet_id', context)
    
    def test_sheet_selection_by_category_furniture(self):
        """Test automatic sheet selection for furniture category"""
        # Create furniture category
        furniture_category = self.env['product.category'].create({
            'name': 'Mobiliario',
        })
        
        # Create product with furniture category
        furniture_product = self.env['product.product'].create({
            'name': 'Test Furniture Product',
            'categ_id': furniture_category.id,
        })
        
        # Create report with furniture product
        furniture_report = self.env['jaysamuebles.labels.report'].create({
            'product_ids': [(6, 0, [furniture_product.id])],
        })
        
        result = furniture_report.action_generate_pdf()
        context = result['context']
        
        # Should select furniture-specific sheet if available
        self.assertIn('default_sheet_id', context)
    
    def test_sheet_selection_default(self):
        """Test default sheet selection"""
        # Create product with generic category
        generic_category = self.env['product.category'].create({
            'name': 'General Products',
        })
        
        generic_product = self.env['product.product'].create({
            'name': 'Generic Product',
            'categ_id': generic_category.id,
        })
        
        generic_report = self.env['jaysamuebles.labels.report'].create({
            'product_ids': [(6, 0, [generic_product.id])],
        })
        
        result = generic_report.action_generate_pdf()
        context = result['context']
        
        # Should select default sheet
        self.assertIn('default_sheet_id', context)
    
    def test_report_without_products(self):
        """Test report without products"""
        empty_report = self.env['jaysamuebles.labels.report'].create({})
        result = empty_report.action_generate_pdf()
        
        self.assertEqual(result['type'], 'ir.actions.act_window')
        self.assertIn('context', result)
        context = result['context']
        self.assertEqual(context['default_report_id'], empty_report.id)
