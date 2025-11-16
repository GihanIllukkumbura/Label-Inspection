"""
Advanced Label Inspection System
Compares test labels against a reference label with comprehensive text extraction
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
from difflib import SequenceMatcher, unified_diff
import os
import json
from datetime import datetime
from collections import defaultdict
import re


class AdvancedOCREngine:
    """Enhanced OCR engine with multiple models for maximum text extraction"""
    
    def __init__(self):
        self.paddle_ocr = None
        self.easy_reader = None
        self.tesseract_available = False
        self.initialize_engines()
    
    def initialize_engines(self):
        """Initialize all available OCR engines"""
        print("Initializing OCR engines...")
        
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
        except Exception as e:
            print(f"✗ Tesseract not available: {e}")
    
    def preprocess_image_variants(self, image):
        """Create multiple preprocessed variants for better text extraction"""
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        variants = [("original", gray)]
        
        # Resize variants (important for small text)
        for scale in [1.5, 2.0]:
            scaled = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
            variants.append((f"scaled_{scale}x", scaled))
        
        # Noise reduction
        denoised = cv2.fastNlMeansDenoising(gray, h=10)
        variants.append(("denoised", denoised))
        
        # Contrast enhancement (CLAHE)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        variants.append(("clahe", enhanced))
        
        # Binary thresholding variants
        _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        variants.append(("otsu", otsu))
        
        _, otsu_inv = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        variants.append(("otsu_inv", otsu_inv))
        
        # Adaptive thresholding
        adaptive_mean = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, 
                                             cv2.THRESH_BINARY, 11, 2)
        variants.append(("adaptive_mean", adaptive_mean))
        
        adaptive_gaussian = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                                  cv2.THRESH_BINARY, 11, 2)
        variants.append(("adaptive_gauss", adaptive_gaussian))
        
        # Morphological operations
        kernel = np.ones((2, 2), np.uint8)
        morph_close = cv2.morphologyEx(otsu, cv2.MORPH_CLOSE, kernel)
        variants.append(("morph_close", morph_close))
        
        morph_open = cv2.morphologyEx(otsu, cv2.MORPH_OPEN, kernel)
        variants.append(("morph_open", morph_open))
        
        # Sharpening
        kernel_sharp = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(enhanced, -1, kernel_sharp)
        variants.append(("sharpened", sharpened))
        
        return variants
    
    def extract_with_paddleocr(self, image):
        """Extract text using PaddleOCR"""
        if not self.paddle_ocr:
            return []
        
        try:
            result = self.paddle_ocr.ocr(image, cls=True)
            texts = []
            if result and result[0]:
                for line in result[0]:
                    texts.append({
                        'text': line[1][0].strip(),
                        'confidence': float(line[1][1]),
                        'bbox': line[0],
                        'engine': 'PaddleOCR'
                    })
            return texts
        except Exception as e:
            print(f"PaddleOCR error: {e}")
            return []
    
    def extract_with_easyocr(self, image):
        """Extract text using EasyOCR"""
        if not self.easy_reader:
            return []
        
        try:
            result = self.easy_reader.readtext(image)
            texts = []
            for detection in result:
                texts.append({
                    'text': detection[1].strip(),
                    'confidence': float(detection[2]),
                    'bbox': detection[0],
                    'engine': 'EasyOCR'
                })
            return texts
        except Exception as e:
            print(f"EasyOCR error: {e}")
            return []
    
    def extract_with_tesseract(self, image):
        """Extract text using Tesseract"""
        if not self.tesseract_available:
            return []
        
        try:
            # Multiple PSM modes for better coverage
            texts = []
            for psm in [3, 6, 11, 12]:  # Different page segmentation modes
                custom_config = f'--psm {psm}'
                data = pytesseract.image_to_data(image, config=custom_config, 
                                                output_type=pytesseract.Output.DICT)
                
                for i in range(len(data['text'])):
                    text = data['text'][i].strip()
                    if text and data['conf'][i] != '-1':
                        conf = float(data['conf'][i]) / 100.0
                        texts.append({
                            'text': text,
                            'confidence': conf,
                            'bbox': None,
                            'engine': f'Tesseract_PSM{psm}'
                        })
            return texts
        except Exception as e:
            print(f"Tesseract error: {e}")
            return []
    
    def extract_all_text(self, image, min_confidence=0.3):
        """Extract ALL text using all engines and preprocessing variants"""
        print("Extracting text with all available methods...")
        
        # Get all preprocessed variants
        variants = self.preprocess_image_variants(image)
        
        all_detections = []
        
        # Try each variant with each engine
        for variant_name, variant_img in variants:
            # PaddleOCR
            paddle_results = self.extract_with_paddleocr(variant_img)
            for result in paddle_results:
                result['preprocessing'] = variant_name
                if result['confidence'] >= min_confidence:
                    all_detections.append(result)
            
            # EasyOCR
            easy_results = self.extract_with_easyocr(variant_img)
            for result in easy_results:
                result['preprocessing'] = variant_name
                if result['confidence'] >= min_confidence:
                    all_detections.append(result)
            
            # Tesseract
            tess_results = self.extract_with_tesseract(variant_img)
            for result in tess_results:
                result['preprocessing'] = variant_name
                if result['confidence'] >= min_confidence:
                    all_detections.append(result)
        
        print(f"Total raw detections: {len(all_detections)}")
        
        # Combine and deduplicate
        final_texts = self.combine_and_deduplicate(all_detections)
        
        print(f"Unique texts after deduplication: {len(final_texts)}")
        
        return final_texts
    
    def combine_and_deduplicate(self, detections, similarity_threshold=0.85):
        """Combine similar detections and calculate consensus scores"""
        if not detections:
            return []
        
        # Group similar texts
        groups = []
        
        for detection in detections:
            text = detection['text']
            placed = False
            
            for group in groups:
                representative = group[0]['text']
                similarity = SequenceMatcher(None, text.lower(), representative.lower()).ratio()
                
                if similarity >= similarity_threshold:
                    group.append(detection)
                    placed = True
                    break
            
            if not placed:
                groups.append([detection])
        
        # Calculate consensus for each group
        final_results = []
        for group in groups:
            # Find best version (highest confidence)
            best = max(group, key=lambda x: x['confidence'])
            
            # Calculate statistics
            avg_confidence = np.mean([d['confidence'] for d in group])
            engines_used = set([d['engine'] for d in group])
            preprocessing_methods = set([d['preprocessing'] for d in group])
            
            # Consensus score based on multiple detections
            consensus_score = min(len(group) / 5.0, 1.0)  # More detections = higher consensus
            
            # Combined score
            final_confidence = (avg_confidence * 0.6 + consensus_score * 0.4)
            
            final_results.append({
                'text': best['text'],
                'confidence': final_confidence,
                'raw_confidence': avg_confidence,
                'consensus_count': len(group),
                'engines': sorted(list(engines_used)),
                'preprocessing': sorted(list(preprocessing_methods)),
                'bbox': best.get('bbox')
            })
        
        # Sort by confidence
        final_results.sort(key=lambda x: x['confidence'], reverse=True)
        
        return final_results


class AdvancedLabelInspector:
    """Main application for advanced label inspection"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Label Inspection System - Reference vs Test Comparison")
        self.root.geometry("1600x900")
        
        # Initialize OCR engine
        self.ocr_engine = AdvancedOCREngine()
        
        # Data storage
        self.reference_image = None
        self.reference_texts = []
        self.reference_image_path = None
        
        self.test_images = []  # List of test image data
        self.current_test_index = -1
        
        self.comparison_history = []
        
        # Settings
        self.min_confidence = tk.DoubleVar(value=0.3)
        self.similarity_threshold = tk.DoubleVar(value=0.85)
        self.auto_extract_on_load = tk.BooleanVar(value=True)
        
        # Create GUI
        self.setup_gui()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_gui(self):
        """Setup the main GUI layout"""
        # Create main container with paned window
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Left panel - Reference Label
        self.setup_reference_panel(main_paned)
        
        # Middle panel - Test Label
        self.setup_test_panel(main_paned)
        
        # Right panel - Comparison Results
        self.setup_comparison_panel(main_paned)
    
    def setup_reference_panel(self, parent):
        """Setup reference label panel"""
        ref_frame = ttk.Frame(parent)
        parent.add(ref_frame, weight=1)
        
        # Header
        header_frame = ttk.Frame(ref_frame)
        header_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(header_frame, text="📌 REFERENCE LABEL (Gold Standard)", 
                 font=("Arial", 12, "bold"), foreground="#2E7D32").pack(side="left")
        
        # Control buttons
        btn_frame = ttk.Frame(ref_frame)
        btn_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(btn_frame, text="📁 Load Reference Image", 
                  command=self.load_reference_image).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="🔍 Extract Text", 
                  command=self.extract_reference_text).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="🗑️ Clear", 
                  command=self.clear_reference).pack(side="left", padx=2)
        
        # Image display
        img_frame = ttk.LabelFrame(ref_frame, text="Reference Image")
        img_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.ref_image_label = ttk.Label(img_frame, text="No reference image loaded\n\nClick 'Load Reference Image'", 
                                        background="#f5f5f5", anchor="center")
        self.ref_image_label.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Extracted text display
        text_frame = ttk.LabelFrame(ref_frame, text="Extracted Reference Text")
        text_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.ref_text_display = scrolledtext.ScrolledText(text_frame, height=12, 
                                                          font=("Consolas", 9), wrap=tk.WORD)
        self.ref_text_display.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Configure tags
        self.ref_text_display.tag_configure("header", foreground="#1976D2", font=("Consolas", 10, "bold"))
        self.ref_text_display.tag_configure("high_conf", foreground="#2E7D32", font=("Consolas", 9, "bold"))
        self.ref_text_display.tag_configure("med_conf", foreground="#F57C00", font=("Consolas", 9))
        self.ref_text_display.tag_configure("low_conf", foreground="#C62828", font=("Consolas", 9))
        self.ref_text_display.tag_configure("info", foreground="#666666", font=("Consolas", 8))
        
        # Stats
        self.ref_stats_var = tk.StringVar(value="Status: No reference loaded")
        ttk.Label(ref_frame, textvariable=self.ref_stats_var, 
                 font=("Arial", 9)).pack(padx=5, pady=5)
    
    def setup_test_panel(self, parent):
        """Setup test label panel"""
        test_frame = ttk.Frame(parent)
        parent.add(test_frame, weight=1)
        
        # Header
        header_frame = ttk.Frame(test_frame)
        header_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(header_frame, text="🔬 TEST LABEL (To Verify)", 
                 font=("Arial", 12, "bold"), foreground="#C62828").pack(side="left")
        
        # Control buttons
        btn_frame = ttk.Frame(test_frame)
        btn_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(btn_frame, text="📁 Load Test Image(s)", 
                  command=self.load_test_images).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="🔍 Extract & Compare", 
                  command=self.extract_and_compare_test).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="⬅️ Previous", 
                  command=self.previous_test_image).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="➡️ Next", 
                  command=self.next_test_image).pack(side="left", padx=2)
        
        # Image display
        img_frame = ttk.LabelFrame(test_frame, text="Test Image")
        img_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.test_image_label = ttk.Label(img_frame, text="No test image loaded\n\nClick 'Load Test Image(s)'", 
                                         background="#f5f5f5", anchor="center")
        self.test_image_label.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Extracted text display
        text_frame = ttk.LabelFrame(test_frame, text="Extracted Test Text")
        text_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.test_text_display = scrolledtext.ScrolledText(text_frame, height=12, 
                                                           font=("Consolas", 9), wrap=tk.WORD)
        self.test_text_display.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Configure tags
        self.test_text_display.tag_configure("header", foreground="#1976D2", font=("Consolas", 10, "bold"))
        self.test_text_display.tag_configure("high_conf", foreground="#2E7D32", font=("Consolas", 9, "bold"))
        self.test_text_display.tag_configure("med_conf", foreground="#F57C00", font=("Consolas", 9))
        self.test_text_display.tag_configure("low_conf", foreground="#C62828", font=("Consolas", 9))
        self.test_text_display.tag_configure("info", foreground="#666666", font=("Consolas", 8))
        
        # Stats
        self.test_stats_var = tk.StringVar(value="Status: No test image loaded")
        ttk.Label(test_frame, textvariable=self.test_stats_var, 
                 font=("Arial", 9)).pack(padx=5, pady=5)
    
    def setup_comparison_panel(self, parent):
        """Setup comparison results panel"""
        comp_frame = ttk.Frame(parent)
        parent.add(comp_frame, weight=1)
        
        # Header
        header_frame = ttk.Frame(comp_frame)
        header_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(header_frame, text="📊 COMPARISON ANALYSIS", 
                 font=("Arial", 12, "bold"), foreground="#1565C0").pack(side="left")
        
        # Notebook for tabs
        notebook = ttk.Notebook(comp_frame)
        notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Tab 1: Detailed Comparison
        self.setup_detailed_comparison_tab(notebook)
        
        # Tab 2: Visualization
        self.setup_visualization_tab(notebook)
        
        # Tab 3: Settings
        self.setup_settings_tab(notebook)
        
        # Bottom control panel
        bottom_frame = ttk.Frame(comp_frame)
        bottom_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(bottom_frame, text="💾 Export Report", 
                  command=self.export_report).pack(side="left", padx=2)
        ttk.Button(bottom_frame, text="📋 Copy Results", 
                  command=self.copy_results).pack(side="left", padx=2)
        ttk.Button(bottom_frame, text="🧹 Clear History", 
                  command=self.clear_history).pack(side="left", padx=2)
    
    def setup_detailed_comparison_tab(self, parent):
        """Setup detailed comparison tab"""
        tab = ttk.Frame(parent)
        parent.add(tab, text="📝 Detailed Results")
        
        # Comparison text display
        self.comparison_text = scrolledtext.ScrolledText(tab, font=("Consolas", 9), wrap=tk.WORD)
        self.comparison_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Configure text tags
        self.comparison_text.tag_configure("header", foreground="#0D47A1", font=("Consolas", 11, "bold"))
        self.comparison_text.tag_configure("subheader", foreground="#1565C0", font=("Consolas", 10, "bold"))
        self.comparison_text.tag_configure("excellent", foreground="#1B5E20", font=("Consolas", 9, "bold"))
        self.comparison_text.tag_configure("good", foreground="#2E7D32", font=("Consolas", 9))
        self.comparison_text.tag_configure("warning", foreground="#E65100", font=("Consolas", 9, "bold"))
        self.comparison_text.tag_configure("error", foreground="#B71C1C", font=("Consolas", 9, "bold"))
        self.comparison_text.tag_configure("match", background="#C8E6C9", foreground="#1B5E20")
        self.comparison_text.tag_configure("mismatch", background="#FFCDD2", foreground="#B71C1C")
        self.comparison_text.tag_configure("missing", background="#FFF9C4", foreground="#F57F17")
        self.comparison_text.tag_configure("extra", background="#E1BEE7", foreground="#4A148C")
    
    def setup_visualization_tab(self, parent):
        """Setup visualization tab"""
        tab = ttk.Frame(parent)
        parent.add(tab, text="📈 Visualization")
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(8, 6), dpi=80)
        self.canvas = FigureCanvasTkAgg(self.fig, tab)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)
        
        # Initialize plots
        self.update_visualization()
    
    def setup_settings_tab(self, parent):
        """Setup settings tab"""
        tab = ttk.Frame(parent)
        parent.add(tab, text="⚙️ Settings")
        
        # Settings content
        settings_frame = ttk.LabelFrame(tab, text="OCR & Comparison Settings")
        settings_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Min confidence
        conf_frame = ttk.Frame(settings_frame)
        conf_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(conf_frame, text="Minimum Confidence Threshold:").pack(side="left")
        ttk.Scale(conf_frame, from_=0.1, to=0.9, variable=self.min_confidence, 
                 orient="horizontal", length=200).pack(side="left", padx=10)
        ttk.Label(conf_frame, textvariable=self.min_confidence).pack(side="left")
        
        # Similarity threshold
        sim_frame = ttk.Frame(settings_frame)
        sim_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(sim_frame, text="Text Similarity Threshold:").pack(side="left")
        ttk.Scale(sim_frame, from_=0.5, to=1.0, variable=self.similarity_threshold, 
                 orient="horizontal", length=200).pack(side="left", padx=10)
        ttk.Label(sim_frame, textvariable=self.similarity_threshold).pack(side="left")
        
        # Auto extract
        ttk.Checkbutton(settings_frame, text="Auto-extract text when loading images", 
                       variable=self.auto_extract_on_load).pack(anchor="w", padx=10, pady=5)
        
        # System info
        info_frame = ttk.LabelFrame(tab, text="System Information")
        info_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        info_text = scrolledtext.ScrolledText(info_frame, height=15, font=("Consolas", 9))
        info_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Display system info
        info_text.insert(tk.END, self.get_system_info())
        info_text.config(state="disabled")
    
    def get_system_info(self):
        """Get system information"""
        info = []
        info.append("ADVANCED LABEL INSPECTION SYSTEM")
        info.append("=" * 60)
        info.append(f"Version: 2.0")
        info.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        info.append("")
        
        info.append("OCR ENGINES STATUS:")
        info.append(f"  PaddleOCR: {'✓ Available' if self.ocr_engine.paddle_ocr else '✗ Not Available'}")
        info.append(f"  EasyOCR: {'✓ Available' if self.ocr_engine.easy_reader else '✗ Not Available'}")
        info.append(f"  Tesseract: {'✓ Available' if self.ocr_engine.tesseract_available else '✗ Not Available'}")
        info.append("")
        
        info.append("FEATURES:")
        info.append("  • Multiple OCR engines for maximum text extraction")
        info.append("  • 12+ image preprocessing variants")
        info.append("  • Intelligent text deduplication and consensus scoring")
        info.append("  • Reference vs Test comparison")
        info.append("  • Detailed mismatch analysis")
        info.append("  • Visual comparison and statistics")
        info.append("  • Export capabilities")
        
        return "\n".join(info)
    
    def load_reference_image(self):
        """Load reference/correct label image"""
        file_path = filedialog.askopenfilename(
            title="Select Reference Label Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.reference_image = cv2.imread(file_path)
                self.reference_image_path = file_path
                
                if self.reference_image is None:
                    messagebox.showerror("Error", "Could not load image file")
                    return
                
                # Display image
                self.display_image(self.reference_image, self.ref_image_label)
                
                # Clear previous text
                self.reference_texts = []
                self.ref_text_display.delete(1.0, tk.END)
                self.ref_text_display.insert(tk.END, "Reference image loaded. Click 'Extract Text' to process.")
                
                self.ref_stats_var.set(f"Status: Image loaded | Size: {self.reference_image.shape[1]}x{self.reference_image.shape[0]}")
                
                # Auto extract if enabled
                if self.auto_extract_on_load.get():
                    self.root.after(100, self.extract_reference_text)
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {e}")
    
    def extract_reference_text(self):
        """Extract text from reference image"""
        if self.reference_image is None:
            messagebox.showwarning("Warning", "No reference image loaded")
            return
        
        self.ref_text_display.delete(1.0, tk.END)
        self.ref_text_display.insert(tk.END, "🔄 Extracting text... Please wait...\n")
        self.ref_stats_var.set("Status: Processing...")
        
        # Run extraction in thread to avoid freezing GUI
        def extract_thread():
            self.reference_texts = self.ocr_engine.extract_all_text(
                self.reference_image, 
                min_confidence=self.min_confidence.get()
            )
            self.root.after(0, self.display_reference_texts)
        
        threading.Thread(target=extract_thread, daemon=True).start()
    
    def display_reference_texts(self):
        """Display extracted reference texts"""
        self.ref_text_display.delete(1.0, tk.END)
        
        self.ref_text_display.insert(tk.END, "📌 REFERENCE LABEL - EXTRACTED TEXT\n", "header")
        self.ref_text_display.insert(tk.END, "=" * 60 + "\n\n")
        
        if self.reference_texts:
            self.ref_text_display.insert(tk.END, f"Total unique texts found: {len(self.reference_texts)}\n\n")
            
            for i, item in enumerate(self.reference_texts, 1):
                conf = item['confidence']
                
                # Determine tag
                if conf >= 0.7:
                    tag = "high_conf"
                    icon = "🟢"
                elif conf >= 0.5:
                    tag = "med_conf"
                    icon = "🟡"
                else:
                    tag = "low_conf"
                    icon = "🔴"
                
                # Display text
                self.ref_text_display.insert(tk.END, f"{i:3d}. {icon} ")
                self.ref_text_display.insert(tk.END, f"{item['text']}\n", tag)
                
                # Details
                self.ref_text_display.insert(tk.END, 
                    f"      Confidence: {conf:.2f} | Detections: {item['consensus_count']} | "
                    f"Engines: {', '.join(item['engines'])}\n", "info")
            
            self.ref_stats_var.set(f"Status: {len(self.reference_texts)} unique texts extracted")
        else:
            self.ref_text_display.insert(tk.END, "⚠️ No text found in reference image", "warning")
            self.ref_stats_var.set("Status: No text detected")
    
    def load_test_images(self):
        """Load test label image(s)"""
        file_paths = filedialog.askopenfilenames(
            title="Select Test Label Image(s)",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif"),
                ("All files", "*.*")
            ]
        )
        
        if file_paths:
            for file_path in file_paths:
                try:
                    image = cv2.imread(file_path)
                    if image is not None:
                        self.test_images.append({
                            'path': file_path,
                            'image': image,
                            'texts': [],
                            'comparison_result': None
                        })
                except Exception as e:
                    print(f"Error loading {file_path}: {e}")
            
            if self.test_images:
                self.current_test_index = len(self.test_images) - 1
                self.display_current_test_image()
                messagebox.showinfo("Success", f"Loaded {len(file_paths)} test image(s)")
    
    def display_current_test_image(self):
        """Display current test image"""
        if self.current_test_index >= 0 and self.current_test_index < len(self.test_images):
            test_data = self.test_images[self.current_test_index]
            
            # Display image
            self.display_image(test_data['image'], self.test_image_label)
            
            # Display texts if already extracted
            if test_data['texts']:
                self.display_test_texts(test_data['texts'])
            else:
                self.test_text_display.delete(1.0, tk.END)
                self.test_text_display.insert(tk.END, "Test image loaded. Click 'Extract & Compare' to process.")
            
            filename = os.path.basename(test_data['path'])
            self.test_stats_var.set(f"Status: {filename} | Image {self.current_test_index + 1}/{len(self.test_images)}")
            
            # Auto extract if enabled
            if self.auto_extract_on_load.get() and not test_data['texts']:
                self.root.after(100, self.extract_and_compare_test)
    
    def extract_and_compare_test(self):
        """Extract text from test image and compare with reference"""
        if self.current_test_index < 0:
            messagebox.showwarning("Warning", "No test image loaded")
            return
        
        if not self.reference_texts:
            messagebox.showwarning("Warning", "Please extract reference text first")
            return
        
        test_data = self.test_images[self.current_test_index]
        
        self.test_text_display.delete(1.0, tk.END)
        self.test_text_display.insert(tk.END, "🔄 Extracting text and comparing... Please wait...\n")
        self.test_stats_var.set("Status: Processing...")
        
        # Run extraction in thread
        def extract_thread():
            texts = self.ocr_engine.extract_all_text(
                test_data['image'], 
                min_confidence=self.min_confidence.get()
            )
            test_data['texts'] = texts
            
            # Compare
            comparison = self.compare_labels(self.reference_texts, texts)
            test_data['comparison_result'] = comparison
            
            self.root.after(0, lambda: self.display_comparison_results(comparison, texts))
        
        threading.Thread(target=extract_thread, daemon=True).start()
    
    def display_test_texts(self, texts):
        """Display extracted test texts"""
        self.test_text_display.delete(1.0, tk.END)
        
        self.test_text_display.insert(tk.END, "🔬 TEST LABEL - EXTRACTED TEXT\n", "header")
        self.test_text_display.insert(tk.END, "=" * 60 + "\n\n")
        
        if texts:
            self.test_text_display.insert(tk.END, f"Total unique texts found: {len(texts)}\n\n")
            
            for i, item in enumerate(texts, 1):
                conf = item['confidence']
                
                if conf >= 0.7:
                    tag = "high_conf"
                    icon = "🟢"
                elif conf >= 0.5:
                    tag = "med_conf"
                    icon = "🟡"
                else:
                    tag = "low_conf"
                    icon = "🔴"
                
                self.test_text_display.insert(tk.END, f"{i:3d}. {icon} ")
                self.test_text_display.insert(tk.END, f"{item['text']}\n", tag)
                
                self.test_text_display.insert(tk.END, 
                    f"      Confidence: {conf:.2f} | Detections: {item['consensus_count']} | "
                    f"Engines: {', '.join(item['engines'])}\n", "info")
        else:
            self.test_text_display.insert(tk.END, "⚠️ No text found in test image", "warning")
    
    def compare_labels(self, reference_texts, test_texts):
        """Perform detailed comparison between reference and test labels"""
        ref_set = set([t['text'].lower().strip() for t in reference_texts])
        test_set = set([t['text'].lower().strip() for t in test_texts])
        
        # Find matches, missing, and extra texts
        exact_matches = ref_set.intersection(test_set)
        missing_in_test = ref_set - test_set
        extra_in_test = test_set - ref_set
        
        # For missing items, find close matches
        close_matches = []
        for missing in missing_in_test:
            best_match = None
            best_score = 0
            
            for test in test_set:
                score = SequenceMatcher(None, missing, test).ratio()
                if score > best_score and score >= self.similarity_threshold.get():
                    best_score = score
                    best_match = test
            
            if best_match:
                close_matches.append({
                    'reference': missing,
                    'test': best_match,
                    'similarity': best_score
                })
        
        # Calculate overall accuracy
        total_ref = len(ref_set)
        matched_count = len(exact_matches) + len(close_matches)
        accuracy = (matched_count / total_ref * 100) if total_ref > 0 else 0
        
        return {
            'accuracy': accuracy,
            'exact_matches': exact_matches,
            'close_matches': close_matches,
            'missing_in_test': missing_in_test - set([c['reference'] for c in close_matches]),
            'extra_in_test': extra_in_test,
            'total_reference': total_ref,
            'total_test': len(test_set),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def display_comparison_results(self, comparison, test_texts):
        """Display detailed comparison results"""
        # Display test texts
        self.display_test_texts(test_texts)
        
        # Display comparison
        self.comparison_text.delete(1.0, tk.END)
        
        self.comparison_text.insert(tk.END, "📊 LABEL COMPARISON ANALYSIS\n", "header")
        self.comparison_text.insert(tk.END, "=" * 70 + "\n\n")
        
        # Overall accuracy
        accuracy = comparison['accuracy']
        if accuracy >= 90:
            acc_tag = "excellent"
            status = "🟢 EXCELLENT"
        elif accuracy >= 75:
            acc_tag = "good"
            status = "🟡 GOOD"
        elif accuracy >= 50:
            acc_tag = "warning"
            status = "🟠 FAIR"
        else:
            acc_tag = "error"
            status = "🔴 POOR"
        
        self.comparison_text.insert(tk.END, f"OVERALL ACCURACY: {accuracy:.1f}%\n", acc_tag)
        self.comparison_text.insert(tk.END, f"STATUS: {status}\n\n", acc_tag)
        
        # Summary
        self.comparison_text.insert(tk.END, "SUMMARY:\n", "subheader")
        self.comparison_text.insert(tk.END, f"  Reference texts: {comparison['total_reference']}\n")
        self.comparison_text.insert(tk.END, f"  Test texts: {comparison['total_test']}\n")
        self.comparison_text.insert(tk.END, f"  Exact matches: {len(comparison['exact_matches'])}\n", "excellent")
        self.comparison_text.insert(tk.END, f"  Close matches: {len(comparison['close_matches'])}\n", "good")
        self.comparison_text.insert(tk.END, f"  Missing texts: {len(comparison['missing_in_test'])}\n", "error")
        self.comparison_text.insert(tk.END, f"  Extra texts: {len(comparison['extra_in_test'])}\n", "warning")
        self.comparison_text.insert(tk.END, "\n")
        
        # Exact matches
        if comparison['exact_matches']:
            self.comparison_text.insert(tk.END, "✓ EXACT MATCHES:\n", "subheader")
            for text in sorted(comparison['exact_matches']):
                self.comparison_text.insert(tk.END, f"  • {text}\n", "match")
            self.comparison_text.insert(tk.END, "\n")
        
        # Close matches
        if comparison['close_matches']:
            self.comparison_text.insert(tk.END, "≈ CLOSE MATCHES (Similar but not identical):\n", "subheader")
            for match in comparison['close_matches']:
                self.comparison_text.insert(tk.END, f"  Reference: ", "good")
                self.comparison_text.insert(tk.END, f"{match['reference']}\n")
                self.comparison_text.insert(tk.END, f"  Test:      ", "good")
                self.comparison_text.insert(tk.END, f"{match['test']}\n")
                self.comparison_text.insert(tk.END, f"  Similarity: {match['similarity']:.1%}\n", "info")
                self.comparison_text.insert(tk.END, "\n")
        
        # Missing texts
        if comparison['missing_in_test']:
            self.comparison_text.insert(tk.END, "✗ MISSING IN TEST (Present in reference but not found in test):\n", "subheader")
            for text in sorted(comparison['missing_in_test']):
                self.comparison_text.insert(tk.END, f"  • {text}\n", "mismatch")
            self.comparison_text.insert(tk.END, "\n")
        
        # Extra texts
        if comparison['extra_in_test']:
            self.comparison_text.insert(tk.END, "+ EXTRA IN TEST (Found in test but not in reference):\n", "subheader")
            for text in sorted(comparison['extra_in_test']):
                self.comparison_text.insert(tk.END, f"  • {text}\n", "extra")
            self.comparison_text.insert(tk.END, "\n")
        
        # Add to history
        self.comparison_history.append(comparison)
        
        # Update visualization
        self.update_visualization()
    
    def display_image(self, cv_image, label_widget, max_width=450, max_height=350):
        """Display OpenCV image in tkinter label"""
        # Convert BGR to RGB
        image_rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        
        # Resize to fit
        h, w = image_rgb.shape[:2]
        scale = min(max_width/w, max_height/h, 1.0)
        new_w, new_h = int(w*scale), int(h*scale)
        
        image_resized = cv2.resize(image_rgb, (new_w, new_h), interpolation=cv2.INTER_AREA)
        
        # Convert to PhotoImage
        image_pil = Image.fromarray(image_resized)
        photo = ImageTk.PhotoImage(image_pil)
        
        label_widget.config(image=photo, text="")
        label_widget.image = photo  # Keep reference
    
    def previous_test_image(self):
        """Show previous test image"""
        if self.test_images and self.current_test_index > 0:
            self.current_test_index -= 1
            self.display_current_test_image()
    
    def next_test_image(self):
        """Show next test image"""
        if self.test_images and self.current_test_index < len(self.test_images) - 1:
            self.current_test_index += 1
            self.display_current_test_image()
    
    def update_visualization(self):
        """Update comparison visualization"""
        self.fig.clear()
        
        if not self.comparison_history:
            ax = self.fig.add_subplot(111)
            ax.text(0.5, 0.5, 'No comparison data yet\n\nLoad images and run comparison', 
                   ha='center', va='center', fontsize=12)
            ax.axis('off')
            self.canvas.draw()
            return
        
        # Create subplots
        gs = self.fig.add_gridspec(2, 2, hspace=0.3, wspace=0.3)
        
        # Plot 1: Accuracy over time
        ax1 = self.fig.add_subplot(gs[0, :])
        accuracies = [c['accuracy'] for c in self.comparison_history]
        ax1.plot(range(1, len(accuracies)+1), accuracies, marker='o', linewidth=2, color='#1976D2')
        ax1.axhline(y=90, color='green', linestyle='--', alpha=0.5, label='Excellent')
        ax1.axhline(y=75, color='orange', linestyle='--', alpha=0.5, label='Good')
        ax1.axhline(y=50, color='red', linestyle='--', alpha=0.5, label='Fair')
        ax1.set_xlabel('Test Number')
        ax1.set_ylabel('Accuracy (%)')
        ax1.set_title('Accuracy Trends')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(0, 100)
        
        # Plot 2: Latest comparison breakdown
        if self.comparison_history:
            latest = self.comparison_history[-1]
            ax2 = self.fig.add_subplot(gs[1, 0])
            
            categories = ['Exact\nMatches', 'Close\nMatches', 'Missing', 'Extra']
            values = [
                len(latest['exact_matches']),
                len(latest['close_matches']),
                len(latest['missing_in_test']),
                len(latest['extra_in_test'])
            ]
            colors = ['#4CAF50', '#8BC34A', '#F44336', '#FF9800']
            
            ax2.bar(categories, values, color=colors, alpha=0.7)
            ax2.set_ylabel('Count')
            ax2.set_title('Latest Comparison Breakdown')
            ax2.grid(True, alpha=0.3, axis='y')
            
            # Plot 3: Average statistics
            ax3 = self.fig.add_subplot(gs[1, 1])
            
            avg_accuracy = np.mean([c['accuracy'] for c in self.comparison_history])
            avg_missing = np.mean([len(c['missing_in_test']) for c in self.comparison_history])
            avg_extra = np.mean([len(c['extra_in_test']) for c in self.comparison_history])
            
            stats_text = f"Average Statistics\n\n"
            stats_text += f"Avg Accuracy: {avg_accuracy:.1f}%\n"
            stats_text += f"Avg Missing: {avg_missing:.1f}\n"
            stats_text += f"Avg Extra: {avg_extra:.1f}\n"
            stats_text += f"\nTotal Tests: {len(self.comparison_history)}"
            
            ax3.text(0.5, 0.5, stats_text, ha='center', va='center', 
                    fontsize=10, bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax3.axis('off')
        
        self.canvas.draw()
    
    def export_report(self):
        """Export detailed comparison report"""
        if not self.comparison_history:
            messagebox.showwarning("Warning", "No comparison data to export")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Export Report",
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"),
                ("JSON files", "*.json"),
                ("CSV files", "*.csv"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                if file_path.endswith('.json'):
                    self.export_json_report(file_path)
                elif file_path.endswith('.csv'):
                    self.export_csv_report(file_path)
                else:
                    self.export_text_report(file_path)
                
                messagebox.showinfo("Success", f"Report exported to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export report: {e}")
    
    def export_text_report(self, file_path):
        """Export text report"""
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("ADVANCED LABEL INSPECTION SYSTEM - DETAILED REPORT\n")
            f.write("=" * 80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("REFERENCE LABEL:\n")
            f.write(f"  Path: {self.reference_image_path}\n")
            f.write(f"  Texts extracted: {len(self.reference_texts)}\n\n")
            
            f.write("REFERENCE TEXTS:\n")
            for i, item in enumerate(self.reference_texts, 1):
                f.write(f"  {i}. {item['text']} (conf: {item['confidence']:.2f})\n")
            
            f.write("\n" + "=" * 80 + "\n\n")
            
            f.write(f"TOTAL TEST IMAGES: {len(self.test_images)}\n\n")
            
            for i, test in enumerate(self.test_images, 1):
                if test['comparison_result']:
                    comp = test['comparison_result']
                    f.write(f"TEST IMAGE #{i}:\n")
                    f.write(f"  Path: {test['path']}\n")
                    f.write(f"  Accuracy: {comp['accuracy']:.1f}%\n")
                    f.write(f"  Exact matches: {len(comp['exact_matches'])}\n")
                    f.write(f"  Close matches: {len(comp['close_matches'])}\n")
                    f.write(f"  Missing: {len(comp['missing_in_test'])}\n")
                    f.write(f"  Extra: {len(comp['extra_in_test'])}\n\n")
            
            if self.comparison_history:
                f.write("\nOVERALL STATISTICS:\n")
                avg_accuracy = np.mean([c['accuracy'] for c in self.comparison_history])
                f.write(f"  Average Accuracy: {avg_accuracy:.1f}%\n")
                f.write(f"  Total Comparisons: {len(self.comparison_history)}\n")
    
    def export_json_report(self, file_path):
        """Export JSON report"""
        report = {
            'generated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'reference': {
                'path': self.reference_image_path,
                'texts': [{'text': t['text'], 'confidence': t['confidence']} for t in self.reference_texts]
            },
            'tests': [],
            'statistics': {
                'total_tests': len(self.comparison_history),
                'average_accuracy': np.mean([c['accuracy'] for c in self.comparison_history]) if self.comparison_history else 0
            }
        }
        
        for test in self.test_images:
            if test['comparison_result']:
                comp = test['comparison_result']
                report['tests'].append({
                    'path': test['path'],
                    'accuracy': comp['accuracy'],
                    'exact_matches': list(comp['exact_matches']),
                    'missing': list(comp['missing_in_test']),
                    'extra': list(comp['extra_in_test'])
                })
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
    
    def export_csv_report(self, file_path):
        """Export CSV report"""
        data = []
        for i, test in enumerate(self.test_images, 1):
            if test['comparison_result']:
                comp = test['comparison_result']
                data.append({
                    'Test_Number': i,
                    'File_Path': test['path'],
                    'Accuracy': comp['accuracy'],
                    'Exact_Matches': len(comp['exact_matches']),
                    'Close_Matches': len(comp['close_matches']),
                    'Missing': len(comp['missing_in_test']),
                    'Extra': len(comp['extra_in_test']),
                    'Timestamp': comp['timestamp']
                })
        
        df = pd.DataFrame(data)
        df.to_csv(file_path, index=False)
    
    def copy_results(self):
        """Copy results to clipboard"""
        if not self.comparison_history:
            messagebox.showwarning("Warning", "No results to copy")
            return
        
        latest = self.comparison_history[-1]
        text = f"Accuracy: {latest['accuracy']:.1f}%\n"
        text += f"Exact: {len(latest['exact_matches'])}, "
        text += f"Close: {len(latest['close_matches'])}, "
        text += f"Missing: {len(latest['missing_in_test'])}, "
        text += f"Extra: {len(latest['extra_in_test'])}"
        
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("Success", "Results copied to clipboard")
    
    def clear_reference(self):
        """Clear reference data"""
        if messagebox.askyesno("Confirm", "Clear reference label data?"):
            self.reference_image = None
            self.reference_texts = []
            self.reference_image_path = None
            self.ref_image_label.config(image="", text="No reference image loaded\n\nClick 'Load Reference Image'")
            self.ref_text_display.delete(1.0, tk.END)
            self.ref_stats_var.set("Status: No reference loaded")
    
    def clear_history(self):
        """Clear comparison history"""
        if messagebox.askyesno("Confirm", "Clear all comparison history?"):
            self.comparison_history.clear()
            self.comparison_text.delete(1.0, tk.END)
            self.update_visualization()
    
    def on_closing(self):
        """Handle application closing"""
        self.root.destroy()


def main():
    root = tk.Tk()
    app = AdvancedLabelInspector(root)
    root.mainloop()


if __name__ == "__main__":
    main()
