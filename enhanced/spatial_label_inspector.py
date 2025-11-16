"""
Spatial Label Inspector - Advanced system with location tracking
Uses state-of-the-art OCR with bounding box tracking and spatial analysis
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext, Canvas
import cv2
import numpy as np
from PIL import Image, ImageTk, ImageDraw, ImageFont
import threading
import time
from paddleocr import PaddleOCR
import easyocr
import pytesseract
import json
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List, Dict, Tuple, Optional
import pandas as pd
from pathlib import Path


@dataclass
class TextDetection:
    """Data class for text detection with spatial information"""
    text: str
    confidence: float
    bbox: List[List[int]]  # Bounding box coordinates [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
    center: Tuple[int, int]  # Center point (x, y)
    area: float  # Bounding box area
    engine: str  # OCR engine used
    zone: str  # Image zone (top-left, top-right, etc.)
    
    def to_dict(self):
        return asdict(self)


class SpatialOCREngine:
    """Advanced OCR engine with spatial tracking"""
    
    def __init__(self):
        self.paddle_ocr = None
        self.easy_reader = None
        self.tesseract_available = False
        self.initialize_engines()
    
    def initialize_engines(self):
        """Initialize OCR engines"""
        print("Initializing OCR engines with spatial tracking...")
        
        try:
            self.paddle_ocr = PaddleOCR(use_angle_cls=True, lang='en', 
                                       use_gpu=False, show_log=False)
            print("✓ PaddleOCR initialized")
        except Exception as e:
            print(f"✗ PaddleOCR failed: {e}")
        
        try:
            self.easy_reader = easyocr.Reader(['en'], gpu=False)
            print("✓ EasyOCR initialized")
        except Exception as e:
            print(f"✗ EasyOCR failed: {e}")
        
        try:
            pytesseract.get_tesseract_version()
            self.tesseract_available = True
            print("✓ Tesseract available")
        except:
            self.tesseract_available = False
    
    def calculate_bbox_center(self, bbox):
        """Calculate center point of bounding box"""
        if len(bbox) == 4:  # 4 corner points
            x_coords = [p[0] for p in bbox]
            y_coords = [p[1] for p in bbox]
            center_x = int(sum(x_coords) / 4)
            center_y = int(sum(y_coords) / 4)
        else:  # Assume [x, y, w, h] format
            center_x = int(bbox[0] + bbox[2] / 2)
            center_y = int(bbox[1] + bbox[3] / 2)
        
        return (center_x, center_y)
    
    def calculate_bbox_area(self, bbox):
        """Calculate area of bounding box"""
        if len(bbox) == 4:  # 4 corner points
            x_coords = [p[0] for p in bbox]
            y_coords = [p[1] for p in bbox]
            width = max(x_coords) - min(x_coords)
            height = max(y_coords) - min(y_coords)
            return width * height
        else:  # [x, y, w, h] format
            return bbox[2] * bbox[3]
    
    def determine_zone(self, center, image_shape):
        """Determine which zone of the image the text is in"""
        h, w = image_shape[:2]
        x, y = center
        
        # Divide image into 9 zones (3x3 grid)
        col = "left" if x < w/3 else "center" if x < 2*w/3 else "right"
        row = "top" if y < h/3 else "middle" if y < 2*h/3 else "bottom"
        
        if row == "middle" and col == "center":
            return "center"
        return f"{row}-{col}"
    
    def extract_with_paddleocr(self, image) -> List[TextDetection]:
        """Extract text with PaddleOCR including spatial info"""
        if not self.paddle_ocr:
            return []
        
        try:
            result = self.paddle_ocr.ocr(image, cls=True)
            detections = []
            
            if result and result[0]:
                for line in result[0]:
                    bbox = line[0]
                    text = line[1][0].strip()
                    confidence = float(line[1][1])
                    
                    center = self.calculate_bbox_center(bbox)
                    area = self.calculate_bbox_area(bbox)
                    zone = self.determine_zone(center, image.shape)
                    
                    detection = TextDetection(
                        text=text,
                        confidence=confidence,
                        bbox=bbox,
                        center=center,
                        area=area,
                        engine='PaddleOCR',
                        zone=zone
                    )
                    detections.append(detection)
            
            return detections
        except Exception as e:
            print(f"PaddleOCR error: {e}")
            return []
    
    def extract_with_easyocr(self, image) -> List[TextDetection]:
        """Extract text with EasyOCR including spatial info"""
        if not self.easy_reader:
            return []
        
        try:
            result = self.easy_reader.readtext(image)
            detections = []
            
            for detection in result:
                bbox = detection[0]
                text = detection[1].strip()
                confidence = float(detection[2])
                
                center = self.calculate_bbox_center(bbox)
                area = self.calculate_bbox_area(bbox)
                zone = self.determine_zone(center, image.shape)
                
                detection_obj = TextDetection(
                    text=text,
                    confidence=confidence,
                    bbox=bbox,
                    center=center,
                    area=area,
                    engine='EasyOCR',
                    zone=zone
                )
                detections.append(detection_obj)
            
            return detections
        except Exception as e:
            print(f"EasyOCR error: {e}")
            return []
    
    def extract_with_tesseract(self, image) -> List[TextDetection]:
        """Extract text with Tesseract including spatial info"""
        if not self.tesseract_available:
            return []
        
        try:
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            detections = []
            
            for i in range(len(data['text'])):
                text = data['text'][i].strip()
                if not text or data['conf'][i] == '-1':
                    continue
                
                conf = float(data['conf'][i]) / 100.0
                x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                
                bbox = [[x, y], [x+w, y], [x+w, y+h], [x, y+h]]
                center = (x + w//2, y + h//2)
                area = w * h
                zone = self.determine_zone(center, image.shape)
                
                detection = TextDetection(
                    text=text,
                    confidence=conf,
                    bbox=bbox,
                    center=center,
                    area=area,
                    engine='Tesseract',
                    zone=zone
                )
                detections.append(detection)
            
            return detections
        except Exception as e:
            print(f"Tesseract error: {e}")
            return []
    
    def extract_all(self, image, min_confidence=0.3) -> List[TextDetection]:
        """Extract text from all engines with spatial tracking"""
        all_detections = []
        
        # Extract from all engines
        paddle_detections = self.extract_with_paddleocr(image)
        easy_detections = self.extract_with_easyocr(image)
        tess_detections = self.extract_with_tesseract(image)
        
        all_detections.extend(paddle_detections)
        all_detections.extend(easy_detections)
        all_detections.extend(tess_detections)
        
        # Filter by confidence
        filtered = [d for d in all_detections if d.confidence >= min_confidence]
        
        # Sort by position (top to bottom, left to right)
        filtered.sort(key=lambda d: (d.center[1], d.center[0]))
        
        return filtered


class SpatialLabelInspector:
    """Main application with spatial tracking and visualization"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Spatial Label Inspector - Location Tracking System")
        self.root.geometry("1800x950")
        
        # Initialize OCR engine
        self.ocr_engine = SpatialOCREngine()
        
        # Data storage
        self.reference_image = None
        self.reference_detections: List[TextDetection] = []
        self.reference_path = None
        
        self.test_images = []
        self.current_test_index = -1
        
        self.comparison_history = []
        
        # Settings
        self.min_confidence = tk.DoubleVar(value=0.3)
        self.show_bboxes = tk.BooleanVar(value=True)
        self.show_centers = tk.BooleanVar(value=True)
        self.show_zones = tk.BooleanVar(value=False)
        
        # Colors for visualization
        self.bbox_colors = {
            'PaddleOCR': '#FF6B6B',  # Red
            'EasyOCR': '#4ECDC4',    # Cyan
            'Tesseract': '#45B7D1'   # Blue
        }
        
        self.setup_gui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_gui(self):
        """Setup main GUI"""
        # Create notebook
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Tabs
        self.setup_comparison_tab()
        self.setup_spatial_analysis_tab()
        self.setup_location_map_tab()
        self.setup_settings_tab()
    
    def setup_comparison_tab(self):
        """Setup main comparison tab with spatial visualization"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="📍 Spatial Comparison")
        
        # Top controls
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(control_frame, text="📁 Load Reference", 
                  command=self.load_reference).pack(side="left", padx=2)
        ttk.Button(control_frame, text="📁 Load Test Image(s)", 
                  command=self.load_test_images).pack(side="left", padx=2)
        ttk.Button(control_frame, text="🔍 Extract & Compare", 
                  command=self.extract_and_compare).pack(side="left", padx=2)
        
        ttk.Separator(control_frame, orient="vertical").pack(side="left", padx=10, fill="y")
        
        ttk.Button(control_frame, text="⬅️ Previous", 
                  command=self.previous_test).pack(side="left", padx=2)
        ttk.Button(control_frame, text="➡️ Next", 
                  command=self.next_test).pack(side="left", padx=2)
        
        ttk.Separator(control_frame, orient="vertical").pack(side="left", padx=10, fill="y")
        
        ttk.Button(control_frame, text="💾 Export Report", 
                  command=self.export_report).pack(side="left", padx=2)
        ttk.Button(control_frame, text="📊 Export Spatial Data", 
                  command=self.export_spatial_data).pack(side="left", padx=2)
        
        # Main content area
        content_frame = ttk.Frame(tab)
        content_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Left: Reference with annotations
        ref_frame = ttk.LabelFrame(content_frame, text="📌 Reference Label (with locations)")
        ref_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        # Canvas for reference image with annotations
        self.ref_canvas = Canvas(ref_frame, bg="#f0f0f0", width=500, height=600)
        self.ref_canvas.pack(fill="both", expand=True, padx=5, pady=5)
        
        ref_stats = ttk.Frame(ref_frame)
        ref_stats.pack(fill="x", padx=5, pady=5)
        self.ref_stats_var = tk.StringVar(value="No reference loaded")
        ttk.Label(ref_stats, textvariable=self.ref_stats_var, font=("Arial", 9)).pack()
        
        # Middle: Test with annotations
        test_frame = ttk.LabelFrame(content_frame, text="🔬 Test Label (with locations)")
        test_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.test_canvas = Canvas(test_frame, bg="#f0f0f0", width=500, height=600)
        self.test_canvas.pack(fill="both", expand=True, padx=5, pady=5)
        
        test_stats = ttk.Frame(test_frame)
        test_stats.pack(fill="x", padx=5, pady=5)
        self.test_stats_var = tk.StringVar(value="No test loaded")
        ttk.Label(test_stats, textvariable=self.test_stats_var, font=("Arial", 9)).pack()
        
        # Right: Spatial comparison results
        results_frame = ttk.LabelFrame(content_frame, text="📊 Spatial Analysis Results")
        results_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, font=("Consolas", 9), 
                                                      wrap=tk.WORD)
        self.results_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Configure text tags
        self.configure_text_tags()
    
    def setup_spatial_analysis_tab(self):
        """Setup spatial analysis tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="🗺️ Zone Analysis")
        
        ttk.Label(tab, text="Zone-based Text Distribution Analysis", 
                 font=("Arial", 14, "bold")).pack(pady=10)
        
        # Analysis display
        analysis_frame = ttk.Frame(tab)
        analysis_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Zone heatmap canvas
        heatmap_frame = ttk.LabelFrame(analysis_frame, text="📊 Zone Distribution Heatmap")
        heatmap_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.heatmap_canvas = Canvas(heatmap_frame, bg="white", width=600, height=600)
        self.heatmap_canvas.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Zone details
        details_frame = ttk.LabelFrame(analysis_frame, text="📝 Zone-by-Zone Details")
        details_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.zone_details_text = scrolledtext.ScrolledText(details_frame, font=("Consolas", 9))
        self.zone_details_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Control buttons
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(btn_frame, text="🔄 Update Analysis", 
                  command=self.update_spatial_analysis).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="💾 Export Zone Data", 
                  command=self.export_zone_data).pack(side="left", padx=5)
    
    def setup_location_map_tab(self):
        """Setup location map visualization tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="🎯 Location Map")
        
        ttk.Label(tab, text="Interactive Text Location Map", 
                 font=("Arial", 14, "bold")).pack(pady=10)
        
        # Map canvas
        map_frame = ttk.LabelFrame(tab, text="📍 Text Position Map")
        map_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.location_canvas = Canvas(map_frame, bg="white")
        self.location_canvas.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Legend and controls
        legend_frame = ttk.Frame(tab)
        legend_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(legend_frame, text="Legend: ", font=("Arial", 10, "bold")).pack(side="left")
        ttk.Label(legend_frame, text="● Reference", foreground="blue").pack(side="left", padx=5)
        ttk.Label(legend_frame, text="● Test", foreground="red").pack(side="left", padx=5)
        ttk.Label(legend_frame, text="● Matched", foreground="green").pack(side="left", padx=5)
        ttk.Label(legend_frame, text="● Missing", foreground="orange").pack(side="left", padx=5)
        
        ttk.Button(legend_frame, text="🔄 Update Map", 
                  command=self.update_location_map).pack(side="right", padx=5)
    
    def setup_settings_tab(self):
        """Setup settings tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="⚙️ Settings")
        
        # Visualization settings
        viz_frame = ttk.LabelFrame(tab, text="Visualization Options")
        viz_frame.pack(fill="x", padx=20, pady=10)
        
        ttk.Checkbutton(viz_frame, text="Show Bounding Boxes", 
                       variable=self.show_bboxes, 
                       command=self.update_visualizations).pack(anchor="w", padx=10, pady=5)
        
        ttk.Checkbutton(viz_frame, text="Show Center Points", 
                       variable=self.show_centers,
                       command=self.update_visualizations).pack(anchor="w", padx=10, pady=5)
        
        ttk.Checkbutton(viz_frame, text="Show Zone Grid", 
                       variable=self.show_zones,
                       command=self.update_visualizations).pack(anchor="w", padx=10, pady=5)
        
        # Confidence threshold
        conf_frame = ttk.Frame(viz_frame)
        conf_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(conf_frame, text="Confidence Threshold:").pack(side="left")
        ttk.Scale(conf_frame, from_=0.1, to=0.9, variable=self.min_confidence, 
                 orient="horizontal", length=200).pack(side="left", padx=10)
        
        self.conf_label = ttk.Label(conf_frame, text="0.3")
        self.conf_label.pack(side="left")
        self.min_confidence.trace("w", self.update_conf_label)
        
        # Export settings
        export_frame = ttk.LabelFrame(tab, text="Export Options")
        export_frame.pack(fill="x", padx=20, pady=10)
        
        ttk.Button(export_frame, text="📊 Export All Spatial Data (JSON)", 
                  command=self.export_full_spatial_json).pack(anchor="w", padx=10, pady=5)
        ttk.Button(export_frame, text="📈 Export Zone Statistics (CSV)", 
                  command=self.export_zone_statistics).pack(anchor="w", padx=10, pady=5)
        ttk.Button(export_frame, text="🖼️ Export Annotated Images", 
                  command=self.export_annotated_images).pack(anchor="w", padx=10, pady=5)
        
        # System info
        info_frame = ttk.LabelFrame(tab, text="System Information")
        info_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        info_text = scrolledtext.ScrolledText(info_frame, height=15, font=("Consolas", 9))
        info_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        info_text.insert(tk.END, self.get_system_info())
        info_text.config(state="disabled")
    
    def get_system_info(self):
        """Get system information"""
        info = []
        info.append("SPATIAL LABEL INSPECTOR")
        info.append("=" * 60)
        info.append("Advanced OCR with Location Tracking\n")
        
        info.append("OCR ENGINES:")
        info.append(f"  PaddleOCR: {'✓' if self.ocr_engine.paddle_ocr else '✗'}")
        info.append(f"  EasyOCR: {'✓' if self.ocr_engine.easy_reader else '✗'}")
        info.append(f"  Tesseract: {'✓' if self.ocr_engine.tesseract_available else '✗'}\n")
        
        info.append("FEATURES:")
        info.append("  • Bounding box detection and tracking")
        info.append("  • Center point calculation")
        info.append("  • Zone-based spatial analysis (9 zones)")
        info.append("  • Location-based comparison")
        info.append("  • Interactive visualization")
        info.append("  • Spatial data export (JSON, CSV)")
        info.append("  • Annotated image export")
        
        return "\n".join(info)
    
    def configure_text_tags(self):
        """Configure text tags"""
        self.results_text.tag_configure("header", foreground="#0D47A1", font=("Consolas", 11, "bold"))
        self.results_text.tag_configure("subheader", foreground="#1565C0", font=("Consolas", 10, "bold"))
        self.results_text.tag_configure("excellent", foreground="#1B5E20", font=("Consolas", 9, "bold"))
        self.results_text.tag_configure("good", foreground="#2E7D32", font=("Consolas", 9))
        self.results_text.tag_configure("warning", foreground="#E65100", font=("Consolas", 9, "bold"))
        self.results_text.tag_configure("error", foreground="#B71C1C", font=("Consolas", 9, "bold"))
        self.results_text.tag_configure("location", foreground="#4A148C", font=("Consolas", 9, "italic"))
    
    def load_reference(self):
        """Load reference image"""
        file_path = filedialog.askopenfilename(
            title="Select Reference Label Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff"), ("All files", "*.*")]
        )
        
        if file_path:
            self.reference_image = cv2.imread(file_path)
            self.reference_path = file_path
            
            if self.reference_image is None:
                messagebox.showerror("Error", "Could not load image")
                return
            
            self.reference_detections = []
            self.display_image_on_canvas(self.reference_image, self.ref_canvas)
            self.ref_stats_var.set(f"Loaded: {Path(file_path).name} | Size: {self.reference_image.shape[1]}x{self.reference_image.shape[0]}")
            
            # Auto-extract
            self.extract_reference()
    
    def extract_reference(self):
        """Extract text from reference with spatial tracking"""
        if self.reference_image is None:
            return
        
        self.ref_stats_var.set("Extracting text...")
        
        def extract_thread():
            detections = self.ocr_engine.extract_all(self.reference_image, self.min_confidence.get())
            self.reference_detections = detections
            self.root.after(0, self.display_reference_results)
        
        threading.Thread(target=extract_thread, daemon=True).start()
    
    def display_reference_results(self):
        """Display reference extraction results"""
        # Draw annotations on canvas
        self.draw_annotations(self.reference_image, self.reference_detections, self.ref_canvas)
        
        # Update stats
        self.ref_stats_var.set(
            f"Detected: {len(self.reference_detections)} texts | "
            f"Zones: {len(set(d.zone for d in self.reference_detections))}"
        )
    
    def load_test_images(self):
        """Load test images"""
        file_paths = filedialog.askopenfilenames(
            title="Select Test Label Image(s)",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff"), ("All files", "*.*")]
        )
        
        if file_paths:
            for path in file_paths:
                image = cv2.imread(path)
                if image is not None:
                    self.test_images.append({
                        'path': path,
                        'image': image,
                        'detections': [],
                        'comparison': None
                    })
            
            if self.test_images:
                self.current_test_index = len(self.test_images) - 1
                self.display_current_test()
                messagebox.showinfo("Success", f"Loaded {len(file_paths)} test image(s)")
    
    def display_current_test(self):
        """Display current test image"""
        if 0 <= self.current_test_index < len(self.test_images):
            test_data = self.test_images[self.current_test_index]
            self.display_image_on_canvas(test_data['image'], self.test_canvas)
            
            filename = Path(test_data['path']).name
            self.test_stats_var.set(f"{filename} | Image {self.current_test_index + 1}/{len(self.test_images)}")
    
    def extract_and_compare(self):
        """Extract text from test and compare with spatial analysis"""
        if self.current_test_index < 0 or not self.reference_detections:
            messagebox.showwarning("Warning", "Load and extract reference first")
            return
        
        test_data = self.test_images[self.current_test_index]
        self.test_stats_var.set("Processing...")
        
        def process_thread():
            # Extract from test
            detections = self.ocr_engine.extract_all(test_data['image'], self.min_confidence.get())
            test_data['detections'] = detections
            
            # Spatial comparison
            comparison = self.perform_spatial_comparison(self.reference_detections, detections)
            test_data['comparison'] = comparison
            
            self.root.after(0, lambda: self.display_comparison_results(comparison, detections))
        
        threading.Thread(target=process_thread, daemon=True).start()
    
    def perform_spatial_comparison(self, ref_detections, test_detections):
        """Perform spatial-aware comparison"""
        from difflib import SequenceMatcher
        
        comparison = {
            'total_ref': len(ref_detections),
            'total_test': len(test_detections),
            'matches': [],
            'missing': [],
            'extra': [],
            'location_shifts': [],
            'zone_mismatches': []
        }
        
        ref_texts = {d.text.lower(): d for d in ref_detections}
        test_texts = {d.text.lower(): d for d in test_detections}
        
        # Find matches and location shifts
        for ref_text, ref_det in ref_texts.items():
            if ref_text in test_texts:
                test_det = test_texts[ref_text]
                
                # Calculate location shift
                dx = test_det.center[0] - ref_det.center[0]
                dy = test_det.center[1] - ref_det.center[1]
                distance = np.sqrt(dx**2 + dy**2)
                
                match = {
                    'text': ref_det.text,
                    'ref_location': ref_det.center,
                    'test_location': test_det.center,
                    'shift_distance': distance,
                    'shift_vector': (dx, dy),
                    'ref_zone': ref_det.zone,
                    'test_zone': test_det.zone,
                    'zone_match': ref_det.zone == test_det.zone
                }
                comparison['matches'].append(match)
                
                if distance > 50:  # Significant shift (>50 pixels)
                    comparison['location_shifts'].append(match)
                
                if not match['zone_match']:
                    comparison['zone_mismatches'].append(match)
            else:
                # Check for similar texts
                best_match = None
                best_score = 0
                
                for test_text, test_det in test_texts.items():
                    score = SequenceMatcher(None, ref_text, test_text).ratio()
                    if score > best_score and score >= 0.85:
                        best_score = score
                        best_match = test_det
                
                missing_info = {
                    'text': ref_det.text,
                    'location': ref_det.center,
                    'zone': ref_det.zone,
                    'similar_text': best_match.text if best_match else None,
                    'similarity': best_score if best_match else 0
                }
                comparison['missing'].append(missing_info)
        
        # Find extra texts in test
        for test_text, test_det in test_texts.items():
            if test_text not in ref_texts:
                extra_info = {
                    'text': test_det.text,
                    'location': test_det.center,
                    'zone': test_det.zone
                }
                comparison['extra'].append(extra_info)
        
        # Calculate accuracy
        total = len(ref_texts)
        matched = len(comparison['matches'])
        comparison['accuracy'] = (matched / total * 100) if total > 0 else 0
        
        return comparison
    
    def display_comparison_results(self, comparison, test_detections):
        """Display spatial comparison results"""
        # Draw annotations
        test_data = self.test_images[self.current_test_index]
        self.draw_annotations(test_data['image'], test_detections, self.test_canvas)
        
        # Update stats
        self.test_stats_var.set(
            f"Detected: {len(test_detections)} texts | "
            f"Accuracy: {comparison['accuracy']:.1f}%"
        )
        
        # Display detailed results
        self.results_text.delete(1.0, tk.END)
        
        self.results_text.insert(tk.END, "📊 SPATIAL COMPARISON ANALYSIS\n", "header")
        self.results_text.insert(tk.END, "=" * 60 + "\n\n")
        
        # Overall accuracy
        accuracy = comparison['accuracy']
        if accuracy >= 90:
            tag = "excellent"
            status = "🟢 EXCELLENT"
        elif accuracy >= 75:
            tag = "good"
            status = "🟡 GOOD"
        else:
            tag = "warning"
            status = "🟠 NEEDS REVIEW"
        
        self.results_text.insert(tk.END, f"ACCURACY: {accuracy:.1f}%\n", tag)
        self.results_text.insert(tk.END, f"STATUS: {status}\n\n", tag)
        
        # Summary
        self.results_text.insert(tk.END, "SUMMARY:\n", "subheader")
        self.results_text.insert(tk.END, f"  Reference texts: {comparison['total_ref']}\n")
        self.results_text.insert(tk.END, f"  Test texts: {comparison['total_test']}\n")
        self.results_text.insert(tk.END, f"  Matches: {len(comparison['matches'])}\n", "excellent")
        self.results_text.insert(tk.END, f"  Missing: {len(comparison['missing'])}\n", "error")
        self.results_text.insert(tk.END, f"  Extra: {len(comparison['extra'])}\n", "warning")
        self.results_text.insert(tk.END, f"  Location shifts: {len(comparison['location_shifts'])}\n", "warning")
        self.results_text.insert(tk.END, f"  Zone mismatches: {len(comparison['zone_mismatches'])}\n", "warning")
        self.results_text.insert(tk.END, "\n")
        
        # Location shifts
        if comparison['location_shifts']:
            self.results_text.insert(tk.END, "⚠️  SIGNIFICANT LOCATION SHIFTS:\n", "subheader")
            for shift in comparison['location_shifts'][:10]:
                self.results_text.insert(tk.END, f"  • '{shift['text']}'\n")
                self.results_text.insert(tk.END, 
                    f"    Ref: {shift['ref_location']} ({shift['ref_zone']}) → "
                    f"Test: {shift['test_location']} ({shift['test_zone']})\n", "location")
                self.results_text.insert(tk.END, 
                    f"    Shift: {shift['shift_distance']:.1f} pixels "
                    f"({shift['shift_vector'][0]:+.0f}, {shift['shift_vector'][1]:+.0f})\n", "warning")
            self.results_text.insert(tk.END, "\n")
        
        # Missing texts with locations
        if comparison['missing']:
            self.results_text.insert(tk.END, "✗ MISSING TEXTS (with locations):\n", "subheader")
            for missing in comparison['missing'][:10]:
                self.results_text.insert(tk.END, f"  • '{missing['text']}'\n", "error")
                self.results_text.insert(tk.END, 
                    f"    Expected at: {missing['location']} (Zone: {missing['zone']})\n", "location")
                if missing['similar_text']:
                    self.results_text.insert(tk.END, 
                        f"    Similar: '{missing['similar_text']}' ({missing['similarity']:.0%})\n", "warning")
            self.results_text.insert(tk.END, "\n")
        
        # Update other visualizations
        self.update_spatial_analysis()
        self.update_location_map()
    
    def display_image_on_canvas(self, cv_image, canvas):
        """Display OpenCV image on canvas"""
        image_rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        image_pil = Image.fromarray(image_rgb)
        
        # Resize to fit canvas
        canvas_width = canvas.winfo_width() or 500
        canvas_height = canvas.winfo_height() or 600
        
        image_pil.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS)
        
        photo = ImageTk.PhotoImage(image_pil)
        canvas.delete("all")
        canvas.create_image(canvas_width//2, canvas_height//2, image=photo)
        canvas.image = photo  # Keep reference
    
    def draw_annotations(self, cv_image, detections, canvas):
        """Draw bounding boxes and annotations on canvas"""
        image_rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        image_pil = Image.fromarray(image_rgb)
        draw = ImageDraw.Draw(image_pil, 'RGBA')
        
        # Draw zone grid if enabled
        if self.show_zones.get():
            h, w = image_rgb.shape[:2]
            # Vertical lines
            draw.line([(w//3, 0), (w//3, h)], fill=(200, 200, 200, 128), width=2)
            draw.line([(2*w//3, 0), (2*w//3, h)], fill=(200, 200, 200, 128), width=2)
            # Horizontal lines
            draw.line([(0, h//3), (w, h//3)], fill=(200, 200, 200, 128), width=2)
            draw.line([(0, 2*h//3), (w, 2*h//3)], fill=(200, 200, 200, 128), width=2)
        
        # Draw detections
        for detection in detections:
            if self.show_bboxes.get():
                # Get color for engine
                color_hex = self.bbox_colors.get(detection.engine, '#888888')
                color_rgb = tuple(int(color_hex[i:i+2], 16) for i in (1, 3, 5))
                color = color_rgb + (128,)  # Add alpha
                
                # Draw bounding box
                bbox = detection.bbox
                if len(bbox) == 4:
                    points = [(p[0], p[1]) for p in bbox]
                    points.append(points[0])  # Close the box
                    draw.line(points, fill=color, width=3)
            
            if self.show_centers.get():
                # Draw center point
                cx, cy = detection.center
                r = 5
                draw.ellipse([(cx-r, cy-r), (cx+r, cy+r)], fill=(255, 0, 0, 200))
        
        # Resize to fit canvas
        canvas_width = canvas.winfo_width() or 500
        canvas_height = canvas.winfo_height() or 600
        image_pil.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS)
        
        photo = ImageTk.PhotoImage(image_pil)
        canvas.delete("all")
        canvas.create_image(canvas_width//2, canvas_height//2, image=photo)
        canvas.image = photo
    
    def update_visualizations(self):
        """Update all visualizations"""
        if self.reference_detections:
            self.draw_annotations(self.reference_image, self.reference_detections, self.ref_canvas)
        
        if (self.current_test_index >= 0 and 
            self.test_images[self.current_test_index]['detections']):
            test_data = self.test_images[self.current_test_index]
            self.draw_annotations(test_data['image'], test_data['detections'], self.test_canvas)
    
    def update_spatial_analysis(self):
        """Update zone-based spatial analysis"""
        if not self.reference_detections:
            return
        
        # Analyze zones
        zone_counts_ref = {}
        zone_counts_test = {}
        
        for det in self.reference_detections:
            zone_counts_ref[det.zone] = zone_counts_ref.get(det.zone, 0) + 1
        
        if (self.current_test_index >= 0 and 
            self.test_images[self.current_test_index]['detections']):
            for det in self.test_images[self.current_test_index]['detections']:
                zone_counts_test[det.zone] = zone_counts_test.get(det.zone, 0) + 1
        
        # Draw heatmap
        self.draw_zone_heatmap(zone_counts_ref, zone_counts_test)
        
        # Display zone details
        self.display_zone_details(zone_counts_ref, zone_counts_test)
    
    def draw_zone_heatmap(self, ref_counts, test_counts):
        """Draw zone distribution heatmap"""
        canvas = self.heatmap_canvas
        canvas.delete("all")
        
        width = canvas.winfo_width() or 600
        height = canvas.winfo_height() or 600
        
        cell_w = width // 3
        cell_h = height // 3
        
        zones = [
            ['top-left', 'top-center', 'top-right'],
            ['middle-left', 'center', 'middle-right'],
            ['bottom-left', 'bottom-center', 'bottom-right']
        ]
        
        max_count = max(list(ref_counts.values()) + list(test_counts.values()) + [1])
        
        for row in range(3):
            for col in range(3):
                zone = zones[row][col]
                ref_count = ref_counts.get(zone, 0)
                test_count = test_counts.get(zone, 0)
                
                x1 = col * cell_w
                y1 = row * cell_h
                x2 = x1 + cell_w
                y2 = y1 + cell_h
                
                # Color based on reference count
                intensity = int((ref_count / max_count) * 200) + 55
                color = f'#{intensity:02x}{intensity:02x}ff'
                
                canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black", width=2)
                
                # Draw text
                cx = (x1 + x2) // 2
                cy = (y1 + y2) // 2
                
                canvas.create_text(cx, cy - 20, text=zone, font=("Arial", 9, "bold"))
                canvas.create_text(cx, cy, text=f"Ref: {ref_count}", font=("Arial", 10))
                canvas.create_text(cx, cy + 20, text=f"Test: {test_count}", 
                                 font=("Arial", 10), fill="darkblue")
    
    def display_zone_details(self, ref_counts, test_counts):
        """Display zone-by-zone details"""
        self.zone_details_text.delete(1.0, tk.END)
        
        self.zone_details_text.insert(tk.END, "ZONE-BY-ZONE ANALYSIS\n", ("bold",))
        self.zone_details_text.insert(tk.END, "=" * 60 + "\n\n")
        
        all_zones = sorted(set(list(ref_counts.keys()) + list(test_counts.keys())))
        
        for zone in all_zones:
            ref = ref_counts.get(zone, 0)
            test = test_counts.get(zone, 0)
            diff = test - ref
            
            self.zone_details_text.insert(tk.END, f"{zone.upper()}:\n")
            self.zone_details_text.insert(tk.END, f"  Reference: {ref} texts\n")
            self.zone_details_text.insert(tk.END, f"  Test: {test} texts\n")
            self.zone_details_text.insert(tk.END, f"  Difference: {diff:+d}\n")
            self.zone_details_text.insert(tk.END, "\n")
    
    def update_location_map(self):
        """Update interactive location map"""
        canvas = self.location_canvas
        canvas.delete("all")
        
        if not self.reference_detections:
            return
        
        width = canvas.winfo_width() or 800
        height = canvas.winfo_height() or 600
        
        # Get image dimensions
        img_h, img_w = self.reference_image.shape[:2]
        scale_x = width / img_w
        scale_y = height / img_h
        scale = min(scale_x, scale_y) * 0.9
        
        # Draw reference points (blue)
        for det in self.reference_detections:
            x = det.center[0] * scale + (width - img_w * scale) / 2
            y = det.center[1] * scale + (height - img_h * scale) / 2
            r = 6
            canvas.create_oval(x-r, y-r, x+r, y+r, fill="blue", outline="darkblue")
            canvas.create_text(x, y-15, text=det.text[:10], font=("Arial", 7))
        
        # Draw test points if available (red)
        if (self.current_test_index >= 0 and 
            self.test_images[self.current_test_index]['detections']):
            for det in self.test_images[self.current_test_index]['detections']:
                x = det.center[0] * scale + (width - img_w * scale) / 2
                y = det.center[1] * scale + (height - img_h * scale) / 2
                r = 6
                canvas.create_oval(x-r, y-r, x+r, y+r, fill="red", outline="darkred")
    
    def previous_test(self):
        """Show previous test image"""
        if self.test_images and self.current_test_index > 0:
            self.current_test_index -= 1
            self.display_current_test()
            
            test_data = self.test_images[self.current_test_index]
            if test_data['detections'] and test_data['comparison']:
                self.display_comparison_results(test_data['comparison'], test_data['detections'])
    
    def next_test(self):
        """Show next test image"""
        if self.test_images and self.current_test_index < len(self.test_images) - 1:
            self.current_test_index += 1
            self.display_current_test()
            
            test_data = self.test_images[self.current_test_index]
            if test_data['detections'] and test_data['comparison']:
                self.display_comparison_results(test_data['comparison'], test_data['detections'])
    
    def update_conf_label(self, *args):
        """Update confidence label"""
        self.conf_label.config(text=f"{self.min_confidence.get():.1f}")
    
    def export_report(self):
        """Export comprehensive report"""
        if not self.test_images:
            messagebox.showwarning("Warning", "No test data to export")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Export Report",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("SPATIAL LABEL INSPECTION REPORT\n")
                f.write("=" * 80 + "\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                f.write(f"Reference: {self.reference_path}\n")
                f.write(f"Texts detected: {len(self.reference_detections)}\n\n")
                
                for i, test_data in enumerate(self.test_images, 1):
                    if test_data['comparison']:
                        comp = test_data['comparison']
                        f.write(f"TEST #{i}: {Path(test_data['path']).name}\n")
                        f.write(f"  Accuracy: {comp['accuracy']:.1f}%\n")
                        f.write(f"  Matches: {len(comp['matches'])}\n")
                        f.write(f"  Missing: {len(comp['missing'])}\n")
                        f.write(f"  Location shifts: {len(comp['location_shifts'])}\n\n")
            
            messagebox.showinfo("Success", f"Report exported to:\n{file_path}")
    
    def export_spatial_data(self):
        """Export spatial data to JSON"""
        if not self.reference_detections:
            messagebox.showwarning("Warning", "No data to export")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Export Spatial Data",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            data = {
                'reference': {
                    'path': self.reference_path,
                    'detections': [d.to_dict() for d in self.reference_detections]
                },
                'tests': []
            }
            
            for test_data in self.test_images:
                if test_data['detections']:
                    data['tests'].append({
                        'path': test_data['path'],
                        'detections': [d.to_dict() for d in test_data['detections']],
                        'comparison': test_data['comparison']
                    })
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            
            messagebox.showinfo("Success", f"Spatial data exported to:\n{file_path}")
    
    def export_full_spatial_json(self):
        """Export complete spatial data"""
        self.export_spatial_data()
    
    def export_zone_data(self):
        """Export zone statistics"""
        self.export_zone_statistics()
    
    def export_zone_statistics(self):
        """Export zone statistics to CSV"""
        if not self.reference_detections:
            messagebox.showwarning("Warning", "No data to export")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Export Zone Statistics",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if file_path:
            # Prepare data
            rows = []
            for test_data in self.test_images:
                if test_data['detections']:
                    zone_counts = {}
                    for det in test_data['detections']:
                        zone_counts[det.zone] = zone_counts.get(det.zone, 0) + 1
                    
                    rows.append({
                        'Image': Path(test_data['path']).name,
                        **zone_counts
                    })
            
            if rows:
                df = pd.DataFrame(rows)
                df.to_csv(file_path, index=False)
                messagebox.showinfo("Success", f"Zone statistics exported to:\n{file_path}")
    
    def export_annotated_images(self):
        """Export annotated images"""
        if not self.reference_detections:
            messagebox.showwarning("Warning", "No data to export")
            return
        
        folder_path = filedialog.askdirectory(title="Select Export Folder")
        
        if folder_path:
            # Export reference
            ref_img = self.annotate_image(self.reference_image, self.reference_detections)
            cv2.imwrite(f"{folder_path}/reference_annotated.png", ref_img)
            
            # Export tests
            for i, test_data in enumerate(self.test_images):
                if test_data['detections']:
                    test_img = self.annotate_image(test_data['image'], test_data['detections'])
                    cv2.imwrite(f"{folder_path}/test_{i+1}_annotated.png", test_img)
            
            messagebox.showinfo("Success", f"Annotated images exported to:\n{folder_path}")
    
    def annotate_image(self, cv_image, detections):
        """Create annotated image with bounding boxes"""
        img = cv_image.copy()
        
        for det in detections:
            # Draw bounding box
            bbox = np.array(det.bbox, dtype=np.int32)
            color = (0, 255, 0)  # Green
            cv2.polylines(img, [bbox], True, color, 2)
            
            # Draw center point
            cv2.circle(img, det.center, 5, (0, 0, 255), -1)
            
            # Add text label
            cv2.putText(img, f"{det.text[:15]} ({det.confidence:.2f})", 
                       (det.center[0], det.center[1] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
        
        return img
    
    def on_closing(self):
        """Handle window closing"""
        self.root.destroy()


def main():
    root = tk.Tk()
    app = SpatialLabelInspector(root)
    root.mainloop()


if __name__ == "__main__":
    main()
