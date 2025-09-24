#!/bin/bash

echo "Starting Label Inspection System..."
echo

# Check if virtual environment exists
if [ ! -f "label_inspection_env/bin/activate" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please create the virtual environment first:"
    echo "python -m venv label_inspection_env"
    echo "source label_inspection_env/bin/activate"
    echo "pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
source label_inspection_env/bin/activate

# Check if main file exists
if [ ! -f "label_inspection_gui.py" ]; then
    echo "Error: Main application file not found!"
    echo "Please ensure label_inspection_gui.py is in the current directory."
    exit 1
fi

echo "Virtual environment activated."
echo "Starting GUI application..."
echo

# Start the application
python label_inspection_gui.py

echo
echo "Application closed."