# Testing Guide for JaysaMuebles Labels

## Overview

This document explains how to run and maintain tests for the JaysaMuebles Labels module. All tests are designed to work with the existing code without requiring any modifications to the core functionality.

## Test Structure

The module includes comprehensive tests covering all major components:

### Test Files

- **`tests/test_label_wizard.py`** - Tests for the ProductLabelWizard model
- **`tests/test_label_report.py`** - Tests for the JaysamueblesLabelsReport model  
- **`tests/test_label_sheet.py`** - Tests for the JaysamueblesLabelSheet model
- **`tests/test_label_preview_wizard.py`** - Tests for the preview wizard
- **`tests/test_controllers.py`** - Tests for HTTP controllers and endpoints

### Test Categories

- **Unit Tests**: Test individual model methods and business logic
- **Integration Tests**: Test interaction between models
- **HTTP Tests**: Test web endpoints and URL routing
- **Validation Tests**: Test data validation and constraints

## Running Tests

### Quick Syntax Check

To quickly verify all test files have valid syntax:

```bash
cd /path/to/jaysamuebles_labels
python3 run_tests.py
```

### Full Odoo Test Suite

To run the complete test suite within Odoo:

```bash
./odoo-bin -d your_database --test-enable --stop-after-init -i jaysamuebles_labels
```

### Running Specific Tests

To run specific test classes:

```bash
./odoo-bin -d your_database --test-enable --test-tags test_label_wizard -i jaysamuebles_labels
```

### Running Tests with Coverage

```bash
./odoo-bin -d your_database --test-enable --test-tags jaysamuebles_labels --stop-after-init -i jaysamuebles_labels
```

## Test Coverage

### Models Tested

#### ProductLabelWizard (`product.label.wizard`)
- ✅ Wizard creation with default values
- ✅ Wizard creation with products
- ✅ Print labels action (with and without products)
- ✅ Copies validation (negative, zero, large values)

#### JaysamueblesLabelsReport (`jaysamuebles.labels.report`)
- ✅ Report creation with defaults
- ✅ Report with products and sheet
- ✅ Name generation with timestamps
- ✅ PDF generation action
- ✅ Download action
- ✅ Automatic sheet selection by category (chairs, furniture, default)
- ✅ Empty report handling

#### JaysamueblesLabelSheet (`jaysamuebles.labels.sheet`)
- ✅ Default value configuration
- ✅ Custom value configuration
- ✅ Font sizes configuration
- ✅ Spacing configuration
- ✅ Margins configuration
- ✅ Gap configuration
- ✅ Dimension validation (negative, zero values)
- ✅ DOCX template upload
- ✅ Padding configuration

#### JaysamueblesLabelsPreviewWizard (`jaysamuebles.labels.preview.wizard`)
- ✅ Wizard creation with required fields
- ✅ Default sheet selection
- ✅ Print labels action (with and without products)
- ✅ URL format validation
- ✅ Single product handling
- ✅ Sheet assignment to report
- ✅ Field validation (report and sheet required)
- ✅ Multiple wizards for same report
- ✅ Different sheet selection

#### Controllers
- ✅ Print preview endpoint accessibility
- ✅ Single product preview
- ✅ Invalid product handling
- ✅ Invalid sheet handling
- ✅ Missing parameter handling
- ✅ Empty product list handling
- ✅ Access rights validation
- ✅ Data validation
- ✅ URL generation

## Test Data

All tests use dynamically created test data:

- **Test Products**: Created with unique names and codes
- **Test Categories**: Created for sheet selection testing
- **Test Sheets**: Created with various configurations
- **Test Reports**: Created with different product combinations

## Test Tags

Tests are tagged for selective execution:

- `jaysamuebles_labels` - All module tests
- `-standard` - Excludes from standard test runs
- `http` - HTTP-specific tests

## Continuous Integration

### Pre-commit Checks

Before committing changes, ensure:

1. All test files have valid syntax
2. No import errors
3. Test data is properly created and cleaned up

### Test Requirements

- All tests must pass without modifying existing code
- Tests should be independent and not rely on external data
- Tests should clean up after themselves
- Tests should cover both positive and negative scenarios

## Debugging Tests

### Common Issues

1. **Import Errors**: Ensure all required modules are installed
2. **Data Validation**: Check that test data meets model constraints
3. **Access Rights**: Verify user permissions for access tests
4. **HTTP Tests**: Ensure Odoo server is running for endpoint tests

### Debug Commands

```bash
# Run with verbose output
./odoo-bin -d your_database --test-enable --log-level debug --test-tags test_label_wizard -i jaysamuebles_labels

# Run single test method
./odoo-bin -d your_database --test-enable --test-tags TestLabelWizard.test_wizard_creation -i jaysamuebles_labels
```

## Adding New Tests

When adding new functionality:

1. Create corresponding test methods
2. Follow existing naming conventions
3. Use appropriate test tags
4. Test both success and failure scenarios
5. Update this documentation

### Test Method Naming

- Use descriptive names: `test_[feature]_[scenario]`
- Example: `test_wizard_creation_with_products`
- Example: `test_sheet_validation_negative_dimensions`

## Maintenance

### Regular Tasks

- [ ] Run syntax checks after any code changes
- [ ] Run full test suite before releases
- [ ] Update tests when adding new features
- [ ] Review test coverage periodically

### Test Updates

When updating the module:

1. Ensure existing tests still pass
2. Add tests for new functionality
3. Update test data if needed
4. Verify test documentation

## Troubleshooting

### Tests Fail After Code Changes

1. Check if the change affects test expectations
2. Update test data if model constraints changed
3. Verify new features have corresponding tests

### HTTP Tests Fail

1. Ensure Odoo server is accessible
2. Check URL routing configuration
3. Verify controller permissions

### Performance Issues

1. Use `@tagged('-standard')` to exclude from standard runs
2. Optimize test data creation
3. Use appropriate test cleanup

## Best Practices

1. **Isolation**: Each test should be independent
2. **Cleanup**: Always clean up created data
3. **Assertions**: Use specific assertion messages
4. **Coverage**: Test both happy path and edge cases
5. **Documentation**: Document complex test scenarios
6. **Maintenance**: Keep tests updated with code changes
