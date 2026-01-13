from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError


@tagged('-standard', 'jaysamuebles_labels')
class TestLabelPreviewWizard(TransactionCase):
    
    def setUp(self):
        super().setUp()
        # Create test products
        self.product_1 = self.env['product.product'].create({
            'name': 'Test Product 1',
            'default_code': 'TP001',
        })
        self.product_2 = self.env['product.product'].create({
            'name': 'Test Product 2',
            'default_code': 'TP002',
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
        
        # Create wizard
        self.wizard = self.env['jaysamuebles.labels.preview.wizard'].create({
            'report_id': self.report.id,
            'sheet_id': self.label_sheet.id,
        })
    
    def test_wizard_creation(self):
        """Test wizard creation with required fields"""
        self.assertEqual(self.wizard.report_id, self.report)
        self.assertEqual(self.wizard.sheet_id, self.label_sheet)
    
    def test_wizard_default_sheet(self):
        """Test wizard default sheet selection"""
        wizard = self.env['jaysamuebles.labels.preview.wizard'].create({
            'report_id': self.report.id,
        })
        self.assertTrue(wizard.sheet_id, "Wizard should have a default sheet")
    
    def test_action_print_labels_with_products(self):
        """Test print labels action with products"""
        result = self.wizard.action_print_labels()
        
        self.assertEqual(result['type'], 'ir.actions.act_url')
        self.assertEqual(result['target'], 'blank')
        self.assertIn('/labels/print-preview', result['url'])
        self.assertIn('product_ids=', result['url'])
        self.assertIn('sheet_id=', result['url'])
        
        # Check that sheet was saved to report
        self.assertEqual(self.report.sheet_id, self.label_sheet)
    
    def test_action_print_labels_no_products(self):
        """Test print labels action without products"""
        # Create report without products
        empty_report = self.env['jaysamuebles.labels.report'].create({
            'name': 'Empty Report',
        })
        
        wizard = self.env['jaysamuebles.labels.preview.wizard'].create({
            'report_id': empty_report.id,
            'sheet_id': self.label_sheet.id,
        })
        
        result = wizard.action_print_labels()
        
        self.assertEqual(result['type'], 'ir.actions.client')
        self.assertEqual(result['tag'], 'display_notification')
        self.assertEqual(result['params']['title'], 'No products')
        self.assertEqual(result['params']['message'], 'Please add at least one product before previewing.')
        self.assertFalse(result['params']['sticky'])
    
    def test_action_print_labels_url_format(self):
        """Test URL format for print preview"""
        result = self.wizard.action_print_labels()
        url = result['url']
        
        # Check URL structure
        self.assertTrue(url.startswith('/labels/print-preview?'))
        self.assertIn('product_ids=1,2', url)
        self.assertIn(f'sheet_id={self.label_sheet.id}', url)
    
    def test_action_print_labels_single_product(self):
        """Test print labels with single product"""
        # Create report with single product
        single_report = self.env['jaysamuebles.labels.report'].create({
            'name': 'Single Product Report',
            'product_ids': [(6, 0, [self.product_1.id])],
        })
        
        wizard = self.env['jaysamuebles.labels.preview.wizard'].create({
            'report_id': single_report.id,
            'sheet_id': self.label_sheet.id,
        })
        
        result = wizard.action_print_labels()
        url = result['url']
        
        self.assertIn('product_ids=1', url)
    
    def test_sheet_assignment_to_report(self):
        """Test that selected sheet is assigned to report"""
        # Create different sheet
        new_sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'New Sheet',
            'page_width': 210.0,
            'page_height': 297.0,
        })
        
        # Update wizard sheet
        self.wizard.sheet_id = new_sheet
        self.wizard.action_print_labels()
        
        # Check that report sheet was updated
        self.assertEqual(self.report.sheet_id, new_sheet)
    
    def test_wizard_validation_report_required(self):
        """Test validation that report is required"""
        with self.assertRaises(ValidationError):
            self.env['jaysamuebles.labels.preview.wizard'].create({
                'sheet_id': self.label_sheet.id,
            })
    
    def test_wizard_validation_sheet_required(self):
        """Test validation that sheet is required"""
        with self.assertRaises(ValidationError):
            self.env['jaysamuebles.labels.preview.wizard'].create({
                'report_id': self.report.id,
            })
    
    def test_multiple_wizards_same_report(self):
        """Test creating multiple wizards for same report"""
        wizard2 = self.env['jaysamuebles.labels.preview.wizard'].create({
            'report_id': self.report.id,
            'sheet_id': self.label_sheet.id,
        })
        
        self.assertNotEqual(self.wizard.id, wizard2.id)
        self.assertEqual(self.wizard.report_id, wizard2.report_id)
    
    def test_wizard_with_different_sheet(self):
        """Test wizard with different sheet selection"""
        new_sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'Alternative Sheet',
            'page_width': 297.0,
            'page_height': 210.0,
        })
        
        wizard_new = self.env['jaysamuebles.labels.preview.wizard'].create({
            'report_id': self.report.id,
            'sheet_id': new_sheet.id,
        })
        
        self.assertEqual(wizard_new.sheet_id, new_sheet)
        
        result = wizard_new.action_print_labels()
        url = result['url']
        self.assertIn(f'sheet_id={new_sheet.id}', url)
