@echo off
echo ===============================================
echo Advanced Label Inspection System
echo ===============================================
echo.

REM Activate virtual environment
if exist "label_inspection_env\Scripts\activate.bat" (
    echo Activating virtual environment...
    call label_inspection_env\Scripts\activate.bat
) else (
    echo Virtual environment not found!
    echo Please run: python -m venv label_inspection_env
    pause
    exit /b
)

REM Check if required packages are installed
python -c "import paddleocr, easyocr, pytesseract, cv2, matplotlib" 2>nul
if errorlevel 1 (
    echo.
    echo Installing required packages...
    pip install -r requirements.txt
)

echo.
echo Starting Advanced Label Inspector...
echo.
python advanced_label_inspector.py

if errorlevel 1 (
    echo.
    echo An error occurred!
    pause
)
