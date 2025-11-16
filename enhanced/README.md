# 🎯 Spatial Label Inspector

**Advanced Label Inspection System with Precise Location Tracking**

A state-of-the-art label inspection tool that not only detects text but tracks exact locations, enabling spatial analysis, zone-based comparison, and location shift detection.

---

## 🌟 Key Features

### 🎯 **Spatial Tracking**
- **Bounding Box Detection**: Precise rectangular boundaries for every text element
- **Center Point Calculation**: Exact (x, y) coordinates for text positioning
- **Area Measurement**: Size calculation for each text element
- **Zone Classification**: Automatic 9-zone grid system (3×3)

### 📊 **Location-Based Analysis**
- **Position Comparison**: Track if text moved between reference and test labels
- **Location Shift Detection**: Calculate distance and direction of text movement (in pixels)
- **Zone Mismatch Detection**: Identify texts that changed zones
- **Spatial Heatmap**: Visual representation of text distribution across zones

### 🔍 **Triple OCR Engine Integration**
- **PaddleOCR**: High accuracy, excellent for structured text
- **EasyOCR**: Great for complex backgrounds and fonts
- **Tesseract**: Traditional OCR for consistency checking

### 📈 **Advanced Visualizations**
- **Annotated Images**: Color-coded bounding boxes by engine
- **Interactive Location Map**: Side-by-side position comparison
- **Zone Distribution Heatmap**: Text density visualization
- **Center Point Markers**: Precise location indicators

### 💾 **Comprehensive Export**
- **JSON Export**: Complete spatial data with all coordinates
- **CSV Export**: Zone statistics and comparison metrics
- **Annotated Images**: Visual exports with bounding boxes and labels
- **Text Reports**: Human-readable comparison summaries

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Windows / Linux / macOS

### Installation

1. **Clone or navigate to the enhanced folder**
```bash
cd enhanced
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**

**Windows:**
```bash
run_spatial_inspector.bat
```

**Linux/Mac:**
```bash
chmod +x run_spatial_inspector.sh
./run_spatial_inspector.sh
```

Or directly:
```bash
python spatial_label_inspector.py
```

---

## 📖 Usage Guide

### Basic Workflow

#### 1️⃣ **Load Reference Label**
- Click "📁 Load Reference"
- Select your correct/golden label image
- System automatically extracts all text with locations
- View bounding boxes and spatial distribution

#### 2️⃣ **Load Test Label(s)**
- Click "📁 Load Test Image(s)"
- Select one or multiple test labels
- Can batch process multiple labels

#### 3️⃣ **Extract & Compare**
- Click "🔍 Extract & Compare"
- System performs spatial analysis
- View results in multiple tabs

#### 4️⃣ **Review Results**
- **Spatial Comparison Tab**: Overall accuracy and location shifts
- **Zone Analysis Tab**: Text distribution by zone
- **Location Map Tab**: Interactive position visualization

#### 5️⃣ **Export Data**
- Export comprehensive reports (TXT)
- Export spatial data (JSON with coordinates)
- Export zone statistics (CSV)
- Export annotated images (PNG)

---

## 🎨 User Interface

### Tab 1: 📍 Spatial Comparison
```
┌─────────────────────────────────────────────────────────────┐
│ [Load Reference] [Load Test] [Extract] [◄ Previous] [Next ►]│
├──────────────┬──────────────┬───────────────────────────────┤
│   Reference  │     Test     │   Spatial Analysis Results    │
│   (with      │   (with      │                               │
│   bboxes)    │   bboxes)    │   • Accuracy: 95.2%           │
│              │              │   • Matches: 42/44            │
│              │              │   • Location shifts: 3        │
│              │              │   • Zone mismatches: 1        │
│              │              │                               │
│              │              │   LOCATION SHIFTS:            │
│              │              │   • "100mg" moved 45px        │
│              │              │   • Zone: top-left → center   │
└──────────────┴──────────────┴───────────────────────────────┘
```

### Tab 2: 🗺️ Zone Analysis
- 3×3 grid heatmap showing text density per zone
- Zone-by-zone comparison (Reference vs Test)
- Color-coded intensity (more text = darker blue)

### Tab 3: 🎯 Location Map
- Interactive point map of all text locations
- Blue points = Reference positions
- Red points = Test positions
- Green points = Matched positions

### Tab 4: ⚙️ Settings
- **Visualization Options**:
  - Toggle bounding boxes
  - Toggle center points
  - Toggle zone grid overlay
- **Confidence Threshold**: Adjust minimum confidence (0.1 - 0.9)
- **Export Options**: Various export formats
- **System Information**: OCR engine status

---

## 📊 Spatial Data Format

### TextDetection Object
```json
{
  "text": "100mg",
  "confidence": 0.95,
  "bbox": [[120, 45], [180, 45], [180, 70], [120, 70]],
  "center": [150, 57],
  "area": 1500.0,
  "engine": "PaddleOCR",
  "zone": "top-left"
}
```

### Comparison Output
```json
{
  "matches": [
    {
      "text": "ASPIRIN",
      "ref_location": [300, 150],
      "test_location": [305, 152],
      "shift_distance": 5.39,
      "shift_vector": [5, 2],
      "ref_zone": "center",
      "test_zone": "center",
      "zone_match": true
    }
  ],
  "location_shifts": [
    {
      "text": "Exp. Date",
      "shift_distance": 67.8,
      "shift_vector": [-45, 50]
    }
  ],
  "missing": [...],
  "extra": [...]
}
```

---

## 🎯 Zone System

Image is divided into 9 zones (3×3 grid):

```
┌─────────────┬─────────────┬─────────────┐
│  top-left   │ top-center  │  top-right  │
├─────────────┼─────────────┼─────────────┤
│ middle-left │   center    │middle-right │
├─────────────┼─────────────┼─────────────┤
│ bottom-left │bottom-center│bottom-right │
└─────────────┴─────────────┴─────────────┘
```

**Use Cases:**
- Detect if text moved from header to footer
- Ensure logo placement consistency
- Verify regulatory text positioning
- Track batch code location consistency

---

## 📈 Key Metrics Explained

### **Accuracy**
- Percentage of reference texts found in test label
- Formula: `(Matched / Total Reference) × 100`

### **Location Shift**
- Distance between reference and test positions
- Measured in pixels
- Significant shift: > 50 pixels

### **Zone Mismatch**
- Text found in different zone than reference
- Example: "Warning" moved from bottom to top

### **Shift Vector**
- Direction of movement: `(dx, dy)`
- Positive dx = moved right
- Positive dy = moved down

---

## 🔧 Advanced Features

### Spatial Filtering
- Filter detections by zone
- Filter by confidence threshold
- Filter by text area (size)

### Batch Processing
- Load multiple test images
- Navigate with Previous/Next buttons
- Batch export all results

### Visual Customization
- Show/hide bounding boxes
- Show/hide center points
- Show/hide zone grid
- Color-coded by OCR engine

---

## 📤 Export Options

### 1. Comprehensive Report (TXT)
Human-readable text report with:
- Overall accuracy
- List of matches, missing, extra texts
- Location shift details
- Zone mismatch information

### 2. Spatial Data (JSON)
Machine-readable format with:
- All text detections with coordinates
- Bounding boxes (4 corner points)
- Center points
- Zone classifications
- Comparison results

### 3. Zone Statistics (CSV)
Spreadsheet format with:
- Text counts per zone
- Zone-by-zone comparison
- Suitable for Excel analysis

### 4. Annotated Images (PNG)
Visual exports with:
- Bounding boxes drawn on images
- Center points marked
- Text labels with confidence scores

---

## 🎓 Use Cases

### 1. **Pharmaceutical Labels**
- Verify drug name position consistency
- Check batch code and expiry date locations
- Ensure regulatory text placement
- Detect label design changes

### 2. **Food & Beverage**
- Nutritional information positioning
- Allergen warning locations
- Brand logo placement verification
- Barcode position consistency

### 3. **Shipping Labels**
- Address block positioning
- Tracking number location
- Zone-based routing code verification
- Barcode placement accuracy

### 4. **Product Packaging**
- Multi-language text positioning
- Warning label locations
- SKU and batch code placement
- Country-specific text zones

### 5. **Quality Control**
- Automated label inspection
- Position drift detection over production runs
- Template compliance verification
- Printing alignment checking

---

## 🆚 Comparison with Standard System

| Feature | Standard Inspector | **Spatial Inspector** |
|---------|-------------------|----------------------|
| Text extraction | ✅ Yes | ✅ Yes |
| Bounding boxes | ❌ No | ✅ **Yes** |
| Location tracking | ❌ No | ✅ **Yes (x,y coordinates)** |
| Zone analysis | ❌ No | ✅ **Yes (9 zones)** |
| Position comparison | ❌ No | ✅ **Yes (shift detection)** |
| Heatmap visualization | ❌ No | ✅ **Yes** |
| Location map | ❌ No | ✅ **Yes** |
| Spatial data export | ❌ No | ✅ **Yes (JSON/CSV)** |
| Triple OCR engines | ✅ Yes | ✅ Yes |
| Batch processing | ✅ Yes | ✅ Yes |

---

## 🐛 Troubleshooting

### OCR Engines Not Loading
```bash
# Install/reinstall OCR engines
pip install paddleocr --upgrade
pip install easyocr --upgrade
pip install pytesseract

# For Tesseract, also install binary:
# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
# Linux: sudo apt-get install tesseract-ocr
# Mac: brew install tesseract
```

### Canvas Not Displaying Images
- Ensure tkinter is installed (comes with Python)
- Check Pillow version: `pip install Pillow --upgrade`

### Slow Performance
- Close other tabs when processing
- Reduce confidence threshold to filter more detections
- Process one test image at a time for large images

### Inaccurate Location Tracking
- Use higher resolution images (300 DPI+)
- Ensure images are properly aligned
- Check that image is not skewed or rotated

---

## 🔬 Technical Details

### Spatial Calculation Methods

**Center Point:**
```python
center_x = sum([p[0] for p in bbox]) / 4
center_y = sum([p[1] for p in bbox]) / 4
```

**Bounding Box Area:**
```python
width = max(x_coords) - min(x_coords)
height = max(y_coords) - min(y_coords)
area = width × height
```

**Zone Determination:**
```python
col = "left" if x < w/3 else "center" if x < 2*w/3 else "right"
row = "top" if y < h/3 else "middle" if y < 2*h/3 else "bottom"
zone = f"{row}-{col}"
```

**Location Shift:**
```python
dx = test_center[0] - ref_center[0]
dy = test_center[1] - ref_center[1]
distance = sqrt(dx² + dy²)
```

---

## 📚 Example Workflow

### Scenario: Pharmaceutical Label QC

1. **Load reference label**: Golden sample with correct positioning
2. **Load batch of 50 test labels**: Production run samples
3. **Run extraction**: System processes all in background
4. **Review results**:
   - 48/50 labels: 98%+ accuracy ✅
   - 2 labels: "Exp. Date" shifted 75px ⚠️
   - Zone analysis: All warnings in bottom-left zone ✅
5. **Export data**:
   - JSON for database record
   - CSV for production log
   - Annotated images for failed labels
6. **Decision**: Flag 2 labels for manual review

---

## 🚀 Advanced Tips

### Maximizing Accuracy
- Use high-quality scans (300+ DPI)
- Ensure consistent lighting
- Keep labels flat and aligned
- Use white/light backgrounds

### Spatial Analysis Best Practices
- Define acceptable shift threshold (e.g., ±20px)
- Monitor zone consistency across batches
- Track trends in location drift over time
- Set up automated alerts for large shifts

### Performance Optimization
- Process smaller image regions if only checking specific zones
- Use confidence threshold to filter noise
- Batch process during off-hours
- Cache reference data for repeated comparisons

---

## 📄 License

This project is part of the Label-Inspection system. See parent directory for license information.

---

## 🤝 Contributing

Improvements and suggestions welcome! Key areas for enhancement:
- Additional visualization types
- Machine learning for shift prediction
- Real-time camera integration with tracking
- Multi-page document support

---

## 📞 Support

For issues or questions:
1. Check this README first
2. Review the troubleshooting section
3. Check parent directory documentation
4. Ensure all dependencies are installed

---

## 🎉 Summary

The **Spatial Label Inspector** extends basic text extraction with:
- ✅ Precise location tracking (x, y coordinates)
- ✅ Bounding box detection
- ✅ Zone-based analysis (9-zone grid)
- ✅ Location shift detection (pixel-level)
- ✅ Interactive visualizations
- ✅ Comprehensive spatial data exports

**Perfect for quality control where positioning matters as much as content!**

---

*Built with ❤️ using PaddleOCR, EasyOCR, Tesseract, OpenCV, and tkinter*
