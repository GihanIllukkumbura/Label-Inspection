# 🎯 Spatial Label Inspector - Technical Architecture

## System Architecture

### High-Level Architecture
```
┌─────────────────────────────────────────────────────────────┐
│                    USER INTERFACE LAYER                      │
│  ┌──────────────┬──────────────┬──────────────────────────┐ │
│  │   Tkinter    │  Canvas      │   Tab Navigation         │ │
│  │   Main GUI   │  Rendering   │   (4 tabs)              │ │
│  └──────────────┴──────────────┴──────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  PROCESSING LAYER                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │   SpatialOCREngine                                    │   │
│  │   - PaddleOCR Integration                             │   │
│  │   - EasyOCR Integration                               │   │
│  │   - Tesseract Integration                             │   │
│  │   - Spatial Calculation (bbox, center, zone)          │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │   SpatialAnalyzer (spatial_utils.py)                  │   │
│  │   - Centroid calculation                              │   │
│  │   - Density analysis                                  │   │
│  │   - Clustering detection                              │   │
│  │   - Layout comparison                                 │   │
│  │   - Rotation/scale detection                          │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                  VISUALIZATION LAYER                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │   VisualizationEngine (visualization_utils.py)        │   │
│  │   - Bounding box rendering                            │   │
│  │   - Heatmap generation                                │   │
│  │   - Zone comparison charts                            │   │
│  │   - Location shift arrows                             │   │
│  │   - Summary dashboards                                │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                     DATA LAYER                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │   TextDetection (dataclass)                           │   │
│  │   - text, confidence, bbox, center                    │   │
│  │   - area, engine, zone                                │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │   Export Formats                                      │   │
│  │   - JSON (spatial data)                               │   │
│  │   - CSV (zone statistics)                             │   │
│  │   - TXT (reports)                                     │   │
│  │   - PNG (annotated images)                            │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

### Complete Processing Pipeline
```
1. USER ACTION
   │
   ├─ Load Reference Image
   │  └─> cv2.imread() → Reference Image Array
   │      └─> SpatialOCREngine.extract_all()
   │          ├─> preprocess_image_variants() [not used in enhanced]
   │          ├─> extract_with_paddleocr()
   │          │   └─> TextDetection(text, bbox, center, zone...)
   │          ├─> extract_with_easyocr()
   │          │   └─> TextDetection(...)
   │          └─> extract_with_tesseract()
   │              └─> TextDetection(...)
   │
   ├─ Load Test Image(s)
   │  └─> cv2.imread() → Test Image Array(s)
   │      └─> Store in test_images list
   │
   ├─ Extract & Compare
   │  └─> Extract test texts (same as reference)
   │      └─> perform_spatial_comparison()
   │          ├─> Match by text similarity
   │          ├─> Calculate location shifts (dx, dy, distance)
   │          ├─> Detect zone mismatches
   │          ├─> Identify missing texts
   │          └─> Identify extra texts
   │              └─> Comparison Results Dict
   │
   ├─ Visualize
   │  ├─> draw_annotations() → Annotated canvas
   │  ├─> update_spatial_analysis() → Zone heatmap
   │  └─> update_location_map() → Position map
   │
   └─ Export
      ├─> export_spatial_data() → JSON file
      ├─> export_zone_statistics() → CSV file
      ├─> export_report() → TXT file
      └─> export_annotated_images() → PNG files
```

## Core Components

### 1. TextDetection DataClass
```python
@dataclass
class TextDetection:
    text: str               # Detected text content
    confidence: float       # OCR confidence (0.0-1.0)
    bbox: List[List[int]]  # [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
    center: Tuple[int,int] # (x, y) center coordinates
    area: float            # Bounding box area in pixels²
    engine: str            # 'PaddleOCR' | 'EasyOCR' | 'Tesseract'
    zone: str              # 'top-left' | 'center' | etc.
```

### 2. SpatialOCREngine
**Purpose**: Extract text with spatial information

**Key Methods**:
- `extract_all(image)` → List[TextDetection]
- `calculate_bbox_center(bbox)` → (x, y)
- `calculate_bbox_area(bbox)` → float
- `determine_zone(center, image_shape)` → zone_name

**Zone System** (3×3 Grid):
```
┌─────────────┬─────────────┬─────────────┐
│  top-left   │ top-center  │  top-right  │  Y < h/3
├─────────────┼─────────────┼─────────────┤
│ middle-left │   center    │middle-right │  h/3 < Y < 2h/3
├─────────────┼─────────────┼─────────────┤
│ bottom-left │bottom-center│bottom-right │  Y > 2h/3
└─────────────┴─────────────┴─────────────┘
   X < w/3      w/3 < X < 2w/3   X > 2w/3
```

### 3. SpatialLabelInspector (Main App)
**Purpose**: GUI application and workflow management

**Key Attributes**:
- `reference_image`: CV2 image array
- `reference_detections`: List[TextDetection]
- `test_images`: List[Dict] with image, detections, comparison
- `comparison_history`: Historical results

**GUI Structure**:
```
┌─────────────────────────────────────────────────────────────┐
│  [Load Ref] [Load Test] [Extract] [◄ Prev] [Next ►] [Export]│
├─────────────────────────────────────────────────────────────┤
│  TAB 1: 📍 Spatial Comparison                                │
│  ┌──────────────┬──────────────┬──────────────────────┐    │
│  │  Reference   │     Test     │   Results            │    │
│  │  Canvas      │   Canvas     │   ScrolledText       │    │
│  └──────────────┴──────────────┴──────────────────────┘    │
├─────────────────────────────────────────────────────────────┤
│  TAB 2: 🗺️ Zone Analysis                                    │
│  ┌────────────────────────┬──────────────────────────┐     │
│  │   Heatmap Canvas       │   Details Text           │     │
│  └────────────────────────┴──────────────────────────┘     │
├─────────────────────────────────────────────────────────────┤
│  TAB 3: 🎯 Location Map                                      │
│  ┌───────────────────────────────────────────────────┐     │
│  │   Interactive Location Map Canvas                  │     │
│  └───────────────────────────────────────────────────┘     │
├─────────────────────────────────────────────────────────────┤
│  TAB 4: ⚙️ Settings                                          │
│  - Visualization options                                    │
│  - Confidence threshold                                     │
│  - Export options                                           │
└─────────────────────────────────────────────────────────────┘
```

## Spatial Comparison Algorithm

### Step-by-Step Process

**Input**: ref_detections, test_detections

**Output**: Comparison dictionary with matches, missing, extra, shifts, zone_mismatches

```python
1. CREATE TEXT MAPS
   ref_texts = {det.text.lower(): det for det in ref_detections}
   test_texts = {det.text.lower(): det for det in test_detections}

2. FOR EACH reference text:
   
   IF text exists in test_texts:
      ├─ EXACT MATCH FOUND
      ├─ Calculate location shift:
      │  ├─ dx = test.center[0] - ref.center[0]
      │  ├─ dy = test.center[1] - ref.center[1]
      │  └─ distance = sqrt(dx² + dy²)
      │
      ├─ Check zone match:
      │  └─ zone_match = (ref.zone == test.zone)
      │
      └─ Store match info:
         {
           text, ref_location, test_location,
           shift_distance, shift_vector,
           ref_zone, test_zone, zone_match
         }
      
      IF distance > 50px:
         └─ Add to location_shifts
      
      IF not zone_match:
         └─ Add to zone_mismatches
   
   ELSE:
      ├─ TEXT NOT FOUND
      ├─ Search for similar text (SequenceMatcher):
      │  └─ IF similarity >= 85%:
      │     └─ Store as potential match
      │
      └─ Add to missing:
         {
           text, location, zone,
           similar_text, similarity
         }

3. FOR EACH test text NOT in reference:
   └─ Add to extra:
      {text, location, zone}

4. CALCULATE METRICS
   ├─ total_ref = len(ref_detections)
   ├─ total_test = len(test_detections)
   ├─ matched = len(matches)
   └─ accuracy = (matched / total_ref) × 100
```

## Spatial Calculations

### 1. Center Point Calculation
```python
# For 4-corner bounding box: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
x_coords = [p[0] for p in bbox]
y_coords = [p[1] for p in bbox]
center_x = sum(x_coords) / 4
center_y = sum(y_coords) / 4
center = (center_x, center_y)
```

### 2. Area Calculation
```python
width = max(x_coords) - min(x_coords)
height = max(y_coords) - min(y_coords)
area = width × height
```

### 3. Zone Determination
```python
h, w = image.shape[:2]
x, y = center

col = "left"   if x < w/3     else
      "center" if x < 2*w/3   else
      "right"

row = "top"    if y < h/3     else
      "middle" if y < 2*h/3   else
      "bottom"

zone = f"{row}-{col}"  # e.g., "top-left", "center"
```

### 4. Location Shift
```python
dx = test_center[0] - ref_center[0]
dy = test_center[1] - ref_center[1]
distance = sqrt(dx² + dy²)
shift_vector = (dx, dy)

# Interpretation:
# distance < 20px  → Minimal shift (green)
# distance < 50px  → Moderate shift (orange)
# distance >= 50px → Significant shift (red)
```

## Advanced Features (spatial_utils.py)

### SpatialAnalyzer Class

**1. Centroid Calculation**
```python
centers = [d.center for d in detections]
centroid_x = mean([c[0] for c in centers])
centroid_y = mean([c[1] for c in centers])
```

**2. Spatial Spread**
```python
spread = std_dev(all_centers)
# Higher spread = more dispersed text
```

**3. Density Calculation**
```python
density = (num_detections / image_area) × 10000
# Texts per 10,000 pixels²
```

**4. Clustering Score**
```python
pairwise_distances = [dist(i, j) for all pairs]
avg_distance = mean(pairwise_distances)
clustering = 1.0 - (avg_distance / max_possible_distance)
# 0.0 = very dispersed, 1.0 = very clustered
```

**5. Layout Similarity**
```python
centroid_score = 1.0 - (centroid_distance / 500)
spread_score = 1.0 - (abs(ref_spread - test_spread) / 500)
count_score = min(ref_count, test_count) / max(ref_count, test_count)

layout_similarity = 0.4×centroid + 0.3×spread + 0.3×count
```

## Visualization System (visualization_utils.py)

### VisualizationEngine

**1. Bounding Box Drawing**
```python
Color scheme by engine:
- PaddleOCR: Red (#FF6B6B)
- EasyOCR:   Cyan (#4ECDC4)
- Tesseract: Blue (#45B7D1)
```

**2. Zone Heatmap**
```python
3×3 grid, each cell shows:
- Reference count (blue intensity)
- Test count (number)
- Color intensity = count / max_count
```

**3. Location Shift Arrows**
```python
For each matched pair:
- Draw arrow from ref position → test position
- Color based on distance:
  • Green (<20px): Minimal
  • Orange (20-50px): Moderate
  • Red (>50px): Significant
- Label with distance
```

**4. Comparison Charts**
```python
Bar chart with:
- X-axis: 9 zones
- Y-axis: Text count
- Blue bars: Reference
- Coral bars: Test
- Value labels on top of bars
```

## Export Formats

### 1. JSON Export (Spatial Data)
```json
{
  "reference": {
    "path": "/path/to/reference.jpg",
    "detections": [
      {
        "text": "100mg",
        "confidence": 0.95,
        "bbox": [[120, 45], [180, 45], [180, 70], [120, 70]],
        "center": [150, 57],
        "area": 1500.0,
        "engine": "PaddleOCR",
        "zone": "top-left"
      }
    ]
  },
  "tests": [
    {
      "path": "/path/to/test.jpg",
      "detections": [...],
      "comparison": {
        "accuracy": 95.2,
        "matches": [...],
        "missing": [...],
        "location_shifts": [...]
      }
    }
  ]
}
```

### 2. CSV Export (Zone Statistics)
```csv
Image,top-left,top-center,top-right,middle-left,center,...
test1.jpg,5,3,2,4,8,...
test2.jpg,5,3,1,4,7,...
```

### 3. TXT Export (Report)
```
SPATIAL LABEL INSPECTION REPORT
================================================================================
Generated: 2025-11-07 10:30:00

Reference: correct_label.jpg
Texts detected: 42

TEST #1: test_label_001.jpg
  Accuracy: 95.2%
  Matches: 40
  Missing: 2
  Location shifts: 3
  
  LOCATION SHIFTS:
  • "Exp. Date" moved from (100, 400) to (145, 450) [67.8px]
    Zone: bottom-left → bottom-center
```

## Performance Considerations

### Processing Time
```
Single Image (1000×1500px):
- PaddleOCR: 1-2 seconds
- EasyOCR: 2-3 seconds
- Tesseract: 0.5-1 second
Total per image: 3-6 seconds

Batch processing: 3-6 seconds × num_images
```

### Memory Usage
```
- Reference image: ~5 MB (typical)
- Test images: ~5 MB each
- Detections: ~1 KB per text
- GUI: ~50 MB baseline
Total: ~100 MB for typical session
```

### Optimization Tips
1. Process one image at a time for large batches
2. Close unused tabs to free memory
3. Use confidence threshold to filter noisy detections
4. Export and clear history for long sessions

## Error Handling

### Common Issues

**1. OCR Engine Failure**
```python
try:
    result = ocr_engine.ocr(image)
except Exception as e:
    print(f"OCR failed: {e}")
    return []  # Empty detection list
```

**2. Image Loading Failure**
```python
image = cv2.imread(path)
if image is None:
    messagebox.showerror("Error", "Could not load image")
    return
```

**3. Zone Calculation Edge Cases**
```python
# Ensure coordinates are within bounds
grid_x = min(int(x / cell_w), grid_size - 1)
grid_y = min(int(y / cell_h), grid_size - 1)
```

## System Requirements

### Minimum
- Python 3.8+
- 4 GB RAM
- 1 GB free disk space
- CPU: Dual-core 2.0 GHz

### Recommended
- Python 3.10+
- 8 GB RAM
- 2 GB free disk space
- CPU: Quad-core 2.5 GHz+
- GPU: Optional (for faster OCR)

## Future Enhancements

1. **Real-time Processing**: Camera feed integration
2. **ML-based Shift Prediction**: Predict expected shifts
3. **Multi-language Support**: OCR for non-English labels
4. **Cloud Storage**: Export to cloud services
5. **API Integration**: RESTful API for automation
6. **Template Matching**: Pre-defined label templates
7. **Batch Reports**: PDF reports for multiple labels
8. **Alert System**: Automated notifications for failures

---

*This architecture document provides complete technical details for developers and advanced users of the Spatial Label Inspector system.*
