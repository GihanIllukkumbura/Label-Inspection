@echo off
echo ========================================
echo Advanced Label Inspector - Real-Time Edition
echo ========================================
echo.
echo Starting application with real-time detection...
echo.

REM Activate virtual environment
call label_inspection_env\Scripts\activate.bat

REM Run the enhanced application
python advanced_label_inspector_realtime.py

pause
