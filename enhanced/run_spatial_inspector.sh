#!/bin/bash

echo "========================================"
echo "  Spatial Label Inspector Launcher"
echo "  Advanced OCR with Location Tracking"
echo "========================================"
echo ""

# Check if virtual environment exists
if [ -d "../label_inspection_env" ]; then
    echo "[+] Activating virtual environment..."
    source ../label_inspection_env/bin/activate
else
    echo "[!] Virtual environment not found. Using system Python..."
fi

# Install dependencies if needed
echo "[+] Checking dependencies..."
python3 -c "import paddleocr, easyocr, pytesseract, cv2, pandas" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "[!] Installing missing dependencies..."
    pip install -r requirements.txt
fi

echo ""
echo "[+] Starting Spatial Label Inspector..."
echo ""

python3 spatial_label_inspector.py

if [ $? -ne 0 ]; then
    echo ""
    echo "[!] Error occurred."
    read -p "Press Enter to exit..."
fi
