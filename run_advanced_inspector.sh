#!/bin/bash

echo "==============================================="
echo "Advanced Label Inspection System"
echo "==============================================="
echo ""

# Activate virtual environment
if [ -d "label_inspection_env" ]; then
    echo "Activating virtual environment..."
    source label_inspection_env/bin/activate
else
    echo "Virtual environment not found!"
    echo "Please run: python -m venv label_inspection_env"
    exit 1
fi

# Check if required packages are installed
python -c "import paddleocr, easyocr, pytesseract, cv2, matplotlib" 2>/dev/null
if [ $? -ne 0 ]; then
    echo ""
    echo "Installing required packages..."
    pip install -r requirements.txt
fi

echo ""
echo "Starting Advanced Label Inspector..."
echo ""
python advanced_label_inspector.py

if [ $? -ne 0 ]; then
    echo ""
    echo "An error occurred!"
    read -p "Press Enter to continue..."
fi
