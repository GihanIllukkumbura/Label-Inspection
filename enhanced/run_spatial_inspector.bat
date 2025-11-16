@echo off
echo ========================================
echo   Spatial Label Inspector Launcher
echo   Advanced OCR with Location Tracking
echo ========================================
echo.

REM Check if virtual environment exists
if exist "..\label_inspection_env\Scripts\activate.bat" (
    echo [+] Activating virtual environment...
    call ..\label_inspection_env\Scripts\activate.bat
) else (
    echo [!] Virtual environment not found. Using system Python...
)

REM Install dependencies if needed
echo [+] Checking dependencies...
python -c "import paddleocr, easyocr, pytesseract, cv2, pandas" 2>nul
if errorlevel 1 (
    echo [!] Installing missing dependencies...
    pip install -r requirements.txt
)

echo.
echo [+] Starting Spatial Label Inspector...
echo.

python spatial_label_inspector.py

if errorlevel 1 (
    echo.
    echo [!] Error occurred. Press any key to exit...
    pause >nul
)
