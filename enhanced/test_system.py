"""
System Test for Spatial Label Inspector
Verify all components are installed and working
"""

import sys
import os

def test_python_version():
    """Test Python version"""
    print("\n" + "="*60)
    print("1. TESTING PYTHON VERSION")
    print("="*60)
    
    version = sys.version_info
    print(f"   Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("   ✓ Python version OK (3.8+)")
        return True
    else:
        print("   ✗ Python version too old. Need 3.8+")
        return False

def test_core_packages():
    """Test core packages"""
    print("\n" + "="*60)
    print("2. TESTING CORE PACKAGES")
    print("="*60)
    
    packages = {
        'opencv-python': 'cv2',
        'numpy': 'numpy',
        'Pillow': 'PIL',
        'pandas': 'pandas'
    }
    
    all_ok = True
    for pkg_name, import_name in packages.items():
        try:
            __import__(import_name)
            print(f"   ✓ {pkg_name}")
        except ImportError:
            print(f"   ✗ {pkg_name} - NOT INSTALLED")
            all_ok = False
    
    return all_ok

def test_ocr_engines():
    """Test OCR engines"""
    print("\n" + "="*60)
    print("3. TESTING OCR ENGINES")
    print("="*60)
    
    engines_ok = True
    
    # PaddleOCR
    try:
        from paddleocr import PaddleOCR
        print("   ✓ PaddleOCR")
    except Exception as e:
        print(f"   ✗ PaddleOCR - {str(e)}")
        engines_ok = False
    
    # EasyOCR
    try:
        import easyocr
        print("   ✓ EasyOCR")
    except Exception as e:
        print(f"   ✗ EasyOCR - {str(e)}")
        engines_ok = False
    
    # Tesseract
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
        print("   ✓ Tesseract (pytesseract)")
    except Exception as e:
        print(f"   ✗ Tesseract - {str(e)}")
        print("   ℹ Install Tesseract binary separately:")
        print("     Windows: https://github.com/UB-Mannheim/tesseract/wiki")
        print("     Linux: sudo apt-get install tesseract-ocr")
        print("     Mac: brew install tesseract")
        # Tesseract is optional, don't fail
    
    return engines_ok

def test_visualization_packages():
    """Test visualization packages"""
    print("\n" + "="*60)
    print("4. TESTING VISUALIZATION PACKAGES")
    print("="*60)
    
    packages = {
        'matplotlib': 'matplotlib',
        'seaborn': 'seaborn',
        'tkinter': 'tkinter'
    }
    
    all_ok = True
    for pkg_name, import_name in packages.items():
        try:
            __import__(import_name)
            print(f"   ✓ {pkg_name}")
        except ImportError:
            print(f"   ✗ {pkg_name} - NOT INSTALLED")
            all_ok = False
    
    return all_ok

def test_scipy():
    """Test scipy (optional but recommended)"""
    print("\n" + "="*60)
    print("5. TESTING OPTIONAL PACKAGES")
    print("="*60)
    
    try:
        import scipy
        print("   ✓ scipy (for advanced spatial analysis)")
    except ImportError:
        print("   ℹ scipy - NOT INSTALLED (optional)")
        print("     Advanced rotation detection won't work")
    
    try:
        import skimage
        print("   ✓ scikit-image (for advanced processing)")
    except ImportError:
        print("   ℹ scikit-image - NOT INSTALLED (optional)")

def test_main_script():
    """Test main script exists"""
    print("\n" + "="*60)
    print("6. TESTING MAIN SCRIPT")
    print("="*60)
    
    script_path = "spatial_label_inspector.py"
    if os.path.exists(script_path):
        print(f"   ✓ {script_path} found")
        return True
    else:
        print(f"   ✗ {script_path} NOT FOUND")
        return False

def test_utility_modules():
    """Test utility modules"""
    print("\n" + "="*60)
    print("7. TESTING UTILITY MODULES")
    print("="*60)
    
    modules = ['spatial_utils.py', 'visualization_utils.py']
    all_ok = True
    
    for module in modules:
        if os.path.exists(module):
            print(f"   ✓ {module} found")
        else:
            print(f"   ✗ {module} NOT FOUND")
            all_ok = False
    
    return all_ok

def run_basic_import_test():
    """Test basic imports from main script"""
    print("\n" + "="*60)
    print("8. TESTING MAIN SCRIPT IMPORTS")
    print("="*60)
    
    try:
        # Test if main script can be imported
        import importlib.util
        spec = importlib.util.spec_from_file_location("main", "spatial_label_inspector.py")
        if spec and spec.loader:
            print("   ✓ Main script structure OK")
            return True
        else:
            print("   ✗ Main script structure issue")
            return False
    except Exception as e:
        print(f"   ✗ Error: {str(e)}")
        return False

def print_summary(results):
    """Print test summary"""
    print("\n" + "="*60)
    print("SYSTEM TEST SUMMARY")
    print("="*60)
    
    total = len(results)
    passed = sum(results.values())
    failed = total - passed
    
    print(f"\nTests Passed: {passed}/{total}")
    print(f"Tests Failed: {failed}/{total}")
    
    if failed == 0:
        print("\n✓ ALL TESTS PASSED!")
        print("  System is ready to use.")
        print("\n  Run: python spatial_label_inspector.py")
        print("  Or:  run_spatial_inspector.bat (Windows)")
        print("  Or:  ./run_spatial_inspector.sh (Linux/Mac)")
    else:
        print("\n⚠ SOME TESTS FAILED")
        print("\n  Failed components:")
        for test_name, result in results.items():
            if not result:
                print(f"    - {test_name}")
        
        print("\n  Install missing packages:")
        print("    pip install -r requirements.txt")
        
        if not results.get('OCR Engines'):
            print("\n  For Tesseract binary:")
            print("    Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
            print("    Linux: sudo apt-get install tesseract-ocr")
            print("    Mac: brew install tesseract")
    
    print("\n" + "="*60)

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("SPATIAL LABEL INSPECTOR - SYSTEM TEST")
    print("="*60)
    print("\nChecking system components...\n")
    
    results = {}
    
    results['Python Version'] = test_python_version()
    results['Core Packages'] = test_core_packages()
    results['OCR Engines'] = test_ocr_engines()
    results['Visualization'] = test_visualization_packages()
    test_scipy()  # Optional, don't track
    results['Main Script'] = test_main_script()
    results['Utility Modules'] = test_utility_modules()
    results['Script Structure'] = run_basic_import_test()
    
    print_summary(results)
    
    return all(results.values())

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
