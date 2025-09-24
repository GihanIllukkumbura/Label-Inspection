# Label Inspection System with Real-time Detection

A comprehensive Python GUI application for label inspection using multiple OCR techniques including PaddleOCR, with real-time camera detection and accuracy analysis.

## Features

### 🏷️ Correct Label Management

- **Manual Input**: Type labels directly into the interface
- **File Import**: Load labels from text files
- **Image OCR**: Extract labels from reference images using advanced OCR
- **Label Management**: Add, remove, and clear labels with an intuitive interface

### 📹 Real-time Detection

- **Live Camera Feed**: Real-time video capture and processing
- **Frame Capture**: Capture specific frames for detailed analysis
- **Image Upload**: Process static images for label detection
- **Multiple OCR Engines**: Combines PaddleOCR, EasyOCR, and Tesseract for maximum accuracy
- **Confidence Adjustment**: Adjustable confidence thresholds for detection sensitivity

### 🔍 Advanced OCR Technology

- **PaddleOCR Integration**: Primary OCR engine with high accuracy
- **Multiple Preprocessing**: Various image enhancement techniques
- **Text Region Detection**: Intelligent text area identification
- **Consensus Scoring**: Combines results from multiple engines for better accuracy

### 📊 Analysis & Visualization

- **Real-time Comparison**: Automatic comparison between correct and detected labels
- **Enhanced Color Highlighting**: Character-level mismatch visualization with color coding
- **Accuracy Metrics**: Detailed similarity scores and performance statistics
- **Visual Charts**: Real-time accuracy tracking with matplotlib integration
- **Detailed Reports**: Comprehensive inspection reports with statistics
- **Mismatch Analysis**: Advanced detection of common OCR error patterns

#### 🎨 **NEW: Enhanced Color Highlighting Features**

- **Character-level Comparison**:
  - 🟢 **Green background** = Matching characters
  - 🔴 **Red background** = Mismatched/incorrect characters
- **Confidence Color Coding**:
  - 🟢 **Green text** = High confidence (≥80%)
  - 🟡 **Orange text** = Medium confidence (60-80%)
  - 🔴 **Red text** = Low confidence (<60%)
- **Label Type Identification**:
  - 🔵 **Blue text** = Correct reference labels
  - 🟣 **Purple text** = OCR detected labels
- **Quality Indicators**:
  - 🟢 **EXCELLENT** (≥80% similarity)
  - 🟡 **GOOD** (60-80% similarity)
  - 🟠 **FAIR** (40-60% similarity)
  - 🔴 **POOR** (<40% similarity)
- **Detailed Issue Analysis**:
  - Missing characters highlighted in red
  - Extra characters shown with red background
  - Character substitutions clearly marked
  - Common OCR error pattern detection

### 💾 Data Management

- **Export Results**: Save accuracy data to CSV files
- **Report Generation**: Create detailed inspection reports
- **Session Tracking**: Monitor performance over multiple detection sessions

## Installation

### 1. Clone or Download

```bash
cd "path/to/your/projects"
mkdir label_classification
cd label_classification
```

### 2. Set Up Virtual Environment

```bash
python -m venv label_inspection_env
```

#### Activate the environment:

**Windows:**

```bash
label_inspection_env\Scripts\activate
```

**macOS/Linux:**

```bash
source label_inspection_env/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Additional OCR Engines (Optional)

For enhanced accuracy, install additional OCR engines:

```bash
# EasyOCR (optional but recommended)
pip install easyocr

# Tesseract OCR (optional)
# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
# macOS: brew install tesseract
# Linux: sudo apt-get install tesseract-ocr
pip install pytesseract
```

## Usage

### 1. Start the Application

```bash
python label_inspection_gui.py
```

### 2. Set Up Correct Labels

#### Tab 1: "Correct Labels"

- **Manual Input**: Type labels and click "Add Label"
- **Load from File**: Import labels from a text file (one label per line)
- **Load from Image**: Extract labels from a reference image using OCR
- **Manage Labels**: Remove selected labels or clear all

### 3. Real-time Detection

#### Tab 2: "Real-time Detection"

- **Start Camera**: Begin live video feed from your default camera
- **Adjust Confidence**: Use the slider to set OCR confidence threshold (0.1-1.0)
- **Capture Frame**: Take a snapshot of the current frame for analysis
- **Load Image**: Process a static image file
- **View Results**: Detected labels appear in the right panel with confidence scores

### 4. Analysis

#### Tab 3: "Analysis & Results"

- **Compare Labels**: Automatic comparison when both correct and detected labels exist
- **Enhanced Visual Comparison**: Character-by-character highlighting shows exactly where mismatches occur
- **View Accuracy**: Real-time accuracy percentage and detailed comparison results
- **Mismatch Analysis**: Detailed breakdown of common OCR issues and error patterns
- **Performance Trends**: Visual charts showing accuracy improvements over time
- **Generate Report**: Create a comprehensive inspection report
- **Export Results**: Save accuracy data to CSV for further analysis
- **Accuracy Chart**: Visual representation of performance over time

## Configuration

### Adjustable Settings

- **OCR Confidence Threshold**: Minimum confidence for text detection (default: 0.5)
- **Camera Resolution**: Adjustable in config.py
- **Processing Interval**: Frame processing frequency for real-time detection
- **Similarity Thresholds**: Customize accuracy rating levels

### File Structure

```
label_classification/
│
├── label_inspection_gui.py      # Main GUI application
├── advanced_ocr.py              # Advanced OCR processing
├── config.py                    # Configuration settings
├── requirements.txt             # Python dependencies
├── label_inspection_env/        # Virtual environment
│
├── sample_data/                 # Sample files (create as needed)
│   ├── correct_labels.txt
│   └── test_images/
│
└── exports/                     # Generated reports and exports
    ├── results.csv
    └── reports/
```

## OCR Engines & Accuracy

### Primary Engine: PaddleOCR

- **High Accuracy**: Excellent performance on various text types
- **Multiple Languages**: Supports many languages (configured for English)
- **Angle Detection**: Automatically handles rotated text
- **No External Dependencies**: Works out of the box

### Secondary Engines (Optional)

- **EasyOCR**: Good for handwritten text and complex backgrounds
- **Tesseract**: Traditional OCR with good performance on clean text

### Accuracy Enhancement Features

- **Multiple Preprocessing**: Applies various image enhancement techniques
- **Consensus Scoring**: Combines results from multiple engines
- **Text Region Detection**: Focuses on areas likely to contain text
- **Confidence Weighting**: Prioritizes high-confidence detections

## Tips for Best Results

### 1. Image Quality

- **Good Lighting**: Ensure adequate lighting on labels
- **Stable Camera**: Minimize camera shake for better detection
- **Clear Focus**: Make sure text is in focus
- **Sufficient Resolution**: Higher resolution images work better

### 2. Label Preparation

- **Consistent Format**: Use consistent label formatting
- **Clean Reference**: Provide clean, high-quality reference labels
- **Complete Labels**: Include all expected text variations

### 3. Detection Settings

- **Adjust Confidence**: Lower for difficult-to-read text, higher for clean text
- **Multiple Attempts**: Try different preprocessing methods for challenging images
- **Region Focus**: Crop images to focus on label areas when possible

## Troubleshooting

### Common Issues

#### 1. Camera Not Working

- Check camera permissions
- Try different camera index (0, 1, 2, etc.)
- Ensure no other application is using the camera

#### 2. OCR Not Detecting Text

- Adjust confidence threshold (try lower values)
- Improve lighting conditions
- Ensure text is clearly visible and in focus
- Try different preprocessing options

#### 3. Low Accuracy

- Verify correct labels are properly formatted
- Ensure detected text matches expected format
- Consider text preprocessing and cleaning
- Check for consistent text orientation

#### 4. Installation Issues

- Ensure Python 3.7+ is installed
- Activate virtual environment before installing packages
- Check for conflicting package versions

### Performance Optimization

#### 1. Real-time Processing

- Increase frame processing interval for better performance
- Reduce camera resolution if experiencing lag
- Close other applications to free up system resources

#### 2. OCR Speed

- Use only PaddleOCR for faster processing (disable other engines)
- Reduce image preprocessing steps
- Process smaller regions of interest

## Advanced Features

### 1. Batch Processing

Modify the code to process multiple images:

```python
# Example: Process multiple images in a folder
import os
image_folder = "path/to/images"
for filename in os.listdir(image_folder):
    if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        image_path = os.path.join(image_folder, filename)
        # Process image...
```

### 2. Custom OCR Models

- Train custom PaddleOCR models for specific label types
- Implement domain-specific text processing
- Add custom preprocessing for specific label formats

### 3. Integration Options

- REST API wrapper for remote processing
- Database integration for label storage
- Integration with manufacturing systems

## Contributing

Feel free to enhance the application by:

- Adding new OCR engines
- Implementing additional preprocessing techniques
- Creating custom analysis algorithms
- Improving the user interface
- Adding new export formats

## Requirements

### System Requirements

- **Operating System**: Windows 10+, macOS 10.14+, or Linux
- **Python**: 3.7 or higher
- **RAM**: 4GB+ recommended
- **Camera**: USB camera or built-in webcam (optional)

### Python Packages

See `requirements.txt` for complete list of dependencies.

## License

This project is open source and available under the MIT License.

## Support

For questions, issues, or suggestions:

1. Check the troubleshooting section
2. Review configuration options
3. Test with sample data
4. Consider hardware/environment factors

---

**Happy Label Inspecting! 🏷️📊**
