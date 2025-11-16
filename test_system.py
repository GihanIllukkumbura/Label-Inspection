"""
Test script to verify Advanced Label Inspector installation and OCR engines
Run this before using the main application to ensure everything is set up correctly
"""

import sys
import os

print("=" * 70)
print("ADVANCED LABEL INSPECTOR - SYSTEM CHECK")
print("=" * 70)
print()

# Test 1: Python version
print("1. Checking Python version...")
if sys.version_info >= (3, 8):
    print(f"   ✓ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} - OK")
else:
    print(f"   ✗ Python {sys.version_info.major}.{sys.version_info.minor} - UPGRADE NEEDED")
    print("   Please upgrade to Python 3.8 or higher")
print()

# Test 2: Required packages
print("2. Checking required packages...")
required_packages = {
    'cv2': 'opencv-python',
    'numpy': 'numpy',
    'PIL': 'Pillow',
    'paddleocr': 'paddleocr',
    'easyocr': 'easyocr',
    'pytesseract': 'pytesseract',
    'matplotlib': 'matplotlib',
    'pandas': 'pandas',
    'tkinter': 'tkinter (built-in)'
}

missing_packages = []
for module, package_name in required_packages.items():
    try:
        if module == 'cv2':
            import cv2
        elif module == 'PIL':
            from PIL import Image
        elif module == 'paddleocr':
            from paddleocr import PaddleOCR
        elif module == 'easyocr':
            import easyocr
        elif module == 'pytesseract':
            import pytesseract
        elif module == 'matplotlib':
            import matplotlib
        elif module == 'pandas':
            import pandas
        elif module == 'numpy':
            import numpy
        elif module == 'tkinter':
            import tkinter
        
        print(f"   ✓ {package_name} - Installed")
    except ImportError:
        print(f"   ✗ {package_name} - NOT INSTALLED")
        missing_packages.append(package_name)

if missing_packages:
    print()
    print("   To install missing packages, run:")
    print(f"   pip install {' '.join([p for p in missing_packages if 'built-in' not in p])}")
print()

# Test 3: OCR Engines
print("3. Initializing OCR engines (this may take a minute)...")
ocr_status = {}

# PaddleOCR
try:
    from paddleocr import PaddleOCR
    paddle_ocr = PaddleOCR(use_angle_cls=True, lang='en', use_gpu=False, show_log=False)
    ocr_status['PaddleOCR'] = True
    print("   ✓ PaddleOCR - Initialized successfully")
except Exception as e:
    ocr_status['PaddleOCR'] = False
    print(f"   ✗ PaddleOCR - Failed: {str(e)[:50]}")

# EasyOCR
try:
    import easyocr
    easy_reader = easyocr.Reader(['en'], gpu=False)
    ocr_status['EasyOCR'] = True
    print("   ✓ EasyOCR - Initialized successfully")
except Exception as e:
    ocr_status['EasyOCR'] = False
    print(f"   ✗ EasyOCR - Failed: {str(e)[:50]}")

# Tesseract
try:
    import pytesseract
    version = pytesseract.get_tesseract_version()
    ocr_status['Tesseract'] = True
    print(f"   ✓ Tesseract {version} - Available")
except Exception as e:
    ocr_status['Tesseract'] = False
    print(f"   ⚠ Tesseract - Not available (optional)")
    print("     Install from: https://github.com/tesseract-ocr/tesseract")

print()

# Test 4: GUI
print("4. Checking GUI support...")
try:
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()  # Hide window
    root.destroy()
    print("   ✓ Tkinter GUI - Available")
    gui_available = True
except Exception as e:
    print(f"   ✗ Tkinter GUI - Not available: {str(e)[:50]}")
    gui_available = False
print()

# Test 5: File system
print("5. Checking file system...")
main_file = "advanced_label_inspector.py"
if os.path.exists(main_file):
    print(f"   ✓ {main_file} - Found")
    file_exists = True
else:
    print(f"   ✗ {main_file} - Not found in current directory")
    print(f"   Current directory: {os.getcwd()}")
    file_exists = False
print()

# Summary
print("=" * 70)
print("SUMMARY")
print("=" * 70)

working_engines = sum(ocr_status.values())
total_engines = len(ocr_status)

print(f"OCR Engines: {working_engines}/{total_engines} working")
for engine, status in ocr_status.items():
    symbol = "✓" if status else "✗"
    print(f"  {symbol} {engine}")

print()

if not missing_packages and working_engines >= 2 and gui_available and file_exists:
    print("🎉 SYSTEM CHECK PASSED!")
    print()
    print("Your system is ready to run the Advanced Label Inspector.")
    print()
    print("To start the application:")
    print("  python advanced_label_inspector.py")
    print()
    print("Or on Windows, double-click:")
    print("  run_advanced_inspector.bat")
    print()
    print("📖 For usage instructions, see:")
    print("  - QUICK_START.md (5-minute guide)")
    print("  - ADVANCED_INSPECTOR_GUIDE.md (complete manual)")
    
elif working_engines >= 1:
    print("⚠️ PARTIAL SETUP")
    print()
    print("The system will work, but with reduced capability.")
    print(f"Working OCR engines: {working_engines}/{total_engines}")
    print()
    print("For best results, install all OCR engines:")
    print("  pip install paddleocr easyocr pytesseract")
    
else:
    print("❌ SETUP INCOMPLETE")
    print()
    print("Please fix the issues above before running the application.")
    print()
    if missing_packages:
        print("Install missing packages:")
        print(f"  pip install {' '.join([p for p in missing_packages if 'built-in' not in p])}")
    print()
    print("If you need help, see:")
    print("  - README.md for installation instructions")
    print("  - QUICK_START.md for setup guide")

print("=" * 70)
print()

# Offer to run test
if working_engines >= 2 and gui_available and file_exists:
    try:
        response = input("Would you like to run the application now? (y/n): ")
        if response.lower() in ['y', 'yes']:
            print()
            print("Starting Advanced Label Inspector...")
            print()
            os.system("python advanced_label_inspector.py")
    except:
        pass
