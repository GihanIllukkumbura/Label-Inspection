# 🚀 Quick Start Guide - Advanced Label Inspector

## 📋 What You Need

1. **Python 3.8+** installed
2. **2-3 GB disk space** for OCR models (downloaded automatically on first run)
3. **Label images** (reference and test images)

## ⚡ 5-Minute Setup

### Step 1: Install Dependencies
```bash
# Windows
pip install -r requirements.txt

# Linux/Mac
pip3 install -r requirements.txt
```

### Step 2: Run the Application
```bash
# Windows - Double-click this file:
run_advanced_inspector.bat

# OR run manually:
python advanced_label_inspector.py
```

### Step 3: First-Time Initialization
Wait 1-2 minutes for OCR engines to download models (only first time).

---

## 🎯 Basic Usage (3 Simple Steps)

### 1️⃣ Load Your Reference Label
- Click **"📁 Load Reference Image"** (left panel)
- Choose your correct/master label image
- Wait for automatic text extraction (~20 seconds)
- Review extracted text in the display below

### 2️⃣ Load Test Label(s)
- Click **"📁 Load Test Image(s)"** (middle panel)  
- Select one or more labels to verify
- Click **"🔍 Extract & Compare"**
- Wait for processing (~20 seconds per image)

### 3️⃣ Review Results
- Check the **Accuracy Score** (right panel)
- Review matches, missing texts, and extra texts
- Export report if needed

**That's it!** 🎉

---

## 📸 Example Workflow

### Scenario: Verify Product Labels

**Reference Label**: Your approved master label

**Test Labels**: 10 labels from production batch

**Process**:
1. Load master label → Extract text
2. Load all 10 test labels → Extract & compare each
3. Use ⬅️ ➡️ buttons to navigate
4. Export report showing which labels passed/failed

---

## 🎨 Understanding Results

### Accuracy Score
- **90-100%** 🟢 = EXCELLENT (minor or no issues)
- **75-89%** 🟡 = GOOD (small differences)
- **50-74%** 🟠 = FAIR (noticeable issues)
- **Below 50%** 🔴 = POOR (major problems)

### Result Categories

| Symbol | Meaning | What It Shows |
|--------|---------|---------------|
| ✅ **Exact Match** | Perfect match | Text is identical in both images |
| 🟡 **Close Match** | Similar (95%+) | Minor difference (spacing, case, etc.) |
| ❌ **Missing** | Not in test | Text in reference but not found in test |
| 🟣 **Extra** | Not in reference | Extra text found in test |

---

## 💡 Pro Tips

### For Best Results:
1. **Reference Image Quality**
   - Use the clearest, highest quality image
   - This becomes your "gold standard"
   - All tests compare against this

2. **Image Requirements**
   - Minimum 300 DPI
   - Good lighting (no shadows)
   - Sharp focus
   - Text clearly visible

3. **Settings Adjustment**
   - **Low confidence threshold (0.3)** = Detect more text (may include noise)
   - **High confidence threshold (0.7)** = Only detect reliable text
   - Start at 0.5, adjust based on results

4. **Batch Processing**
   - Load all test images at once
   - Use arrow buttons to navigate
   - Export combined report at the end

---

## 🔧 Troubleshooting

### "No text detected"
**Fix**: Lower confidence threshold in Settings tab (try 0.3)

### "Too many false detections"  
**Fix**: Raise confidence threshold (try 0.6-0.7)

### "Processing is slow"
**Normal**: Each image takes 20-30 seconds for maximum extraction
**Why**: System tries 12+ preprocessing variants with 3 OCR engines

### OCR Engine Errors
**Fix**: 
```bash
pip install --upgrade paddleocr easyocr pytesseract
```

---

## 📤 Exporting Results

### Quick Export:
1. Click **"💾 Export Report"** (bottom right)
2. Choose format:
   - **TXT**: Easy to read
   - **JSON**: For other programs
   - **CSV**: Open in Excel
3. Select save location

### What's Included:
- Reference texts
- All test results
- Accuracy scores
- Detailed comparisons
- Statistics

---

## 🆚 vs Enhanced System

**Use Advanced System For**:
✅ Reference vs test comparison
✅ Quality control
✅ Maximum text extraction
✅ Detailed mismatch analysis

**Use Enhanced System For**:
✅ Real-time camera feed
✅ Live monitoring
✅ Faster processing

*See SYSTEM_COMPARISON.md for full details*

---

## 📚 Need More Help?

- **Full Guide**: Read `ADVANCED_INSPECTOR_GUIDE.md`
- **Comparison**: See `SYSTEM_COMPARISON.md`
- **Issues**: Check Troubleshooting section

---

## 🎓 Example Use Cases

### Quality Control
1. Load approved master label as reference
2. Load production batch images as tests
3. Identify which labels have errors
4. Export report for documentation

### Compliance Check
1. Load regulatory-approved label as reference
2. Load current labels as tests
3. Verify all required text is present
4. Check for unauthorized additions

### Document Verification
1. Load original document as reference
2. Load copy/photo as test
3. Verify authenticity
4. Detect alterations

---

## ✅ Checklist for First Use

- [ ] Python installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Reference image ready (your "correct" label)
- [ ] Test images ready (labels to verify)
- [ ] Run application (`run_advanced_inspector.bat`)
- [ ] Wait for OCR models to download (first time only)
- [ ] Load reference image
- [ ] Load test image(s)
- [ ] Review results
- [ ] Export report (optional)

---

## 🚀 Ready to Start!

```bash
# Windows
run_advanced_inspector.bat

# Linux/Mac  
bash run_advanced_inspector.sh

# Or directly
python advanced_label_inspector.py
```

**Processing your first label will take 2-3 minutes** as models download.
**Subsequent runs will be much faster** (~20-30 seconds per image).

---

**Questions?** Check the full guide: `ADVANCED_INSPECTOR_GUIDE.md`

**Good luck with your label inspection!** 🎯
