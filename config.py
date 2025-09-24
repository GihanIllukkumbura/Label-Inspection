"""
Configuration settings for the Label Inspection System
"""

# OCR Settings
OCR_CONFIDENCE_THRESHOLD = 0.5
OCR_MAX_RESULTS = 20
USE_MULTIPLE_OCR_ENGINES = True
SIMILARITY_THRESHOLD = 0.8

# Camera Settings
CAMERA_INDEX = 0
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
FRAME_PROCESSING_INTERVAL = 30  # Process every N frames

# GUI Settings
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
CAMERA_DISPLAY_WIDTH = 400
CAMERA_DISPLAY_HEIGHT = 300

# Comparison Settings
EXCELLENT_THRESHOLD = 0.8
GOOD_THRESHOLD = 0.6
FAIR_THRESHOLD = 0.4

# File Paths
DEFAULT_EXPORT_PATH = "label_inspection_results.csv"
DEFAULT_REPORT_PATH = "label_inspection_report.txt"

# Image Processing Settings
IMAGE_ENHANCEMENT = True
TEXT_REGION_DETECTION = True
PREPROCESSING_METHODS = [
    'original',
    'blurred', 
    'threshold',
    'adaptive',
    'morphological'
]

# Supported file formats
SUPPORTED_IMAGE_FORMATS = [
    ("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.gif"),
    ("PNG files", "*.png"),
    ("JPEG files", "*.jpg *.jpeg"),
    ("All files", "*.*")
]

SUPPORTED_TEXT_FORMATS = [
    ("Text files", "*.txt"),
    ("CSV files", "*.csv"),
    ("All files", "*.*")
]