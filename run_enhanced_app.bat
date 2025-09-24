@echo off
echo.
echo ╔═══════════════════════════════════════════════════════════════════════════════╗
echo ║                    Enhanced Label Inspection System                           ║
echo ║                   with Advanced OCR Technology                                ║
echo ╚═══════════════════════════════════════════════════════════════════════════════╝
echo.

REM Check if virtual environment exists
if not exist "label_inspection_env\Scripts\activate.bat" (
    echo ❌ Error: Virtual environment not found!
    echo.
    echo Please run the following commands first:
    echo   python -m venv label_inspection_env
    echo   label_inspection_env\Scripts\activate.bat
    echo   pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)

REM Check if main files exist
if not exist "enhanced_label_inspection_gui.py" (
    echo ❌ Error: Enhanced application file not found!
    echo Please ensure enhanced_label_inspection_gui.py is in the current directory.
    pause
    exit /b 1
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call label_inspection_env\Scripts\activate.bat

REM Check OCR dependencies
echo 🔍 Checking OCR dependencies...
python -c "import paddleocr; print('✅ PaddleOCR: Ready')" 2>nul || echo "⚠️  PaddleOCR: Not available"
python -c "import easyocr; print('✅ EasyOCR: Ready')" 2>nul || echo "⚠️  EasyOCR: Not available"
python -c "import pytesseract; print('✅ Tesseract: Ready')" 2>nul || echo "⚠️  Tesseract: Not available"
echo.

echo 🚀 Starting Enhanced Label Inspection System...
echo.
echo Features available:
echo   📝 Manual and file-based label input
echo   🖼️  OCR extraction from images
echo   📹 Real-time camera detection  
echo   🔍 Advanced multi-engine OCR
echo   🎨 Enhanced color highlighting for mismatches
echo   📊 Character-level comparison analysis
echo   📋 Detailed reporting and export
echo   🎯 Performance quality indicators
echo.

REM Start the enhanced application
python enhanced_label_inspection_gui.py

echo.
echo 👋 Application closed.
echo Thank you for using the Label Inspection System!
pause