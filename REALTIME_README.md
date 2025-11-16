# Advanced Label Inspector - Real-Time Edition

## 🚀 New Features

This enhanced version adds **real-time camera detection** while preserving all original batch comparison features.

### Key Enhancements

#### ⚡ Real-Time Detection
- **Live camera feed** with OCR text extraction
- **Optimized processing** with frame skipping (configurable)
- **Bounding box visualization** on detected text
- **Live FPS monitoring** for performance tracking
- **Instant comparison** with reference labels

#### 🎯 Speed Optimizations
- **Frame skipping**: Process every Nth frame (default: 3) for better performance
- **Quick preprocessing**: Streamlined preprocessing for real-time mode
- **Result caching**: Cache recent results to avoid reprocessing
- **Single-engine mode**: Uses fastest OCR engine (PaddleOCR) for real-time
- **GPU support**: Ready for GPU acceleration (set `use_gpu=True`)

#### 🎨 Dual Mode Interface
- **Batch Comparison Mode**: Original functionality for comparing multiple images
- **Real-Time Detection Mode**: NEW live camera detection
- **Settings Tab**: Configure performance and detection parameters

---

## 📋 Requirements

All dependencies from the original project, plus:
- OpenCV with camera support
- Numpy for image processing
- Threading support (built-in Python)

---

## 🎮 Usage

### Quick Start

```batch
run_realtime.bat
```

### Features Overview

#### 1. **Batch Comparison Mode** (Original)
   - Load reference label
   - Load multiple test images
   - Compare all images at once
   - View detailed comparison results
   - Export results to JSON

#### 2. **Real-Time Detection Mode** (NEW)
   - Select camera (0, 1, or 2)
   - Click "Start Camera" to begin
   - View live OCR detection
   - See bounding boxes on detected text
   - Monitor FPS for performance
   - Capture frames for later analysis
   - Compare live feed with reference

#### 3. **Settings**
   - **Confidence Threshold**: Adjust OCR confidence (0.1 - 0.9)
   - **Frame Skip**: Control processing frequency (1-10)
   - **Show Bounding Boxes**: Toggle visualization
   - **System Info**: View OCR engine status

---

## ⚙️ Performance Tuning

### For Maximum Speed

1. **Enable GPU** (if available):
   ```python
   # In OptimizedOCREngine.__init__():
   self.paddle_ocr = PaddleOCR(use_gpu=True, ...)
   self.easy_reader = easyocr.Reader(['en'], gpu=True)
   ```

2. **Increase Frame Skip**:
   - Settings → Frame Skip: 5-10
   - Processes fewer frames but faster

3. **Lower Confidence Threshold**:
   - Settings → Confidence: 0.3
   - Faster detection, more results

### For Maximum Accuracy

1. **Decrease Frame Skip**:
   - Settings → Frame Skip: 1
   - Processes every frame

2. **Higher Confidence Threshold**:
   - Settings → Confidence: 0.7
   - Fewer false positives

3. **Use Batch Mode**:
   - Batch mode uses all OCR engines + preprocessing variants
   - More accurate but slower

---

## 🔧 Technical Details

### Architecture

```
OptimizedOCREngine
├── Quick Preprocessing (real-time)
│   ├── CLAHE enhancement
│   └── Fast denoising
├── Full Preprocessing (batch)
│   ├── 12+ image variants
│   └── Multiple algorithms
├── Real-Time Extraction
│   ├── Frame skipping
│   ├── Single engine (PaddleOCR)
│   └── Result caching
└── Batch Extraction
    ├── All engines (Paddle, Easy, Tesseract)
    ├── All variants
    └── Consensus scoring

RealtimeLabelInspector
├── Batch Mode Tab
│   ├── Reference loading
│   ├── Test image comparison
│   └── Result export
├── Real-Time Mode Tab
│   ├── Camera feed
│   ├── Live detection
│   └── Frame capture
└── Settings Tab
    ├── Performance tuning
    └── System info
```

### OCR Pipeline

**Real-Time Mode:**
1. Capture frame from camera
2. Frame skip check (process every Nth)
3. Quick preprocessing (CLAHE + denoise)
4. PaddleOCR extraction
5. Bounding box drawing
6. Display results

**Batch Mode:**
1. Load reference/test images
2. Create 12+ preprocessed variants
3. Run all OCR engines on all variants
4. Combine and deduplicate results
5. Consensus scoring
6. Detailed comparison

### Performance Metrics

- **Real-Time FPS**: 5-15 FPS (depends on hardware)
- **Batch Processing**: 2-5 seconds per image
- **Memory Usage**: ~500MB (with caching)
- **CPU Usage**: 30-60% single core

---

## 📊 Comparison: Real-Time vs Batch

| Feature | Real-Time Mode | Batch Mode |
|---------|---------------|------------|
| **Speed** | Fast (5-15 FPS) | Slower (2-5s per image) |
| **Accuracy** | Good (single engine) | Excellent (all engines) |
| **OCR Engines** | PaddleOCR only | Paddle + Easy + Tesseract |
| **Preprocessing** | Quick (2 steps) | Comprehensive (12+ variants) |
| **Use Case** | Live inspection | Quality control |
| **Results** | Instant feedback | Detailed analysis |

---

## 🎯 Best Practices

### Real-Time Detection

1. **Good Lighting**: Ensure labels are well-lit
2. **Stable Camera**: Use tripod or stable mount
3. **Focus Distance**: Keep labels at optimal focus distance
4. **Frame Skip**: Start with 3, adjust based on FPS
5. **Reference First**: Load reference before starting camera

### Batch Comparison

1. **High-Quality Images**: Use clear, well-lit photos
2. **Consistent Angle**: Keep camera angle consistent
3. **Reference Standards**: Use perfect label as reference
4. **Multiple Tests**: Compare multiple samples
5. **Export Results**: Save results for documentation

---

## 🐛 Troubleshooting

### Camera Issues

**Camera not opening:**
- Try different camera indices (0, 1, 2)
- Check if camera is used by another application
- Verify camera permissions

**Low FPS:**
- Increase frame skip (Settings → Frame Skip)
- Enable GPU if available
- Close other applications
- Lower camera resolution

### Detection Issues

**Missing text:**
- Lower confidence threshold
- Improve lighting
- Move camera closer
- Check focus

**False detections:**
- Raise confidence threshold
- Improve lighting contrast
- Remove background clutter

---

## 📝 Keyboard Shortcuts

- **Batch Mode:**
  - `Ctrl+R`: Load reference
  - `Ctrl+T`: Load test images
  - `Ctrl+C`: Compare all
  - `Ctrl+E`: Export results

- **Real-Time Mode:**
  - `Space`: Capture frame
  - `Esc`: Stop camera

---

## 🔄 Upgrade from Original

This version is **100% backward compatible**:
- All original batch features work exactly the same
- Real-time mode is an additional feature
- Same file formats and exports
- Same OCR engines and algorithms

To use old functionality:
1. Just use the "Batch Comparison" tab
2. Ignore the "Real-Time Detection" tab

---

## 💡 Tips & Tricks

1. **Best Camera Setup**:
   - Fixed mount at 30-50cm distance
   - Diffused LED lighting from sides
   - Dark background for contrast

2. **Optimal Settings**:
   - Confidence: 0.5 (balanced)
   - Frame Skip: 3 (smooth)
   - Bounding Boxes: ON (for debugging)

3. **Workflow**:
   - Load reference in Batch mode
   - Switch to Real-Time mode
   - Start camera for live inspection
   - Capture frames that need detailed analysis
   - Switch back to Batch mode for comparison

4. **Performance Monitoring**:
   - Watch FPS counter
   - If FPS < 5: increase frame skip
   - If FPS > 15: decrease frame skip for better accuracy

---

## 📈 Future Enhancements

Potential additions:
- [ ] Multi-camera support
- [ ] Video file input
- [ ] GPU acceleration auto-detection
- [ ] Real-time statistics dashboard
- [ ] Automatic defect detection
- [ ] Cloud integration
- [ ] Mobile app support
- [ ] Barcode/QR code detection

---

## 🤝 Support

For issues or questions:
1. Check this README
2. Review Settings → System Information
3. Check console output for errors
4. Verify camera and OCR engines are working

---

## 📄 License

Same as original project.

---

**Enjoy fast, accurate, real-time label inspection! 🚀**
