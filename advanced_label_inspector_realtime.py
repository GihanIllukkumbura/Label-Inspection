"""
Advanced Label Inspection System with Real-Time Detection
- Batch image comparison (original feature)
- Real-time camera detection (new feature)
- Optimized for speed and accuracy
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import cv2
import numpy as np
from PIL import Image, ImageTk, ImageDraw, ImageFont
import threading
import time
from paddleocr import PaddleOCR
import easyocr
import pytesseract
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import seaborn as sns
import pandas as pd
from difflib import SequenceMatcher
import os
import json
from datetime import datetime
from collections import defaultdict, deque
import re
from queue import Queue


class OptimizedOCREngine:
    """Optimized OCR engine with caching and parallel processing for real-time performance"""
    
    def __init__(self):
        self.paddle_ocr = None
        self.easy_reader = None
        self.tesseract_available = False
        
        # Cache for better performance
        self.cache = {}
        self.cache_max_size = 50
        
        # Frame skip for real-time (process every Nth frame)
        self.frame_skip = 3
        self.frame_counter = 0
        
        # Performance tracking
        self.processing_times = deque(maxlen=30)
        
        self.initialize_engines()
    
    def initialize_engines(self):
        """Initialize OCR engines with optimized settings"""
        print("Initializing optimized OCR engines for real-time detection...")
        
        try:
            # PaddleOCR with optimized settings for speed
            # Note: Newer versions use different parameters
            try:
                # Try newer parameter names
                self.paddle_ocr = PaddleOCR(
                    use_textline_orientation=True,
                    lang='en',
                    det_db_thresh=0.3,
                    det_db_box_thresh=0.5,
                    rec_batch_num=6
                )
            except:
                # Fallback to older parameter names
                self.paddle_ocr = PaddleOCR(
                    use_angle_cls=True,
                    lang='en'
                )
            print("✓ PaddleOCR initialized (optimized)")
        except Exception as e:
            print(f"✗ PaddleOCR failed: {e}")
        
        try:
            # EasyOCR with GPU if available
            self.easy_reader = easyocr.Reader(['en'], gpu=False)  # Set gpu=True if available
            print("✓ EasyOCR initialized")
        except Exception as e:
            print(f"✗ EasyOCR failed: {e}")
        
        try:
            pytesseract.get_tesseract_version()
            self.tesseract_available = True
            print("✓ Tesseract available")
        except Exception as e:
            print(f"✗ Tesseract not available: {e}")
    
    def quick_preprocess(self, image):
        """Fast preprocessing for real-time detection"""
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Quick CLAHE for contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(enhanced, h=10)
        
        return denoised
    
    def preprocess_image_variants(self, image):
        """Create multiple preprocessed variants for maximum accuracy (batch mode)"""
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        variants = [("original", gray)]
        
        # Resize variants for small text
        for scale in [1.5, 2.0]:
            scaled = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
            variants.append((f"scaled_{scale}x", scaled))
        
        # Noise reduction
        denoised = cv2.fastNlMeansDenoising(gray, h=10)
        variants.append(("denoised", denoised))
        
        # Contrast enhancement
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        variants.append(("clahe", enhanced))
        
        # Binary thresholding
        _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        variants.append(("otsu", otsu))
        
        _, otsu_inv = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        variants.append(("otsu_inv", otsu_inv))
        
        # Adaptive thresholding
        adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                        cv2.THRESH_BINARY, 11, 2)
        variants.append(("adaptive", adaptive))
        
        # Morphological operations
        kernel = np.ones((2, 2), np.uint8)
        morph = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
        variants.append(("morph", morph))
        
        return variants
    
    def extract_realtime(self, frame, min_confidence=0.5):
        """Fast extraction for real-time detection (single engine, quick preprocessing)"""
        start_time = time.time()
        
        # Frame skipping for performance
        self.frame_counter += 1
        if self.frame_counter % self.frame_skip != 0:
            return []
        
        try:
            # Quick preprocessing
            processed = self.quick_preprocess(frame)
            
            # Use only PaddleOCR for speed (most accurate and fastest)
            results = []
            if self.paddle_ocr:
                # Use predict() for newer versions, ocr() for older versions
                try:
                    result = self.paddle_ocr.predict(processed)
                except:
                    result = self.paddle_ocr.ocr(processed)
                
                if result and result[0]:
                    for line in result[0]:
                        text = line[1][0].strip()
                        confidence = float(line[1][1])
                        
                        if confidence >= min_confidence and len(text) > 0:
                            results.append({
                                'text': text,
                                'confidence': confidence,
                                'bbox': line[0]
                            })
            
            # Track processing time
            elapsed = time.time() - start_time
            self.processing_times.append(elapsed)
            
            return results
        
        except Exception as e:
            print(f"Real-time extraction error: {e}")
            return []
    
    def extract_all_text(self, image, min_confidence=0.3):
        """Comprehensive extraction for batch processing (all engines, all variants)"""
        start_time = time.time()
        
        # Check cache
        image_hash = hash(image.tobytes())
        if image_hash in self.cache:
            return self.cache[image_hash]
        
        all_texts = []
        variants = self.preprocess_image_variants(image)
        
        for variant_name, variant_img in variants:
            # PaddleOCR
            if self.paddle_ocr:
                try:
                    # Use predict() for newer versions, ocr() for older versions
                    try:
                        result = self.paddle_ocr.predict(variant_img)
                    except:
                        result = self.paddle_ocr.ocr(variant_img)
                    
                    if result and result[0]:
                        for line in result[0]:
                            text = line[1][0].strip()
                            confidence = float(line[1][1])
                            
                            if confidence >= min_confidence:
                                all_texts.append({
                                    'text': text,
                                    'confidence': confidence,
                                    'source': f'PaddleOCR-{variant_name}'
                                })
                except Exception as e:
                    pass
            
            # EasyOCR (less frequent for speed)
            if self.easy_reader and variant_name in ['original', 'clahe', 'scaled_1.5x']:
                try:
                    result = self.easy_reader.readtext(variant_img)
                    for detection in result:
                        text = detection[1].strip()
                        confidence = float(detection[2])
                        
                        if confidence >= min_confidence:
                            all_texts.append({
                                'text': text,
                                'confidence': confidence,
                                'source': f'EasyOCR-{variant_name}'
                            })
                except Exception as e:
                    pass
            
            # Tesseract (fastest, lower accuracy)
            if self.tesseract_available and variant_name in ['original', 'otsu']:
                try:
                    text = pytesseract.image_to_string(variant_img, config='--psm 6')
                    lines = [line.strip() for line in text.split('\n') if line.strip()]
                    
                    for line in lines:
                        all_texts.append({
                            'text': line,
                            'confidence': 0.7,  # Default confidence
                            'source': f'Tesseract-{variant_name}'
                        })
                except Exception as e:
                    pass
        
        # Deduplicate and score
        final_texts = self.combine_and_deduplicate(all_texts)
        
        # Cache result
        if len(self.cache) >= self.cache_max_size:
            self.cache.pop(next(iter(self.cache)))
        self.cache[image_hash] = final_texts
        
        elapsed = time.time() - start_time
        print(f"Extraction completed in {elapsed:.2f}s - Found {len(final_texts)} unique texts")
        
        return final_texts
    
    def combine_and_deduplicate(self, texts):
        """Combine results from multiple sources and remove duplicates"""
        if not texts:
            return []
        
        # Group similar texts
        groups = []
        for text_data in texts:
            text = text_data['text']
            text_lower = text.lower()
            
            # Find matching group
            found_group = False
            for group in groups:
                representative = group[0]['text'].lower()
                similarity = SequenceMatcher(None, text_lower, representative).ratio()
                
                if similarity >= 0.85:  # 85% similarity threshold
                    group.append(text_data)
                    found_group = True
                    break
            
            if not found_group:
                groups.append([text_data])
        
        # Select best from each group
        final_texts = []
        for group in groups:
            # Score by confidence and source count
            best = max(group, key=lambda x: x['confidence'])
            
            # Add consensus score
            best['consensus_score'] = len(group)
            best['sources'] = list(set([x['source'] for x in group]))
            
            final_texts.append(best)
        
        # Sort by confidence
        final_texts.sort(key=lambda x: x['confidence'], reverse=True)
        
        return final_texts
    
    def get_average_fps(self):
        """Get average FPS from recent processing times"""
        if not self.processing_times:
            return 0
        avg_time = sum(self.processing_times) / len(self.processing_times)
        return 1.0 / avg_time if avg_time > 0 else 0


class RealtimeLabelInspector:
    """Main application with real-time camera detection and batch comparison"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Label Inspector - Real-Time & Batch Mode")
        self.root.geometry("1600x900")
        
        # OCR Engine
        self.ocr_engine = OptimizedOCREngine()
        
        # Data storage
        self.reference_texts = []
        self.reference_image = None
        self.reference_path = None
        
        self.test_images = []
        self.current_test_index = -1
        
        # Real-time mode
        self.camera = None
        self.camera_running = False
        self.camera_thread = None
        self.realtime_frame = None
        self.realtime_results = []
        
        # Settings
        self.confidence_threshold = tk.DoubleVar(value=0.5)
        self.camera_index = tk.IntVar(value=0)
        self.realtime_enabled = tk.BooleanVar(value=False)
        self.show_bboxes = tk.BooleanVar(value=True)
        
        # Performance monitoring
        self.fps_var = tk.StringVar(value="FPS: 0")
        
        self.setup_gui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_gui(self):
        """Setup main GUI with tabs"""
        # Create notebook
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Tabs
        self.setup_batch_mode_tab()
        self.setup_realtime_mode_tab()
        self.setup_settings_tab()
    
    def setup_batch_mode_tab(self):
        """Setup batch comparison tab (original functionality)"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="📊 Batch Comparison")
        
        # Top controls
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(control_frame, text="📁 Load Reference",
                  command=self.load_reference).pack(side="left", padx=2)
        ttk.Button(control_frame, text="📁 Load Test Images",
                  command=self.load_test_images).pack(side="left", padx=2)
        ttk.Button(control_frame, text="🔍 Compare All",
                  command=self.compare_batch).pack(side="left", padx=2)
        
        ttk.Separator(control_frame, orient="vertical").pack(side="left", padx=10, fill="y")
        
        ttk.Button(control_frame, text="⬅️ Previous",
                  command=self.previous_test).pack(side="left", padx=2)
        ttk.Button(control_frame, text="➡️ Next",
                  command=self.next_test).pack(side="left", padx=2)
        
        ttk.Separator(control_frame, orient="vertical").pack(side="left", padx=10, fill="y")
        
        ttk.Button(control_frame, text="💾 Export Results",
                  command=self.export_results).pack(side="left", padx=2)
        
        # Main content
        content_frame = ttk.Frame(tab)
        content_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Left: Reference
        ref_frame = ttk.LabelFrame(content_frame, text="📌 Reference Label")
        ref_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.ref_canvas = tk.Canvas(ref_frame, bg="#f0f0f0", width=400, height=500)
        self.ref_canvas.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.ref_text_display = scrolledtext.ScrolledText(ref_frame, height=8, font=("Consolas", 9))
        self.ref_text_display.pack(fill="x", padx=5, pady=5)
        
        # Middle: Test
        test_frame = ttk.LabelFrame(content_frame, text="🔬 Test Label")
        test_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.test_canvas = tk.Canvas(test_frame, bg="#f0f0f0", width=400, height=500)
        self.test_canvas.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.test_text_display = scrolledtext.ScrolledText(test_frame, height=8, font=("Consolas", 9))
        self.test_text_display.pack(fill="x", padx=5, pady=5)
        
        # Right: Comparison
        compare_frame = ttk.LabelFrame(content_frame, text="📊 Comparison Results")
        compare_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.comparison_display = scrolledtext.ScrolledText(compare_frame, font=("Consolas", 9))
        self.comparison_display.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.configure_text_tags()
    
    def setup_realtime_mode_tab(self):
        """Setup real-time camera detection tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="📹 Real-Time Detection")
        
        # Top controls
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(control_frame, text="Camera:").pack(side="left", padx=5)
        camera_combo = ttk.Combobox(control_frame, textvariable=self.camera_index, 
                                    values=[0, 1, 2], width=5, state="readonly")
        camera_combo.pack(side="left", padx=2)
        
        self.start_camera_btn = ttk.Button(control_frame, text="▶️ Start Camera",
                                          command=self.start_camera)
        self.start_camera_btn.pack(side="left", padx=5)
        
        self.stop_camera_btn = ttk.Button(control_frame, text="⏹️ Stop Camera",
                                         command=self.stop_camera, state="disabled")
        self.stop_camera_btn.pack(side="left", padx=2)
        
        ttk.Separator(control_frame, orient="vertical").pack(side="left", padx=10, fill="y")
        
        ttk.Button(control_frame, text="📸 Capture Frame",
                  command=self.capture_frame).pack(side="left", padx=2)
        
        ttk.Separator(control_frame, orient="vertical").pack(side="left", padx=10, fill="y")
        
        ttk.Label(control_frame, textvariable=self.fps_var, 
                 font=("Arial", 10, "bold")).pack(side="left", padx=10)
        
        # Main content
        content_frame = ttk.Frame(tab)
        content_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Left: Camera feed
        camera_frame = ttk.LabelFrame(content_frame, text="📹 Live Camera Feed")
        camera_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.camera_canvas = tk.Canvas(camera_frame, bg="#000000", width=800, height=600)
        self.camera_canvas.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Right: Detection results
        results_frame = ttk.LabelFrame(content_frame, text="📝 Detected Text (Real-Time)")
        results_frame.pack(side="left", fill="both", expand=True, padx=5)
        
        self.realtime_text_display = scrolledtext.ScrolledText(results_frame, 
                                                               font=("Consolas", 10),
                                                               wrap=tk.WORD)
        self.realtime_text_display.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Status
        status_frame = ttk.Frame(results_frame)
        status_frame.pack(fill="x", padx=5, pady=5)
        
        self.realtime_status = tk.StringVar(value="Camera not started")
        ttk.Label(status_frame, textvariable=self.realtime_status,
                 font=("Arial", 9)).pack()
        
        # Comparison with reference (if loaded)
        self.realtime_comparison = scrolledtext.ScrolledText(results_frame, height=10,
                                                             font=("Consolas", 9))
        self.realtime_comparison.pack(fill="x", padx=5, pady=5)
    
    def setup_settings_tab(self):
        """Setup settings tab"""
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="⚙️ Settings")
        
        # General settings
        general_frame = ttk.LabelFrame(tab, text="General Settings")
        general_frame.pack(fill="x", padx=20, pady=10)
        
        # Confidence threshold
        conf_frame = ttk.Frame(general_frame)
        conf_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(conf_frame, text="Confidence Threshold:").pack(side="left")
        ttk.Scale(conf_frame, from_=0.1, to=0.9, variable=self.confidence_threshold,
                 orient="horizontal", length=200).pack(side="left", padx=10)
        
        self.conf_label = ttk.Label(conf_frame, text="0.5")
        self.conf_label.pack(side="left")
        self.confidence_threshold.trace("w", self.update_conf_label)
        
        # Bounding boxes
        ttk.Checkbutton(general_frame, text="Show Bounding Boxes",
                       variable=self.show_bboxes).pack(anchor="w", padx=10, pady=5)
        
        # Performance settings
        perf_frame = ttk.LabelFrame(tab, text="Performance Settings")
        perf_frame.pack(fill="x", padx=20, pady=10)
        
        self.frame_skip_var = tk.IntVar(value=3)
        frame_skip_frame = ttk.Frame(perf_frame)
        frame_skip_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(frame_skip_frame, text="Frame Skip (1=every frame, 3=every 3rd):").pack(side="left")
        ttk.Spinbox(frame_skip_frame, from_=1, to=10, textvariable=self.frame_skip_var,
                   width=5, command=self.update_frame_skip).pack(side="left", padx=10)
        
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
        info.append("ADVANCED LABEL INSPECTOR - REAL-TIME EDITION")
        info.append("=" * 60)
        info.append("Enhanced with real-time camera detection\n")
        
        info.append("OCR ENGINES:")
        info.append(f"  PaddleOCR: {'✓ Optimized for speed' if self.ocr_engine.paddle_ocr else '✗'}")
        info.append(f"  EasyOCR: {'✓' if self.ocr_engine.easy_reader else '✗'}")
        info.append(f"  Tesseract: {'✓' if self.ocr_engine.tesseract_available else '✗'}\n")
        
        info.append("FEATURES:")
        info.append("  • Batch comparison mode (original)")
        info.append("  • Real-time camera detection (new)")
        info.append("  • Frame skipping for performance")
        info.append("  • Optimized preprocessing")
        info.append("  • Result caching")
        info.append("  • Live FPS monitoring")
        info.append("  • Bounding box visualization")
        info.append("  • Multiple OCR engines")
        
        return "\n".join(info)
    
    def configure_text_tags(self):
        """Configure text tags for formatting"""
        for display in [self.comparison_display, self.realtime_comparison]:
            display.tag_configure("header", foreground="#0D47A1", font=("Consolas", 11, "bold"))
            display.tag_configure("excellent", foreground="#1B5E20", font=("Consolas", 9, "bold"))
            display.tag_configure("good", foreground="#2E7D32", font=("Consolas", 9))
            display.tag_configure("warning", foreground="#E65100", font=("Consolas", 9, "bold"))
            display.tag_configure("error", foreground="#B71C1C", font=("Consolas", 9, "bold"))
    
    def update_conf_label(self, *args):
        """Update confidence label"""
        self.conf_label.config(text=f"{self.confidence_threshold.get():.1f}")
    
    def update_frame_skip(self):
        """Update frame skip setting"""
        self.ocr_engine.frame_skip = self.frame_skip_var.get()
    
    # Batch Mode Methods
    
    def load_reference(self):
        """Load reference image"""
        file_path = filedialog.askopenfilename(
            title="Select Reference Label",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")]
        )
        
        if file_path:
            self.reference_image = cv2.imread(file_path)
            if self.reference_image is None:
                messagebox.showerror("Error", "Could not load image")
                return
            
            self.reference_path = file_path
            self.display_image_on_canvas(self.reference_image, self.ref_canvas)
            
            # Extract reference texts
            self.extract_reference()
    
    def extract_reference(self):
        """Extract texts from reference"""
        if self.reference_image is None:
            return
        
        def extract():
            self.reference_texts = self.ocr_engine.extract_all_text(
                self.reference_image, 
                self.confidence_threshold.get()
            )
            self.root.after(0, self.display_reference_texts)
        
        threading.Thread(target=extract, daemon=True).start()
    
    def display_reference_texts(self):
        """Display reference texts"""
        self.ref_text_display.delete(1.0, tk.END)
        self.ref_text_display.insert(tk.END, f"Detected {len(self.reference_texts)} texts:\n\n")
        
        for i, text_data in enumerate(self.reference_texts, 1):
            self.ref_text_display.insert(tk.END, 
                f"{i}. {text_data['text']} ({text_data['confidence']:.2f})\n")
    
    def load_test_images(self):
        """Load test images"""
        file_paths = filedialog.askopenfilenames(
            title="Select Test Label Images",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")]
        )
        
        if file_paths:
            for path in file_paths:
                image = cv2.imread(path)
                if image is not None:
                    self.test_images.append({
                        'path': path,
                        'image': image,
                        'texts': [],
                        'comparison': None
                    })
            
            if self.test_images:
                self.current_test_index = len(self.test_images) - 1
                self.display_current_test()
                messagebox.showinfo("Success", f"Loaded {len(file_paths)} test images")
    
    def display_current_test(self):
        """Display current test image"""
        if 0 <= self.current_test_index < len(self.test_images):
            test_data = self.test_images[self.current_test_index]
            self.display_image_on_canvas(test_data['image'], self.test_canvas)
    
    def compare_batch(self):
        """Compare all test images with reference"""
        if not self.reference_texts:
            messagebox.showwarning("Warning", "Load and extract reference first")
            return
        
        if not self.test_images:
            messagebox.showwarning("Warning", "Load test images first")
            return
        
        def process():
            for test_data in self.test_images:
                # Extract texts
                test_data['texts'] = self.ocr_engine.extract_all_text(
                    test_data['image'],
                    self.confidence_threshold.get()
                )
                
                # Compare
                test_data['comparison'] = self.compare_texts(
                    self.reference_texts,
                    test_data['texts']
                )
            
            self.root.after(0, lambda: self.display_comparison_result())
        
        threading.Thread(target=process, daemon=True).start()
    
    def compare_texts(self, reference, test):
        """Compare reference and test texts"""
        ref_texts = set([t['text'].lower() for t in reference])
        test_texts_dict = {t['text'].lower(): t for t in test}
        
        matches = []
        missing = []
        extra = []
        
        for ref_text in ref_texts:
            if ref_text in test_texts_dict:
                matches.append(ref_text)
            else:
                # Check for similar texts
                best_match = None
                best_score = 0
                
                for test_text in test_texts_dict.keys():
                    score = SequenceMatcher(None, ref_text, test_text).ratio()
                    if score > best_score:
                        best_score = score
                        best_match = test_text
                
                if best_score >= 0.85:
                    matches.append(ref_text)
                else:
                    missing.append(ref_text)
        
        for test_text in test_texts_dict.keys():
            if test_text not in ref_texts:
                extra.append(test_text)
        
        accuracy = (len(matches) / len(ref_texts) * 100) if ref_texts else 0
        
        return {
            'matches': matches,
            'missing': missing,
            'extra': extra,
            'accuracy': accuracy
        }
    
    def display_comparison_result(self):
        """Display comparison results"""
        if self.current_test_index < 0:
            return
        
        test_data = self.test_images[self.current_test_index]
        
        # Display test texts
        self.test_text_display.delete(1.0, tk.END)
        self.test_text_display.insert(tk.END, f"Detected {len(test_data['texts'])} texts:\n\n")
        for i, text_data in enumerate(test_data['texts'], 1):
            self.test_text_display.insert(tk.END, 
                f"{i}. {text_data['text']} ({text_data['confidence']:.2f})\n")
        
        # Display comparison
        if test_data['comparison']:
            comp = test_data['comparison']
            
            self.comparison_display.delete(1.0, tk.END)
            self.comparison_display.insert(tk.END, "📊 COMPARISON RESULTS\n", "header")
            self.comparison_display.insert(tk.END, "=" * 60 + "\n\n")
            
            accuracy = comp['accuracy']
            if accuracy >= 90:
                tag = "excellent"
                status = "🟢 EXCELLENT"
            elif accuracy >= 75:
                tag = "good"
                status = "🟡 GOOD"
            else:
                tag = "warning"
                status = "🟠 NEEDS REVIEW"
            
            self.comparison_display.insert(tk.END, f"ACCURACY: {accuracy:.1f}%\n", tag)
            self.comparison_display.insert(tk.END, f"STATUS: {status}\n\n", tag)
            
            self.comparison_display.insert(tk.END, f"✓ Matches: {len(comp['matches'])}\n", "excellent")
            self.comparison_display.insert(tk.END, f"✗ Missing: {len(comp['missing'])}\n", "error")
            self.comparison_display.insert(tk.END, f"+ Extra: {len(comp['extra'])}\n", "warning")
            
            if comp['missing']:
                self.comparison_display.insert(tk.END, "\n✗ MISSING TEXTS:\n", "header")
                for text in comp['missing'][:10]:
                    self.comparison_display.insert(tk.END, f"  • {text}\n", "error")
            
            if comp['extra']:
                self.comparison_display.insert(tk.END, "\n+ EXTRA TEXTS:\n", "header")
                for text in comp['extra'][:10]:
                    self.comparison_display.insert(tk.END, f"  • {text}\n", "warning")
    
    def previous_test(self):
        """Show previous test"""
        if self.test_images and self.current_test_index > 0:
            self.current_test_index -= 1
            self.display_current_test()
            self.display_comparison_result()
    
    def next_test(self):
        """Show next test"""
        if self.test_images and self.current_test_index < len(self.test_images) - 1:
            self.current_test_index += 1
            self.display_current_test()
            self.display_comparison_result()
    
    # Real-Time Mode Methods
    
    def start_camera(self):
        """Start camera capture"""
        if self.camera_running:
            return
        
        try:
            self.camera = cv2.VideoCapture(self.camera_index.get())
            
            if not self.camera.isOpened():
                messagebox.showerror("Error", "Could not open camera")
                return
            
            self.camera_running = True
            self.start_camera_btn.config(state="disabled")
            self.stop_camera_btn.config(state="normal")
            
            self.camera_thread = threading.Thread(target=self.camera_loop, daemon=True)
            self.camera_thread.start()
            
            self.realtime_status.set("Camera running...")
        
        except Exception as e:
            messagebox.showerror("Error", f"Camera error: {e}")
    
    def camera_loop(self):
        """Main camera loop"""
        while self.camera_running:
            ret, frame = self.camera.read()
            
            if not ret:
                break
            
            self.realtime_frame = frame.copy()
            
            # Extract texts (with frame skipping)
            results = self.ocr_engine.extract_realtime(frame, self.confidence_threshold.get())
            
            if results:
                self.realtime_results = results
            
            # Draw bounding boxes
            if self.show_bboxes.get() and results:
                for result in results:
                    bbox = result['bbox']
                    pts = np.array(bbox, dtype=np.int32)
                    cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
                    
                    # Draw text
                    cv2.putText(frame, result['text'][:20], 
                              (int(bbox[0][0]), int(bbox[0][1]) - 10),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Update display
            self.root.after(0, lambda f=frame: self.update_camera_display(f))
            
            # Update FPS
            fps = self.ocr_engine.get_average_fps()
            self.root.after(0, lambda: self.fps_var.set(f"FPS: {fps:.1f}"))
            
            time.sleep(0.01)  # Small delay
    
    def update_camera_display(self, frame):
        """Update camera canvas with frame"""
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image_pil = Image.fromarray(frame_rgb)
        
        # Resize to fit canvas
        canvas_width = self.camera_canvas.winfo_width() or 800
        canvas_height = self.camera_canvas.winfo_height() or 600
        
        image_pil.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS)
        
        photo = ImageTk.PhotoImage(image_pil)
        self.camera_canvas.delete("all")
        self.camera_canvas.create_image(canvas_width//2, canvas_height//2, image=photo)
        self.camera_canvas.image = photo
        
        # Update text display
        self.update_realtime_texts()
    
    def update_realtime_texts(self):
        """Update real-time detected texts"""
        self.realtime_text_display.delete(1.0, tk.END)
        
        if self.realtime_results:
            self.realtime_text_display.insert(tk.END, 
                f"Detected {len(self.realtime_results)} texts:\n\n")
            
            for i, result in enumerate(self.realtime_results, 1):
                self.realtime_text_display.insert(tk.END,
                    f"{i}. {result['text']}\n"
                    f"   Confidence: {result['confidence']:.2f}\n\n")
            
            # Compare with reference if available
            if self.reference_texts:
                comparison = self.compare_texts(self.reference_texts, self.realtime_results)
                
                self.realtime_comparison.delete(1.0, tk.END)
                self.realtime_comparison.insert(tk.END, "📊 Live Comparison:\n", "header")
                
                accuracy = comparison['accuracy']
                if accuracy >= 90:
                    tag = "excellent"
                elif accuracy >= 75:
                    tag = "good"
                else:
                    tag = "warning"
                
                self.realtime_comparison.insert(tk.END, 
                    f"Accuracy: {accuracy:.1f}% | Matches: {len(comparison['matches'])} | "
                    f"Missing: {len(comparison['missing'])}\n", tag)
    
    def stop_camera(self):
        """Stop camera capture"""
        self.camera_running = False
        
        if self.camera:
            self.camera.release()
            self.camera = None
        
        self.start_camera_btn.config(state="normal")
        self.stop_camera_btn.config(state="disabled")
        self.realtime_status.set("Camera stopped")
    
    def capture_frame(self):
        """Capture current frame as test image"""
        if self.realtime_frame is not None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"captured_{timestamp}.png"
            
            self.test_images.append({
                'path': filename,
                'image': self.realtime_frame.copy(),
                'texts': self.realtime_results.copy() if self.realtime_results else [],
                'comparison': None
            })
            
            self.current_test_index = len(self.test_images) - 1
            messagebox.showinfo("Success", f"Frame captured as {filename}")
    
    # Utility Methods
    
    def display_image_on_canvas(self, cv_image, canvas):
        """Display image on canvas"""
        image_rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        image_pil = Image.fromarray(image_rgb)
        
        canvas_width = canvas.winfo_width() or 400
        canvas_height = canvas.winfo_height() or 500
        
        image_pil.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS)
        
        photo = ImageTk.PhotoImage(image_pil)
        canvas.delete("all")
        canvas.create_image(canvas_width//2, canvas_height//2, image=photo)
        canvas.image = photo
    
    def export_results(self):
        """Export batch comparison results"""
        if not self.test_images:
            messagebox.showwarning("Warning", "No results to export")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Export Results",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            results = {
                'timestamp': datetime.now().isoformat(),
                'reference': self.reference_path,
                'tests': []
            }
            
            for test_data in self.test_images:
                if test_data['comparison']:
                    results['tests'].append({
                        'path': test_data['path'],
                        'accuracy': test_data['comparison']['accuracy'],
                        'matches': test_data['comparison']['matches'],
                        'missing': test_data['comparison']['missing'],
                        'extra': test_data['comparison']['extra']
                    })
            
            with open(file_path, 'w') as f:
                json.dump(results, f, indent=2)
            
            messagebox.showinfo("Success", f"Results exported to:\n{file_path}")
    
    def on_closing(self):
        """Handle window closing"""
        self.stop_camera()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = RealtimeLabelInspector(root)
    root.mainloop()


if __name__ == "__main__":
    main()
