from odoo.tests import TransactionCase, tagged, HttpCase
from odoo.exceptions import AccessError
import base64


@tagged('-standard', 'jaysamuebles_labels', 'http')
class TestLabelControllers(HttpCase):
    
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
    
    def test_print_preview_endpoint(self):
        """Test print preview endpoint"""
        # Test URL generation
        product_ids_str = f'{self.product_1.id},{self.product_2.id}'
        url = f'/labels/print-preview?product_ids={product_ids_str}&sheet_id={self.label_sheet.id}'
        
        # Make request (this will test that the endpoint exists and doesn't error)
        response = self.url_open(url)
        self.assertEqual(response.status_code, 200, "Print preview endpoint should return 200")
    
    def test_print_preview_single_product(self):
        """Test print preview with single product"""
        product_ids_str = str(self.product_1.id)
        url = f'/labels/print-preview?product_ids={product_ids_str}&sheet_id={self.label_sheet.id}'
        
        response = self.url_open(url)
        self.assertEqual(response.status_code, 200, "Single product preview should work")
    
    def test_print_preview_invalid_products(self):
        """Test print preview with invalid product IDs"""
        url = '/labels/print-preview?product_ids=99999&sheet_id=1'
        
        response = self.url_open(url)
        # Should handle gracefully (either 200 with error message or 404)
        self.assertIn(response.status_code, [200, 404], "Should handle invalid products gracefully")
    
    def test_print_preview_invalid_sheet(self):
        """Test print preview with invalid sheet ID"""
        product_ids_str = f'{self.product_1.id}'
        url = f'/labels/print-preview?product_ids={product_ids_str}&sheet_id=99999'
        
        response = self.url_open(url)
        # Should handle gracefully
        self.assertIn(response.status_code, [200, 404], "Should handle invalid sheet gracefully")
    
    def test_print_preview_missing_parameters(self):
        """Test print preview with missing parameters"""
        # Missing product_ids
        url = f'/labels/print-preview?sheet_id={self.label_sheet.id}'
        response = self.url_open(url)
        self.assertIn(response.status_code, [200, 400], "Should handle missing product_ids")
        
        # Missing sheet_id
        url = f'/labels/print-preview?product_ids={self.product_1.id}'
        response = self.url_open(url)
        self.assertIn(response.status_code, [200, 400], "Should handle missing sheet_id")
    
    def test_print_preview_empty_products(self):
        """Test print preview with empty product list"""
        url = f'/labels/print-preview?product_ids=&sheet_id={self.label_sheet.id}'
        
        response = self.url_open(url)
        self.assertIn(response.status_code, [200, 400], "Should handle empty product list")


@tagged('-standard', 'jaysamuebles_labels')
class TestLabelControllerLogic(TransactionCase):
    
    def setUp(self):
        super().setUp()
        # Create test data
        self.product = self.env['product.product'].create({
            'name': 'Controller Test Product',
            'default_code': 'CTP001',
        })
        
        self.label_sheet = self.env['jaysamuebles.labels.sheet'].create({
            'name': 'Controller Test Sheet',
            'page_width': 210.0,
            'page_height': 297.0,
            'columns': 2,
            'rows': 4,
            'label_width': 70.0,
            'label_height': 35.0,
        })
        
        self.report = self.env['jaysamuebles.labels.report'].create({
            'name': 'Controller Test Report',
            'product_ids': [(6, 0, [self.product.id])],
            'copies': 1,
            'sheet_id': self.label_sheet.id,
        })
    
    def test_controller_access_rights(self):
        """Test that controllers respect access rights"""
        # Test with regular user (should have access)
        user = self.env['res.users'].create({
            'name': 'Test User',
            'login': 'test_user',
            'password': 'test_password',
            'groups_id': [(4, self.env.ref('base.group_user').id)],
        })
        
        # Switch to test user context
        self.env = self.env(user=user)
        
        # Should be able to read products (basic access)
        products = self.env['product.product'].search([])
        self.assertTrue(len(products) >= 1, "User should be able to read products")
        
        # Should be able to read label sheets
        sheets = self.env['jaysamuebles.labels.sheet'].search([])
        self.assertTrue(len(sheets) >= 1, "User should be able to read label sheets")
    
    def test_controller_data_validation(self):
        """Test controller data validation"""
        # Test that product IDs are properly validated
        with self.assertRaises(AccessError):
            # Try to access non-existent product
            self.env['product.product'].browse(99999).ensure_one()
        
        # Test that sheet IDs are properly validated
        with self.assertRaises(AccessError):
            # Try to access non-existent sheet
            self.env['jaysamuebles.labels.sheet'].browse(99999).ensure_one()
    
    def test_controller_url_generation(self):
        """Test URL generation for controller endpoints"""
        # Test preview wizard URL generation
        wizard = self.env['jaysamuebles.labels.preview.wizard'].create({
            'report_id': self.report.id,
            'sheet_id': self.label_sheet.id,
        })
        
        result = wizard.action_print_labels()
        url = result['url']
        
        # Validate URL structure
        self.assertTrue(url.startswith('/labels/print-preview?'))
        self.assertIn('product_ids=', url)
        self.assertIn('sheet_id=', url)
        
        # Validate that product IDs are in URL
        self.assertIn(str(self.product.id), url)
        
        # Validate that sheet ID is in URL
        self.assertIn(str(self.label_sheet.id), url)
