# ⚡ Quick Start Guide - Spatial Label Inspector

**Get up and running in 5 minutes!**

---

## 📦 Installation (2 minutes)

### Step 1: Install Dependencies
```bash
cd enhanced
pip install -r requirements.txt
```

*This installs PaddleOCR, EasyOCR, Tesseract, OpenCV, and other required packages.*

### Step 2: Launch Application

**Windows:**
```bash
run_spatial_inspector.bat
```

**Linux/Mac:**
```bash
chmod +x run_spatial_inspector.sh
./run_spatial_inspector.sh
```

**Or directly:**
```bash
python spatial_label_inspector.py
```

---

## 🎯 Basic Usage (3 minutes)

### 1. Load Reference Label (30 seconds)
1. Click **"📁 Load Reference"** button
2. Select your golden/correct label image
3. System automatically extracts all text with locations
4. View bounding boxes and positions on the left panel

### 2. Load Test Label (30 seconds)
1. Click **"📁 Load Test Image(s)"** button
2. Select one or more labels to inspect
3. Images loaded and ready for comparison

### 3. Extract & Compare (1 minute)
1. Click **"🔍 Extract & Compare"** button
2. Wait for processing (3-10 seconds per image)
3. View results in three panels:
   - **Left**: Reference with bounding boxes
   - **Middle**: Test with bounding boxes
   - **Right**: Comparison results

### 4. Review Results (1 minute)
- **Accuracy percentage**: Overall match rate
- **Matches**: Texts found in both labels
- **Missing**: Texts in reference but not in test
- **Location Shifts**: Texts that moved positions
- **Zone Mismatches**: Texts in different zones

---

## 📊 Understanding Results

### Visual Indicators

**Bounding Boxes (Colored by Engine):**
- 🔴 **Red**: PaddleOCR detections
- 🔵 **Cyan**: EasyOCR detections  
- 🔵 **Blue**: Tesseract detections

**Center Points:**
- 🔴 **Red dots**: Exact center of each text element

**Accuracy Score:**
- 🟢 **90-100%**: EXCELLENT - Label passes QC
- 🟡 **75-89%**: GOOD - Minor issues
- 🟠 **<75%**: NEEDS REVIEW - Significant issues

---

## 🗺️ Explore Other Tabs

### Zone Analysis Tab
- View text distribution across 9 zones
- Heatmap showing text density
- Zone-by-zone comparison

### Location Map Tab
- Interactive map of text positions
- Blue points = Reference
- Red points = Test
- Visual position comparison

### Settings Tab
- Toggle bounding boxes on/off
- Toggle center points on/off
- Adjust confidence threshold
- System information

---

## 💾 Export Your Data

### Quick Export Options:

**1. Text Report**
- Click **"💾 Export Report"**
- Human-readable summary (.txt)

**2. Spatial Data**
- Click **"📊 Export Spatial Data"**
- Complete coordinates and bounding boxes (.json)

**3. Zone Statistics**
- Go to Settings tab
- Click **"📈 Export Zone Statistics"**
- Spreadsheet format (.csv)

**4. Annotated Images**
- Go to Settings tab
- Click **"🖼️ Export Annotated Images"**
- Images with bounding boxes (.png)

---

## 🎓 Example: Pharmaceutical Label

### Reference Label Contains:
```
• Drug Name: "ASPIRIN 100mg" at (300, 50) - Zone: top-center
• Batch No: "BN12345" at (100, 200) - Zone: middle-left
• Exp. Date: "12/2025" at (100, 400) - Zone: bottom-left
• Warning: "Keep away from children" at (300, 450) - Zone: bottom-center
```

### Test Label Results:
```
✅ ASPIRIN 100mg - Matched (location: same, zone: top-center)
✅ BN12345 - Matched (location: same, zone: middle-left)
⚠️  12/2025 - Matched (location: shifted 45px, zone: bottom-left → bottom-center)
✅ Keep away from children - Matched (location: same, zone: bottom-center)

Overall Accuracy: 100% (all texts found)
Location Shifts: 1 (Exp. Date moved)
```

---

## 🔍 Common Scenarios

### Scenario 1: Perfect Match
```
Accuracy: 100%
Matches: 25/25
Missing: 0
Location Shifts: 0
Zone Mismatches: 0

Action: ✅ PASS - Label is perfect
```

### Scenario 2: Position Drift
```
Accuracy: 100%
Matches: 25/25
Missing: 0
Location Shifts: 3 (avg 35px)
Zone Mismatches: 0

Action: ⚠️ REVIEW - Content correct but positions shifted
```

### Scenario 3: Missing Text
```
Accuracy: 92%
Matches: 23/25
Missing: 2 ("Batch No", "Exp Date")
Location Shifts: 0
Zone Mismatches: 0

Action: ❌ FAIL - Critical information missing
```

### Scenario 4: Wrong Zone
```
Accuracy: 100%
Matches: 25/25
Missing: 0
Location Shifts: 5
Zone Mismatches: 2 (Warning moved from bottom to top)

Action: ⚠️ FAIL - Regulatory text in wrong position
```

---

## ⚙️ Settings Tips

### Adjust Confidence Threshold
- **Low (0.3)**: Detect more text, may include noise
- **Medium (0.5)**: Balanced detection
- **High (0.7)**: Only high-confidence text, may miss some

### Visualization Options
- **Bounding Boxes**: See detection areas (recommended: ON)
- **Center Points**: See exact positions (recommended: ON)
- **Zone Grid**: See 9-zone divisions (optional)

---

## 🚀 Next Steps

1. ✅ **Try with your own labels** - Load a reference and test it!
2. 📊 **Explore zone analysis** - Understand text distribution
3. 💾 **Export spatial data** - Use JSON for further analysis
4. 🔄 **Batch process** - Load multiple test images
5. 📈 **Track trends** - Compare results over time

---

## ❓ Quick Troubleshooting

**Problem**: Images not loading
- **Solution**: Check file format (use .png, .jpg, .jpeg)

**Problem**: No text detected
- **Solution**: Lower confidence threshold in Settings tab

**Problem**: Slow processing
- **Solution**: Process one image at a time, close other apps

**Problem**: Bounding boxes not visible
- **Solution**: Check "Show Bounding Boxes" in Settings

---

## 🎯 Key Takeaway

The **Spatial Label Inspector** gives you:
1. **What text** is on the label (content)
2. **Where it is** located (position)
3. **How it moved** compared to reference (shift)
4. **Which zone** it's in (spatial distribution)

**Perfect for quality control where positioning matters!**

---

*Need more details? Check the full `README.md` in this folder.*
