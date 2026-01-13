# JaysaMuebles Labels

## Overview

JaysaMuebles Labels is an Odoo module designed to generate PDF labels from inventory products without altering stock flows. This module provides a comprehensive labeling system that allows users to create, customize, and print product labels with various templates and configurations.

## Features

- **Label Generation**: Create PDF labels for inventory products
- **Multiple Templates**: Support for different label sheet templates (Avery 5434 and custom configurations)
- **Product Categorization**: Automatic template selection based on product categories (chairs, furniture, etc.)
- **Customizable Layouts**: Configurable label dimensions, margins, fonts, and spacing
- **Preview Functionality**: Real-time preview of labels before printing
- **Batch Processing**: Generate labels for multiple products at once
- **Download Options**: Export labels as PDF or DOCX files

## Models

### ProductLabelWizard (`product.label.wizard`)
Transient model for selecting products and configuring label printing options.

**Fields:**
- `product_ids`: Many2many relation to products
- `copies`: Number of copies per product

### JaysamueblesLabelsReport (`jaysamuebles.labels.report`)
Stores generated label PDFs and their metadata.

**Fields:**
- `name`: Report name
- `product_ids`: Associated products
- `copies`: Number of copies
- `pdf_file`: Generated PDF file
- `sheet_id`: Label sheet template used

### JaysamueblesLabelSheet (`jaysamuebles.labels.sheet`)
Configuration model for label sheet templates.

**Fields:**
- Page dimensions (width, height)
- Label layout (columns, rows, dimensions)
- Margins and spacing
- Font configurations
- DOCX template support

### JaysamueblesLabelsPreviewWizard (`jaysamuebles.labels.preview.wizard`)
Wizard for previewing and finalizing label printing.

## Controllers

### LabelReportController
Handles HTTP requests for:
- Label preview generation
- DOCX file downloads
- Print preview rendering

## Dependencies

- `base`: Core Odoo framework
- `product`: Product management
- `stock`: Inventory management
- `web`: Web interface components

## Installation

1. Copy the module to your Odoo addons directory
2. Update the module list: `./odoo-bin -u base --stop-after-init`
3. Install the module from the Apps menu or via command line:
   ```bash
   ./odoo-bin -d your_database -i jaysamuebles_labels
   ```

## Usage

1. Navigate to the Labels menu in Odoo
2. Select products for which you want to generate labels
3. Configure the number of copies per product
4. Choose a label sheet template (auto-selected based on product category)
5. Preview the labels and download as PDF or DOCX

## Label Templates

The module includes predefined templates:
- **Avery 5434**: Standard label template
- **Avery 5434 Sillas**: Optimized for chairs
- **Avery 5434 Mobiliario**: Optimized for furniture

## Configuration

Label sheets can be configured with:
- Page dimensions (A4, Letter, custom)
- Label size and layout
- Font settings (Eurostile font family)
- Spacing and margins
- Custom DOCX templates

## Technical Details

### File Structure
```
jaysamuebles_labels/
├── __init__.py
├── __manifest__.py
├── controllers/
│   ├── __init__.py
│   └── label_report.py
├── models/
│   ├── __init__.py
│   ├── label_wizard.py
│   ├── label_report.py
│   ├── label_sheet.py
│   └── label_preview_wizard.py
├── views/
│   ├── label_wizard_views.xml
│   ├── labels_report_views.xml
│   ├── label_preview_wizard_views.xml
│   └── label_sheet_views.xml
├── reports/
│   ├── report_product_labels.xml
│   └── label_templates.xml
├── data/
├── security/
└── static/
    └── src/
        └── css/
            └── fonts.css
```

### Security
- Access control via `ir.model.access.csv`
- Group-based permissions for label generation and management

## Testing

The module includes comprehensive tests to ensure:
- Label generation functionality
- Template selection logic
- PDF generation accuracy
- User interface interactions

Run tests with:
```bash
./odoo-bin -d your_database --test-enable --stop-after-init -i jaysamuebles_labels
```

## Version History

- **18.0.1.1.0**: Initial release with core labeling functionality

## Support

For support and issues, please contact JaysaMuebles development team.

## License

This module is proprietary software developed by JaysaMuebles.
