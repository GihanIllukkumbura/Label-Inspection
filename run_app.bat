@echo off
echo Starting Label Inspection System...
echo.

REM Check if virtual environment exists
if not exist "label_inspection_env\Scripts\activate.bat" (
    echo Error: Virtual environment not found!
    echo Please run setup.bat first or follow the installation instructions.
    pause
    exit /b 1
)

REM Activate virtual environment
call label_inspection_env\Scripts\activate.bat

REM Check if main file exists
if not exist "label_inspection_gui.py" (
    echo Error: Main application file not found!
    echo Please ensure label_inspection_gui.py is in the current directory.
    pause
    exit /b 1
)

echo Virtual environment activated.
echo Starting GUI application...
echo.

REM Start the application
python label_inspection_gui.py

echo.
echo Application closed.
pause