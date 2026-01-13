#!/usr/bin/env python3
"""
Test runner script for JaysaMuebles Labels module
"""
import os
import sys
import subprocess

def run_tests():
    """Run all tests for the JaysaMuebles Labels module"""
    
    # Add current directory to Python path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_dir)
    
    # Test files to run
    test_files = [
        'tests/test_label_wizard.py',
        'tests/test_label_report.py', 
        'tests/test_label_sheet.py',
        'tests/test_label_preview_wizard.py',
        'tests/test_controllers.py'
    ]
    
    print("Running JaysaMuebles Labels Tests")
    print("=" * 50)
    
    all_passed = True
    
    for test_file in test_files:
        print(f"\nTesting {test_file}...")
        print("-" * 30)
        
        try:
            # Try to import and run basic syntax check
            with open(test_file, 'r') as f:
                code = f.read()
            
            # Compile to check syntax
            compile(code, test_file, 'exec')
            print(f"✓ {test_file} - Syntax OK")
            
        except SyntaxError as e:
            print(f"✗ {test_file} - Syntax Error: {e}")
            all_passed = False
        except FileNotFoundError:
            print(f"✗ {test_file} - File not found")
            all_passed = False
        except Exception as e:
            print(f"✗ {test_file} - Error: {e}")
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("✓ All test files have valid syntax!")
        print("Note: Full Odoo test execution requires Odoo environment.")
        print("To run full tests, use:")
        print("  ./odoo-bin -d your_database --test-enable --stop-after-init -i jaysamuebles_labels")
    else:
        print("✗ Some test files have issues!")
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(run_tests())
