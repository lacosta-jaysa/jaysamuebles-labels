from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError


@tagged('-standard', 'jaysamuebles_labels')
class TestLabelWizard(TransactionCase):
    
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
        
        # Create wizard instance
        self.wizard = self.env['product.label.wizard'].create({
            'product_ids': [(6, 0, [self.product_1.id, self.product_2.id])],
            'copies': 2,
        })
    
    def test_wizard_creation(self):
        """Test wizard creation with default values"""
        wizard = self.env['product.label.wizard'].create({})
        self.assertEqual(wizard.copies, 1, "Default copies should be 1")
        self.assertFalse(wizard.product_ids, "Product IDs should be empty by default")
    
    def test_wizard_with_products(self):
        """Test wizard creation with products"""
        self.assertEqual(len(self.wizard.product_ids), 2, "Wizard should have 2 products")
        self.assertEqual(self.wizard.copies, 2, "Wizard should have 2 copies")
    
    def test_action_print_labels_no_products(self):
        """Test print labels action without products"""
        wizard_no_products = self.env['product.label.wizard'].create({})
        result = wizard_no_products.action_print_labels()
        
        self.assertEqual(result['type'], 'ir.actions.client')
        self.assertEqual(result['tag'], 'display_notification')
        self.assertEqual(result['params']['title'], 'No products')
    
    def test_action_print_labels_with_products(self):
        """Test print labels action with products"""
        result = self.wizard.action_print_labels()
        
        self.assertEqual(result['type'], 'ir.actions.act_window')
        self.assertEqual(result['res_model'], 'jaysamuebles.labels.report')
        self.assertEqual(result['view_mode'], 'form')
        self.assertIn('res_id', result)
        
        # Check that report record was created
        report = self.env['jaysamuebles.labels.report'].browse(result['res_id'])
        self.assertTrue(report.exists(), "Report should be created")
        self.assertEqual(len(report.product_ids), 2, "Report should have 2 products")
        self.assertEqual(report.copies, 2, "Report should have 2 copies")
        self.assertTrue(report.pdf_file, "PDF file should be generated")
    
    def test_copies_validation(self):
        """Test copies field validation"""
        # Test negative copies
        with self.assertRaises(ValidationError):
            self.env['product.label.wizard'].create({
                'product_ids': [(6, 0, [self.product_1.id])],
                'copies': -1,
            })
        
        # Test zero copies
        with self.assertRaises(ValidationError):
            self.env['product.label.wizard'].create({
                'product_ids': [(6, 0, [self.product_1.id])],
                'copies': 0,
            })
    
    def test_large_copies_value(self):
        """Test wizard with large copies value"""
        wizard_large = self.env['product.label.wizard'].create({
            'product_ids': [(6, 0, [self.product_1.id])],
            'copies': 100,
        })
        self.assertEqual(wizard_large.copies, 100, "Should handle large copies values")
