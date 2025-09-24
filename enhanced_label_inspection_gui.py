import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import cv2
import numpy as np
from PIL import Image, ImageTk
import threading
import time
from paddleocr import PaddleOCR
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
import pandas as pd
from difflib import SequenceMatcher
import os
from advanced_ocr import AdvancedOCR
import config


class EnhancedLabelInspectionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Enhanced Label Inspection System with Advanced OCR")
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        
        # Initialize variables
        self.correct_labels = []
        self.detected_labels = []
        self.accuracy_history = []
        self.camera = None
        self.camera_running = False
        self.current_frame = None
        self.frame_counter = 0
        
        # Initialize Advanced OCR
        self.ocr_engine = AdvancedOCR()
        
        # Create GUI layout
        self.setup_gui()
        
        # Start the GUI
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_gui(self):
        """Create the main GUI layout"""
        # Create main notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create tabs
        self.setup_input_tab()
        self.setup_detection_tab()
        self.setup_analysis_tab()
        self.setup_settings_tab()
        
    def setup_input_tab(self):
        """Setup the correct labels input tab"""
        self.input_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.input_frame, text="📝 Correct Labels")
        
        # Title
        title_label = ttk.Label(self.input_frame, text="Input Correct Labels", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Input methods frame
        input_methods_frame = ttk.LabelFrame(self.input_frame, text="Input Methods")
        input_methods_frame.pack(fill="x", padx=20, pady=10)
        
        # Manual input
        manual_frame = ttk.Frame(input_methods_frame)
        manual_frame.pack(fill="x", pady=5)
        
        ttk.Label(manual_frame, text="Manual Input:").pack(anchor="w")
        entry_frame = ttk.Frame(manual_frame)
        entry_frame.pack(fill="x", pady=2)
        
        self.manual_entry = ttk.Entry(entry_frame, width=50, font=("Arial", 10))
        self.manual_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.manual_entry.bind("<Return>", lambda e: self.add_manual_label())
        
        ttk.Button(entry_frame, text="Add Label", 
                  command=self.add_manual_label).pack(side="right")
        
        # File input
        file_frame = ttk.Frame(input_methods_frame)
        file_frame.pack(fill="x", pady=5)
        
        ttk.Button(file_frame, text="📁 Load from Text File", 
                  command=self.load_labels_from_file).pack(side="left", padx=(0, 10))
        ttk.Button(file_frame, text="🖼️ Extract from Image", 
                  command=self.extract_labels_from_image).pack(side="left")
        
        # Current labels display
        labels_frame = ttk.LabelFrame(self.input_frame, text="Current Correct Labels")
        labels_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Listbox with scrollbar
        listbox_frame = ttk.Frame(labels_frame)
        listbox_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.labels_listbox = tk.Listbox(listbox_frame, height=12, font=("Consolas", 10))
        scrollbar_v = ttk.Scrollbar(listbox_frame, orient="vertical", 
                                   command=self.labels_listbox.yview)
        scrollbar_h = ttk.Scrollbar(listbox_frame, orient="horizontal",
                                   command=self.labels_listbox.xview)
        
        self.labels_listbox.config(yscrollcommand=scrollbar_v.set, 
                                  xscrollcommand=scrollbar_h.set)
        
        # Grid layout for scrollbars
        self.labels_listbox.grid(row=0, column=0, sticky="nsew")
        scrollbar_v.grid(row=0, column=1, sticky="ns")
        scrollbar_h.grid(row=1, column=0, sticky="ew")
        
        listbox_frame.grid_rowconfigure(0, weight=1)
        listbox_frame.grid_columnconfigure(0, weight=1)
        
        # Control buttons
        control_frame = ttk.Frame(labels_frame)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(control_frame, text="🗑️ Remove Selected", 
                  command=self.remove_selected_label).pack(side="left", padx=(0, 10))
        ttk.Button(control_frame, text="🧹 Clear All", 
                  command=self.clear_all_labels).pack(side="left", padx=(0, 10))
        
        # Label count
        self.label_count_var = tk.StringVar(value="Labels: 0")
        ttk.Label(control_frame, textvariable=self.label_count_var).pack(side="right")
        
    def setup_detection_tab(self):
        """Setup the real-time detection tab"""
        self.detection_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.detection_frame, text="📹 Real-time Detection")
        
        # Title
        title_label = ttk.Label(self.detection_frame, text="Real-time Label Detection with Advanced OCR", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Camera controls
        camera_controls = ttk.LabelFrame(self.detection_frame, text="Camera Controls")
        camera_controls.pack(fill="x", padx=20, pady=5)
        
        controls_row1 = ttk.Frame(camera_controls)
        controls_row1.pack(fill="x", padx=10, pady=5)
        
        self.start_camera_btn = ttk.Button(controls_row1, text="▶️ Start Camera", 
                                         command=self.start_camera)
        self.start_camera_btn.pack(side="left", padx=(0, 10))
        
        self.stop_camera_btn = ttk.Button(controls_row1, text="⏹️ Stop Camera", 
                                        command=self.stop_camera, state="disabled")
        self.stop_camera_btn.pack(side="left", padx=(0, 10))
        
        ttk.Button(controls_row1, text="📸 Capture Frame", 
                  command=self.capture_frame).pack(side="left", padx=(0, 10))
        
        ttk.Button(controls_row1, text="📁 Load Image", 
                  command=self.load_image_for_detection).pack(side="left", padx=(0, 10))
        
        # Processing controls
        controls_row2 = ttk.Frame(camera_controls)
        controls_row2.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(controls_row2, text="Confidence Threshold:").pack(side="left")
        self.confidence_var = tk.DoubleVar(value=config.OCR_CONFIDENCE_THRESHOLD)
        confidence_scale = ttk.Scale(controls_row2, from_=0.1, to=1.0, 
                                   variable=self.confidence_var, orient="horizontal", length=200)
        confidence_scale.pack(side="left", padx=10)
        
        self.confidence_label = ttk.Label(controls_row2, text=f"{config.OCR_CONFIDENCE_THRESHOLD}")
        self.confidence_label.pack(side="left", padx=(5, 20))
        self.confidence_var.trace("w", self.update_confidence_label)
        
        # OCR Engine selection
        ttk.Label(controls_row2, text="OCR Mode:").pack(side="left")
        self.ocr_mode_var = tk.StringVar(value="Advanced")
        ocr_combo = ttk.Combobox(controls_row2, textvariable=self.ocr_mode_var, 
                                values=["Advanced", "PaddleOCR Only", "Fast"], 
                                state="readonly", width=15)
        ocr_combo.pack(side="left", padx=10)
        
        # Main detection area
        detection_area = ttk.Frame(self.detection_frame)
        detection_area.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Camera feed
        camera_frame = ttk.LabelFrame(detection_area, text="📷 Camera Feed / Image")
        camera_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.camera_label = ttk.Label(camera_frame, text="No camera feed\n\nClick 'Start Camera' or 'Load Image'", 
                                     font=("Arial", 12), background="#f0f0f0")
        self.camera_label.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Detection results
        results_frame = ttk.LabelFrame(detection_area, text="🔍 Detection Results")
        results_frame.pack(side="right", fill="both", expand=True)
        
        # Detected text display with enhanced formatting
        text_frame = ttk.Frame(results_frame)
        text_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.detected_text = scrolledtext.ScrolledText(text_frame, height=15, width=45, 
                                                      font=("Consolas", 10), wrap=tk.WORD)
        self.detected_text.pack(fill="both", expand=True)
        
        # Configure text tags for color highlighting
        self.configure_text_tags()
        
        # Real-time stats
        stats_frame = ttk.Frame(results_frame)
        stats_frame.pack(fill="x", padx=10, pady=5)
        
        self.stats_var = tk.StringVar(value="Ready for detection...")
        stats_label = ttk.Label(stats_frame, textvariable=self.stats_var, font=("Arial", 9))
        stats_label.pack(anchor="w")
        
    def setup_analysis_tab(self):
        """Setup the analysis and visualization tab"""
        self.analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analysis_frame, text="📊 Analysis & Results")
        
        # Title
        title_label = ttk.Label(self.analysis_frame, text="Label Accuracy Analysis & Reporting", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Analysis controls
        control_frame = ttk.LabelFrame(self.analysis_frame, text="Analysis Controls")
        control_frame.pack(fill="x", padx=20, pady=5)
        
        controls_inner = ttk.Frame(control_frame)
        controls_inner.pack(padx=10, pady=10)
        
        ttk.Button(controls_inner, text="🔄 Compare Labels", 
                  command=self.compare_labels).pack(side="left", padx=(0, 10))
        ttk.Button(controls_inner, text="📋 Generate Report", 
                  command=self.generate_report).pack(side="left", padx=(0, 10))
        ttk.Button(controls_inner, text="💾 Export Results", 
                  command=self.export_results).pack(side="left", padx=(0, 10))
        ttk.Button(controls_inner, text="🧹 Clear History", 
                  command=self.clear_history).pack(side="left")
        
        # Results area
        results_area = ttk.Frame(self.analysis_frame)
        results_area.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Comparison results
        comparison_frame = ttk.LabelFrame(results_area, text="📈 Comparison Results")
        comparison_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.comparison_text = scrolledtext.ScrolledText(comparison_frame, height=22, 
                                                        font=("Consolas", 9), wrap=tk.WORD)
        self.comparison_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Configure text tags for color highlighting in comparison text
        self.configure_comparison_text_tags()
        
        # Visualization area
        viz_frame = ttk.LabelFrame(results_area, text="📊 Accuracy Visualization")
        viz_frame.pack(side="right", fill="both", expand=True)
        
        # Matplotlib figure
        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(6, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, viz_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        
        plt.tight_layout()
        
    def setup_settings_tab(self):
        """Setup the settings and configuration tab"""
        self.settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.settings_frame, text="⚙️ Settings")
        
        # Title
        title_label = ttk.Label(self.settings_frame, text="Application Settings & Configuration", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # OCR Settings
        ocr_settings_frame = ttk.LabelFrame(self.settings_frame, text="OCR Configuration")
        ocr_settings_frame.pack(fill="x", padx=20, pady=10)
        
        # Max results setting
        max_results_frame = ttk.Frame(ocr_settings_frame)
        max_results_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(max_results_frame, text="Max OCR Results:").pack(side="left")
        self.max_results_var = tk.IntVar(value=config.OCR_MAX_RESULTS)
        max_results_scale = ttk.Scale(max_results_frame, from_=5, to=50, 
                                     variable=self.max_results_var, orient="horizontal", length=200)
        max_results_scale.pack(side="left", padx=10)
        
        self.max_results_label = ttk.Label(max_results_frame, text=str(config.OCR_MAX_RESULTS))
        self.max_results_label.pack(side="left")
        self.max_results_var.trace("w", self.update_max_results_label)
        
        # Similarity threshold
        similarity_frame = ttk.Frame(ocr_settings_frame)
        similarity_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(similarity_frame, text="Text Similarity Threshold:").pack(side="left")
        self.similarity_var = tk.DoubleVar(value=config.SIMILARITY_THRESHOLD)
        similarity_scale = ttk.Scale(similarity_frame, from_=0.1, to=1.0, 
                                   variable=self.similarity_var, orient="horizontal", length=200)
        similarity_scale.pack(side="left", padx=10)
        
        self.similarity_label = ttk.Label(similarity_frame, text=str(config.SIMILARITY_THRESHOLD))
        self.similarity_label.pack(side="left")
        self.similarity_var.trace("w", self.update_similarity_label)
        
        # Camera Settings
        camera_settings_frame = ttk.LabelFrame(self.settings_frame, text="Camera Configuration")
        camera_settings_frame.pack(fill="x", padx=20, pady=10)
        
        # Camera index
        camera_index_frame = ttk.Frame(camera_settings_frame)
        camera_index_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(camera_index_frame, text="Camera Index:").pack(side="left")
        self.camera_index_var = tk.IntVar(value=config.CAMERA_INDEX)
        camera_index_spin = ttk.Spinbox(camera_index_frame, from_=0, to=5, 
                                       textvariable=self.camera_index_var, width=10)
        camera_index_spin.pack(side="left", padx=10)
        
        # Processing interval
        interval_frame = ttk.Frame(camera_settings_frame)
        interval_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(interval_frame, text="Frame Processing Interval:").pack(side="left")
        self.interval_var = tk.IntVar(value=config.FRAME_PROCESSING_INTERVAL)
        interval_scale = ttk.Scale(interval_frame, from_=1, to=60, 
                                 variable=self.interval_var, orient="horizontal", length=200)
        interval_scale.pack(side="left", padx=10)
        
        self.interval_label = ttk.Label(interval_frame, text=str(config.FRAME_PROCESSING_INTERVAL))
        self.interval_label.pack(side="left")
        self.interval_var.trace("w", self.update_interval_label)
        
        # System Info
        info_frame = ttk.LabelFrame(self.settings_frame, text="System Information")
        info_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        info_text = scrolledtext.ScrolledText(info_frame, height=10, font=("Consolas", 9))
        info_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Display system info
        system_info = self.get_system_info()
        info_text.insert(tk.END, system_info)
        info_text.config(state="disabled")
        
    def get_system_info(self):
        """Get system information"""
        info = []
        info.append("LABEL INSPECTION SYSTEM - SYSTEM INFORMATION")
        info.append("=" * 60)
        
        # Python info
        import sys
        info.append(f"Python Version: {sys.version}")
        info.append(f"Platform: {sys.platform}")
        
        # OpenCV info
        info.append(f"OpenCV Version: {cv2.__version__}")
        
        # OCR engines
        info.append("\nOCR ENGINES STATUS:")
        if self.ocr_engine.paddle_ocr:
            info.append("✅ PaddleOCR: Available")
        else:
            info.append("❌ PaddleOCR: Not Available")
            
        if self.ocr_engine.easy_reader:
            info.append("✅ EasyOCR: Available")
        else:
            info.append("❌ EasyOCR: Not Available")
            
        if self.ocr_engine.tesseract_available:
            info.append("✅ Tesseract: Available")
        else:
            info.append("❌ Tesseract: Not Available")
        
        # Camera info
        info.append(f"\nCamera Index: {config.CAMERA_INDEX}")
        info.append(f"Camera Resolution: {config.CAMERA_WIDTH}x{config.CAMERA_HEIGHT}")
        
        # Configuration
        info.append(f"\nCONFIGURATION:")
        info.append(f"Confidence Threshold: {config.OCR_CONFIDENCE_THRESHOLD}")
        info.append(f"Max OCR Results: {config.OCR_MAX_RESULTS}")
        info.append(f"Similarity Threshold: {config.SIMILARITY_THRESHOLD}")
        
        return "\n".join(info)
    
    def configure_text_tags(self):
        """Configure color tags for detected text display"""
        # High confidence - green
        self.detected_text.tag_configure("high_conf", foreground="#2E8B57", font=("Consolas", 10, "bold"))
        # Medium confidence - orange  
        self.detected_text.tag_configure("medium_conf", foreground="#FF8C00", font=("Consolas", 10))
        # Low confidence - red
        self.detected_text.tag_configure("low_conf", foreground="#DC143C", font=("Consolas", 10))
        # Header style
        self.detected_text.tag_configure("header", foreground="#4169E1", font=("Consolas", 11, "bold"))
        # Engine info
        self.detected_text.tag_configure("engine_info", foreground="#6A5ACD", font=("Consolas", 9))
    
    def configure_comparison_text_tags(self):
        """Configure color tags for comparison results display"""
        # Excellent match - dark green
        self.comparison_text.tag_configure("excellent", foreground="#006400", font=("Consolas", 10, "bold"))
        # Good match - green
        self.comparison_text.tag_configure("good", foreground="#228B22", font=("Consolas", 10))
        # Fair match - orange
        self.comparison_text.tag_configure("fair", foreground="#FF8C00", font=("Consolas", 10))
        # Poor match - red
        self.comparison_text.tag_configure("poor", foreground="#DC143C", font=("Consolas", 10, "bold"))
        
        # Correct labels - blue
        self.comparison_text.tag_configure("correct", foreground="#0000CD", font=("Consolas", 10, "bold"))
        # Detected labels - purple
        self.comparison_text.tag_configure("detected", foreground="#8B008B", font=("Consolas", 10, "bold"))
        
        # Mismatch highlighting
        self.comparison_text.tag_configure("mismatch_char", background="#FFE4E1", foreground="#8B0000", font=("Consolas", 10, "bold"))
        self.comparison_text.tag_configure("match_char", background="#F0FFF0", foreground="#006400", font=("Consolas", 10))
        
        # Headers
        self.comparison_text.tag_configure("header", foreground="#4169E1", font=("Consolas", 12, "bold"))
        self.comparison_text.tag_configure("subheader", foreground="#483D8B", font=("Consolas", 11, "bold"))
        
        # Statistics
        self.comparison_text.tag_configure("stats", foreground="#2F4F4F", font=("Consolas", 10, "bold"))
        # Success indicators
        self.comparison_text.tag_configure("success", foreground="#228B22", font=("Consolas", 10, "bold"))
        # Warning indicators  
        self.comparison_text.tag_configure("warning", foreground="#FF6347", font=("Consolas", 10, "bold"))
        
    def add_manual_label(self):
        """Add manually entered label"""
        label = self.manual_entry.get().strip()
        if label:
            self.correct_labels.append(label)
            self.labels_listbox.insert(tk.END, f"{len(self.correct_labels):02d}. {label}")
            self.manual_entry.delete(0, tk.END)
            self.update_label_count()
            print(f"Added label: {label}")
        
    def update_label_count(self):
        """Update the label count display"""
        count = len(self.correct_labels)
        self.label_count_var.set(f"Labels: {count}")
        
    def load_labels_from_file(self):
        """Load correct labels from a text file"""
        file_path = filedialog.askopenfilename(
            title="Select labels file",
            filetypes=config.SUPPORTED_TEXT_FORMATS
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    labels = [line.strip() for line in file.readlines() if line.strip()]
                    
                    start_index = len(self.correct_labels)
                    self.correct_labels.extend(labels)
                    
                    for i, label in enumerate(labels, start_index + 1):
                        self.labels_listbox.insert(tk.END, f"{i:02d}. {label}")
                    
                    self.update_label_count()
                    
                messagebox.showinfo("Success", f"Loaded {len(labels)} labels from file")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {e}")
    
    def extract_labels_from_image(self):
        """Extract labels from an image using Advanced OCR"""
        file_path = filedialog.askopenfilename(
            title="Select image file",
            filetypes=config.SUPPORTED_IMAGE_FORMATS
        )
        if file_path:
            try:
                # Load image
                image = cv2.imread(file_path)
                if image is None:
                    messagebox.showerror("Error", "Could not load image file")
                    return
                
                # Use Advanced OCR
                results = self.ocr_engine.extract_labels(
                    image, 
                    confidence_threshold=self.confidence_var.get(),
                    max_results=self.max_results_var.get()
                )
                
                if results:
                    start_index = len(self.correct_labels)
                    extracted_labels = [result['text'] for result in results]
                    self.correct_labels.extend(extracted_labels)
                    
                    for i, label in enumerate(extracted_labels, start_index + 1):
                        self.labels_listbox.insert(tk.END, f"{i:02d}. {label}")
                    
                    self.update_label_count()
                    
                    # Show extraction details
                    details = f"Extracted {len(extracted_labels)} labels:\n\n"
                    for result in results[:10]:  # Show first 10
                        details += f"'{result['text']}' (conf: {result['confidence']:.2f}, engines: {len(result['engines'])})\n"
                    
                    if len(results) > 10:
                        details += f"\n... and {len(results) - 10} more"
                    
                    messagebox.showinfo("Extraction Complete", details)
                else:
                    messagebox.showwarning("Warning", "No text found in the image")
                    
            except Exception as e:
                messagebox.showerror("Error", f"Failed to process image: {e}")
    
    def remove_selected_label(self):
        """Remove selected label from the list"""
        selection = self.labels_listbox.curselection()
        if selection:
            index = selection[0]
            self.labels_listbox.delete(index)
            del self.correct_labels[index]
            
            # Renumber remaining items
            self.labels_listbox.delete(0, tk.END)
            for i, label in enumerate(self.correct_labels, 1):
                self.labels_listbox.insert(tk.END, f"{i:02d}. {label}")
            
            self.update_label_count()
    
    def clear_all_labels(self):
        """Clear all correct labels"""
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all labels?"):
            self.correct_labels.clear()
            self.labels_listbox.delete(0, tk.END)
            self.update_label_count()
    
    def start_camera(self):
        """Start the camera feed"""
        try:
            camera_index = self.camera_index_var.get()
            self.camera = cv2.VideoCapture(camera_index)
            
            if not self.camera.isOpened():
                messagebox.showerror("Error", f"Could not open camera {camera_index}")
                return
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
            
            self.camera_running = True
            self.start_camera_btn.config(state="disabled")
            self.stop_camera_btn.config(state="normal")
            
            # Start camera thread
            self.camera_thread = threading.Thread(target=self.update_camera_feed)
            self.camera_thread.daemon = True
            self.camera_thread.start()
            
            self.stats_var.set("Camera started - processing frames...")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start camera: {e}")
    
    def stop_camera(self):
        """Stop the camera feed"""
        self.camera_running = False
        if self.camera:
            self.camera.release()
            self.camera = None
        
        self.start_camera_btn.config(state="normal")
        self.stop_camera_btn.config(state="disabled")
        self.camera_label.config(image="", text="Camera stopped")
        self.stats_var.set("Camera stopped")
    
    def update_camera_feed(self):
        """Update camera feed in real-time"""
        while self.camera_running and self.camera:
            try:
                ret, frame = self.camera.read()
                if ret:
                    self.current_frame = frame.copy()
                    
                    # Convert frame for display
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frame_resized = cv2.resize(frame_rgb, (config.CAMERA_DISPLAY_WIDTH, config.CAMERA_DISPLAY_HEIGHT))
                    
                    # Convert to PhotoImage
                    image = Image.fromarray(frame_resized)
                    photo = ImageTk.PhotoImage(image)
                    
                    # Update GUI in main thread
                    self.root.after(0, self.update_camera_display, photo)
                    
                    # Process frame for OCR (at specified interval)
                    self.frame_counter += 1
                    if self.frame_counter % self.interval_var.get() == 0:
                        self.process_frame_ocr(frame)
                
                time.sleep(0.03)  # ~30 FPS
                
            except Exception as e:
                print(f"Camera update error: {e}")
                break
    
    def update_camera_display(self, photo):
        """Update camera display in main thread"""
        self.camera_label.config(image=photo, text="")
        self.camera_label.image = photo  # Keep a reference
    
    def process_frame_ocr(self, frame):
        """Process current frame with Advanced OCR"""
        try:
            # Choose OCR mode
            ocr_mode = self.ocr_mode_var.get()
            
            if ocr_mode == "Fast":
                # Use only PaddleOCR for speed
                results = self.ocr_engine.extract_text_paddle(
                    frame, self.confidence_var.get()
                )
                detected_text = [f"{r['text']} ({r['confidence']:.2f})" for r in results]
            else:
                # Use Advanced OCR
                results = self.ocr_engine.extract_labels(
                    frame, 
                    confidence_threshold=self.confidence_var.get(),
                    max_results=self.max_results_var.get()
                )
                detected_text = [f"{r['text']} ({r['confidence']:.2f}, {len(r['engines'])} engines)" 
                               for r in results]
            
            # Update detected text display in main thread
            self.root.after(0, self.update_detected_text_realtime, detected_text, results)
            
        except Exception as e:
            print(f"OCR processing error: {e}")
    
    def update_detected_text_realtime(self, detected_text, results):
        """Update detected text display for real-time processing"""
        self.detected_text.delete(1.0, tk.END)
        
        # Header with styling
        timestamp = time.strftime("%H:%M:%S")
        self.detected_text.insert(tk.END, f"🔍 REAL-TIME DETECTION [{timestamp}]\n", "header")
        self.detected_text.insert(tk.END, "=" * 45 + "\n\n")
        
        if detected_text:
            self.detected_text.insert(tk.END, f"Detected {len(detected_text)} labels:\n\n")
            
            for i, (text_display, result) in enumerate(zip(detected_text, results), 1):
                confidence = result['confidence']
                
                # Color code based on confidence
                if confidence >= 0.8:
                    conf_tag = "high_conf"
                    icon = "🟢"
                elif confidence >= 0.6:
                    conf_tag = "medium_conf"  
                    icon = "🟡"
                else:
                    conf_tag = "low_conf"
                    icon = "🔴"
                
                # Insert with color formatting
                self.detected_text.insert(tk.END, f"{i:2d}. {icon} ")
                self.detected_text.insert(tk.END, f"{result['text']}", conf_tag)
                self.detected_text.insert(tk.END, f" ({confidence:.2f})\n")
                
                # Add engine info with different color
                engine_info = f"    Engines: {len(result['engines'])}"
                self.detected_text.insert(tk.END, engine_info + "\n", "engine_info")
                
            # Store results for comparison
            self.detected_labels = [r['text'] for r in results] if results else []
            
            # Auto-compare if we have correct labels
            if self.correct_labels and self.detected_labels:
                self.root.after(100, self.compare_labels_auto)
                
        else:
            self.detected_text.insert(tk.END, "No labels detected in current frame", "warning")
        
        # Update stats
        self.stats_var.set(f"Frame {self.frame_counter} - Detected: {len(detected_text)} labels")
    
    def capture_frame(self):
        """Capture current frame and process with OCR"""
        if self.current_frame is not None:
            self.process_single_frame(self.current_frame)
        else:
            messagebox.showwarning("Warning", "No camera feed available")
    
    def load_image_for_detection(self):
        """Load an image file for detection"""
        file_path = filedialog.askopenfilename(
            title="Select image file",
            filetypes=config.SUPPORTED_IMAGE_FORMATS
        )
        if file_path:
            try:
                image = cv2.imread(file_path)
                if image is None:
                    messagebox.showerror("Error", "Could not load image file")
                    return
                    
                self.process_single_frame(image)
                
                # Display image
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                image_resized = cv2.resize(image_rgb, (config.CAMERA_DISPLAY_WIDTH, config.CAMERA_DISPLAY_HEIGHT))
                image_pil = Image.fromarray(image_resized)
                photo = ImageTk.PhotoImage(image_pil)
                self.camera_label.config(image=photo, text="")
                self.camera_label.image = photo
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {e}")
    
    def process_single_frame(self, frame):
        """Process a single frame/image with Advanced OCR"""        
        try:
            # Use Advanced OCR
            results = self.ocr_engine.extract_labels(
                frame, 
                confidence_threshold=self.confidence_var.get(),
                max_results=self.max_results_var.get()
            )
            
            self.detected_labels = [result['text'] for result in results]
            
            # Update display
            self.update_detected_text_single(results)
            
            # Auto-compare if we have correct labels
            if self.correct_labels and self.detected_labels:
                self.compare_labels()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to process frame: {e}")
    
    def update_detected_text_single(self, results):
        """Update detected text display for single frame processing"""
        self.detected_text.delete(1.0, tk.END)
        
        # Header with styling
        timestamp = time.strftime("%H:%M:%S")
        self.detected_text.insert(tk.END, f"📸 FRAME ANALYSIS [{timestamp}]\n", "header")
        self.detected_text.insert(tk.END, "=" * 45 + "\n\n")
        
        if results:
            self.detected_text.insert(tk.END, f"Detected {len(results)} labels:\n\n")
            
            for i, result in enumerate(results, 1):
                confidence = result['confidence']
                
                # Color code based on confidence
                if confidence >= 0.8:
                    conf_tag = "high_conf"
                    icon = "🟢"
                elif confidence >= 0.6:
                    conf_tag = "medium_conf"
                    icon = "🟡"
                else:
                    conf_tag = "low_conf"
                    icon = "🔴"
                
                # Insert main text with color formatting
                self.detected_text.insert(tk.END, f"{i:2d}. {icon} ")
                self.detected_text.insert(tk.END, f"{result['text']}\n", conf_tag)
                
                # Add detailed info with different colors
                self.detected_text.insert(tk.END, f"    Confidence: {confidence:.2f}\n", "engine_info")
                
                engines_str = ", ".join(result['engines']) if result['engines'] else "Unknown"
                self.detected_text.insert(tk.END, f"    Engines: {engines_str}\n", "engine_info")
                self.detected_text.insert(tk.END, f"    Agreement: {result['agreement']}/multiple\n\n", "engine_info")
        else:
            self.detected_text.insert(tk.END, "No labels detected in the image", "warning")
        
        # Update stats
        self.stats_var.set(f"Single frame processed - Detected: {len(results)} labels")
    
    def compare_labels(self):
        """Compare detected labels with correct labels"""
        return self._compare_labels_internal(auto_mode=False)
    
    def compare_labels_auto(self):
        """Auto-compare for real-time processing"""
        return self._compare_labels_internal(auto_mode=True)
    
    def _compare_labels_internal(self, auto_mode=False):
        """Internal comparison logic"""
        if not self.correct_labels:
            if not auto_mode:
                messagebox.showwarning("Warning", "No correct labels to compare with")
            return None
            
        if not self.detected_labels:
            if not auto_mode:
                messagebox.showwarning("Warning", "No detected labels to compare")
            return None
        
        # Clear previous results (only for manual comparison)
        if not auto_mode:
            self.comparison_text.delete(1.0, tk.END)
        
        # Calculate similarity scores
        results = []
        total_score = 0
        
        if not auto_mode:
            self.comparison_text.insert(tk.END, "📊 LABEL COMPARISON ANALYSIS\n", "header")
            self.comparison_text.insert(tk.END, "=" * 50 + "\n", "header")
            self.comparison_text.insert(tk.END, f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n", "stats")
        
        for i, correct_label in enumerate(self.correct_labels):
            best_match = ""
            best_score = 0
            
            for detected_label in self.detected_labels:
                score = SequenceMatcher(None, correct_label.lower(), 
                                      detected_label.lower()).ratio()
                if score > best_score:
                    best_score = score
                    best_match = detected_label
            
            results.append({
                'correct': correct_label,
                'detected': best_match,
                'score': best_score
            })
            
            total_score += best_score
            
            # Display individual comparison with enhanced formatting (only for manual mode)
            if not auto_mode:
                self.comparison_text.insert(tk.END, f"Label {i+1:2d}:\n", "subheader")
                
                # Display correct label
                self.comparison_text.insert(tk.END, "  ✓ Correct:  '", "stats")
                self.comparison_text.insert(tk.END, correct_label, "correct")
                self.comparison_text.insert(tk.END, "'\n", "stats")
                
                # Display detected label
                self.comparison_text.insert(tk.END, "  🔍 Detected: '", "stats")
                self.comparison_text.insert(tk.END, best_match, "detected")
                self.comparison_text.insert(tk.END, "'\n", "stats")
                
                # Add character-level comparison
                self.display_character_comparison(correct_label, best_match)
                
                # Display similarity score
                self.comparison_text.insert(tk.END, f"  📊 Similarity: {best_score:.1%}\n", "stats")
                
                # Status with color coding
                if best_score >= config.EXCELLENT_THRESHOLD:
                    status = "🟢 EXCELLENT"
                    status_tag = "excellent"
                elif best_score >= config.GOOD_THRESHOLD:
                    status = "🟡 GOOD"
                    status_tag = "good"
                elif best_score >= config.FAIR_THRESHOLD:
                    status = "🟠 FAIR"
                    status_tag = "fair"
                else:
                    status = "🔴 POOR"
                    status_tag = "poor"
                
                self.comparison_text.insert(tk.END, f"  Status: ", "stats")
                self.comparison_text.insert(tk.END, status, status_tag)
                self.comparison_text.insert(tk.END, "\n\n")
        
        # Overall accuracy
        overall_accuracy = total_score / len(self.correct_labels) if self.correct_labels else 0
        self.accuracy_history.append(overall_accuracy)
        
        if not auto_mode:
            self.comparison_text.insert(tk.END, "=" * 50 + "\n", "header")
            
            # Overall accuracy with color coding
            accuracy_text = f"📈 OVERALL ACCURACY: {overall_accuracy:.1%}"
            if overall_accuracy >= config.EXCELLENT_THRESHOLD:
                self.comparison_text.insert(tk.END, accuracy_text + "\n", "excellent")
            elif overall_accuracy >= config.GOOD_THRESHOLD:
                self.comparison_text.insert(tk.END, accuracy_text + "\n", "good")
            elif overall_accuracy >= config.FAIR_THRESHOLD:
                self.comparison_text.insert(tk.END, accuracy_text + "\n", "fair")
            else:
                self.comparison_text.insert(tk.END, accuracy_text + "\n", "poor")
            
            self.comparison_text.insert(tk.END, f"📝 Total Labels: {len(self.correct_labels)}\n", "stats")
            self.comparison_text.insert(tk.END, f"🔍 Detected Labels: {len(self.detected_labels)}\n", "stats")
            
            # Performance rating with enhanced styling
            if overall_accuracy >= config.EXCELLENT_THRESHOLD:
                rating = "🟢 EXCELLENT PERFORMANCE"
                rating_tag = "excellent"
            elif overall_accuracy >= config.GOOD_THRESHOLD:
                rating = "🟡 GOOD PERFORMANCE"
                rating_tag = "good"
            elif overall_accuracy >= config.FAIR_THRESHOLD:
                rating = "🟠 FAIR PERFORMANCE"
                rating_tag = "fair"
            else:
                rating = "🔴 NEEDS IMPROVEMENT"
                rating_tag = "poor"
            
            self.comparison_text.insert(tk.END, f"🎯 Rating: ", "stats")
            self.comparison_text.insert(tk.END, rating, rating_tag)
            self.comparison_text.insert(tk.END, "\n")
            
            # Add mismatch summary
            self.display_mismatch_summary(results)
        
        # Update visualization
        self.update_accuracy_charts()
        
        return overall_accuracy
    
    def display_character_comparison(self, correct, detected):
        """Display character-level comparison with highlighting"""
        self.comparison_text.insert(tk.END, "  🔤 Character Analysis:\n", "stats")
        
        # Use SequenceMatcher to find matching blocks
        matcher = SequenceMatcher(None, correct, detected)
        
        # Display correct string with highlighting
        self.comparison_text.insert(tk.END, "     Correct:  ", "stats")
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            text_part = correct[i1:i2]
            if tag == 'equal':
                self.comparison_text.insert(tk.END, text_part, "match_char")
            else:
                self.comparison_text.insert(tk.END, text_part, "mismatch_char")
        self.comparison_text.insert(tk.END, "\n")
        
        # Display detected string with highlighting
        self.comparison_text.insert(tk.END, "     Detected: ", "stats")
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            text_part = detected[j1:j2]
            if tag == 'equal':
                self.comparison_text.insert(tk.END, text_part, "match_char")
            else:
                self.comparison_text.insert(tk.END, text_part, "mismatch_char")
        self.comparison_text.insert(tk.END, "\n")
        
        # Show differences
        differences = []
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'delete':
                differences.append(f"Missing: '{correct[i1:i2]}'")
            elif tag == 'insert':
                differences.append(f"Extra: '{detected[j1:j2]}'")
            elif tag == 'replace':
                differences.append(f"Changed: '{correct[i1:i2]}' → '{detected[j1:j2]}'")
        
        if differences:
            self.comparison_text.insert(tk.END, "     Issues:   ", "stats")
            self.comparison_text.insert(tk.END, " | ".join(differences[:3]), "warning")  # Show first 3
            if len(differences) > 3:
                self.comparison_text.insert(tk.END, f" (+{len(differences)-3} more)", "warning")
            self.comparison_text.insert(tk.END, "\n")
    
    def display_mismatch_summary(self, results):
        """Display summary of common mismatch patterns"""
        self.comparison_text.insert(tk.END, "\n" + "=" * 50 + "\n", "header")
        self.comparison_text.insert(tk.END, "🔍 MISMATCH ANALYSIS\n", "header")
        self.comparison_text.insert(tk.END, "-" * 30 + "\n")
        
        # Count mismatches by severity
        excellent_count = sum(1 for r in results if r['score'] >= config.EXCELLENT_THRESHOLD)
        good_count = sum(1 for r in results if config.GOOD_THRESHOLD <= r['score'] < config.EXCELLENT_THRESHOLD)
        fair_count = sum(1 for r in results if config.FAIR_THRESHOLD <= r['score'] < config.GOOD_THRESHOLD)
        poor_count = sum(1 for r in results if r['score'] < config.FAIR_THRESHOLD)
        
        self.comparison_text.insert(tk.END, f"🟢 Perfect/Excellent: {excellent_count} labels\n", "excellent")
        self.comparison_text.insert(tk.END, f"🟡 Good matches: {good_count} labels\n", "good")
        self.comparison_text.insert(tk.END, f"🟠 Fair matches: {fair_count} labels\n", "fair")
        self.comparison_text.insert(tk.END, f"🔴 Poor matches: {poor_count} labels\n", "poor")
        
        # Show most problematic labels
        if poor_count > 0:
            self.comparison_text.insert(tk.END, "\n⚠️  Most problematic labels:\n", "warning")
            poor_results = [r for r in results if r['score'] < config.FAIR_THRESHOLD]
            poor_results.sort(key=lambda x: x['score'])
            
            for i, result in enumerate(poor_results[:3], 1):  # Show worst 3
                self.comparison_text.insert(tk.END, f"  {i}. '{result['correct']}' → '{result['detected']}' ({result['score']:.1%})\n", "poor")
        
        # Common issues detection
        self.detect_common_issues(results)
    
    def detect_common_issues(self, results):
        """Detect and display common OCR issues"""
        self.comparison_text.insert(tk.END, "\n🔧 COMMON ISSUES DETECTED:\n", "subheader")
        
        issues_found = []
        
        for result in results:
            correct = result['correct'].lower()
            detected = result['detected'].lower()
            
            # Check for common OCR errors
            if len(detected) == 0:
                issues_found.append("Empty detection")
            elif len(correct) > len(detected) * 1.5:
                issues_found.append("Text truncation")
            elif len(detected) > len(correct) * 1.5:
                issues_found.append("Extra characters")
            elif correct.replace(' ', '') == detected.replace(' ', ''):
                issues_found.append("Spacing issues")
            elif correct.replace('0', 'O').replace('1', 'I') == detected.replace('0', 'O').replace('1', 'I'):
                issues_found.append("Number/letter confusion")
        
        # Count and display issues
        if issues_found:
            from collections import Counter
            issue_counts = Counter(issues_found)
            
            for issue, count in issue_counts.most_common():
                self.comparison_text.insert(tk.END, f"  • {issue}: {count} instances\n", "warning")
        else:
            self.comparison_text.insert(tk.END, "  ✅ No common OCR issues detected\n", "success")
    
    def update_accuracy_charts(self):
        """Update the accuracy visualization charts"""
        self.ax1.clear()
        self.ax2.clear()
        
        if self.accuracy_history:
            # Chart 1: Accuracy over time
            x = range(1, len(self.accuracy_history) + 1)
            accuracies = [acc * 100 for acc in self.accuracy_history]
            
            self.ax1.plot(x, accuracies, marker='o', linewidth=2, markersize=4, color='#2E86AB')
            self.ax1.set_xlabel('Session')
            self.ax1.set_ylabel('Accuracy (%)')
            self.ax1.set_title('Detection Accuracy Over Time')
            self.ax1.grid(True, alpha=0.3)
            self.ax1.set_ylim(0, 100)
            
            # Add threshold lines
            self.ax1.axhline(y=config.EXCELLENT_THRESHOLD*100, color='green', 
                           linestyle='--', alpha=0.5, label='Excellent')
            self.ax1.axhline(y=config.GOOD_THRESHOLD*100, color='orange', 
                           linestyle='--', alpha=0.5, label='Good')
            self.ax1.axhline(y=config.FAIR_THRESHOLD*100, color='red', 
                           linestyle='--', alpha=0.5, label='Fair')
            
            if len(self.accuracy_history) > 1:
                avg_accuracy = np.mean(self.accuracy_history) * 100
                self.ax1.axhline(y=avg_accuracy, color='purple', linestyle='-', 
                               alpha=0.7, label=f'Avg: {avg_accuracy:.1f}%')
            
            self.ax1.legend(fontsize=8)
            
            # Chart 2: Accuracy distribution
            accuracy_ranges = ['Poor\n(0-40%)', 'Fair\n(40-60%)', 'Good\n(60-80%)', 'Excellent\n(80-100%)']
            counts = [
                sum(1 for acc in self.accuracy_history if acc < 0.4),
                sum(1 for acc in self.accuracy_history if 0.4 <= acc < 0.6),
                sum(1 for acc in self.accuracy_history if 0.6 <= acc < 0.8),
                sum(1 for acc in self.accuracy_history if acc >= 0.8)
            ]
            
            colors = ['#FF6B6B', '#FFA726', '#FFD54F', '#66BB6A']
            bars = self.ax2.bar(accuracy_ranges, counts, color=colors, alpha=0.8)
            self.ax2.set_ylabel('Count')
            self.ax2.set_title('Accuracy Distribution')
            
            # Add count labels on bars
            for bar, count in zip(bars, counts):
                if count > 0:
                    self.ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.1, 
                                str(count), ha='center', va='bottom', fontsize=10)
        else:
            self.ax1.text(0.5, 0.5, 'No data available\nRun some detections!', 
                        horizontalalignment='center', verticalalignment='center',
                        transform=self.ax1.transAxes, fontsize=12)
            self.ax2.text(0.5, 0.5, 'No data available', 
                        horizontalalignment='center', verticalalignment='center',
                        transform=self.ax2.transAxes, fontsize=12)
        
        plt.tight_layout()
        self.canvas.draw()
    
    def generate_report(self):
        """Generate a detailed inspection report"""
        if not self.accuracy_history:
            messagebox.showwarning("Warning", "No detection data to generate report")
            return
        
        try:
            report = []
            report.append("📋 LABEL INSPECTION SYSTEM - DETAILED REPORT")
            report.append("=" * 60)
            report.append(f"📅 Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            report.append(f"🔧 OCR Engine: Advanced Multi-Engine OCR")
            report.append("")
            
            # Summary statistics
            report.append("📊 SUMMARY STATISTICS")
            report.append("-" * 30)
            report.append(f"📝 Total Correct Labels: {len(self.correct_labels)}")
            report.append(f"🔄 Detection Sessions: {len(self.accuracy_history)}")
            report.append("")
            
            if self.accuracy_history:
                avg_accuracy = np.mean(self.accuracy_history) * 100
                max_accuracy = max(self.accuracy_history) * 100
                min_accuracy = min(self.accuracy_history) * 100
                std_accuracy = np.std(self.accuracy_history) * 100
                
                report.append("🎯 ACCURACY METRICS:")
                report.append(f"  📈 Average Accuracy: {avg_accuracy:.2f}%")
                report.append(f"  🏆 Best Performance: {max_accuracy:.2f}%")
                report.append(f"  📉 Worst Performance: {min_accuracy:.2f}%")
                report.append(f"  📊 Standard Deviation: {std_accuracy:.2f}%")
                report.append("")
                
                # Performance distribution
                excellent_count = sum(1 for acc in self.accuracy_history if acc >= config.EXCELLENT_THRESHOLD)
                good_count = sum(1 for acc in self.accuracy_history if config.GOOD_THRESHOLD <= acc < config.EXCELLENT_THRESHOLD)
                fair_count = sum(1 for acc in self.accuracy_history if config.FAIR_THRESHOLD <= acc < config.GOOD_THRESHOLD)
                poor_count = sum(1 for acc in self.accuracy_history if acc < config.FAIR_THRESHOLD)
                
                report.append("📈 PERFORMANCE DISTRIBUTION:")
                report.append(f"  🟢 Excellent (80-100%): {excellent_count} sessions")
                report.append(f"  🟡 Good (60-80%): {good_count} sessions")
                report.append(f"  🟠 Fair (40-60%): {fair_count} sessions")
                report.append(f"  🔴 Poor (0-40%): {poor_count} sessions")
                report.append("")
            
            # Current configuration
            report.append("⚙️ CONFIGURATION SETTINGS:")
            report.append(f"  🎯 Confidence Threshold: {self.confidence_var.get():.2f}")
            report.append(f"  📊 Max OCR Results: {self.max_results_var.get()}")
            report.append(f"  🔄 Similarity Threshold: {self.similarity_var.get():.2f}")
            report.append(f"  📹 Processing Interval: {self.interval_var.get()} frames")
            report.append("")
            
            # Correct labels
            report.append("✅ REFERENCE LABELS:")
            for i, label in enumerate(self.correct_labels, 1):
                report.append(f"  {i:2d}. {label}")
            
            if self.detected_labels:
                report.append("")
                report.append("🔍 LAST DETECTED LABELS:")
                for i, label in enumerate(self.detected_labels, 1):
                    report.append(f"  {i:2d}. {label}")
            
            # Recent accuracy trend
            if len(self.accuracy_history) >= 5:
                recent_accuracy = np.mean(self.accuracy_history[-5:]) * 100
                overall_accuracy = np.mean(self.accuracy_history) * 100
                trend = "📈 IMPROVING" if recent_accuracy > overall_accuracy else "📉 DECLINING" if recent_accuracy < overall_accuracy else "📊 STABLE"
                
                report.append("")
                report.append("📊 RECENT TREND (Last 5 Sessions):")
                report.append(f"  Recent Average: {recent_accuracy:.2f}%")
                report.append(f"  Overall Average: {overall_accuracy:.2f}%")
                report.append(f"  Trend: {trend}")
            
            # Display report
            report_window = tk.Toplevel(self.root)
            report_window.title("📋 Detailed Inspection Report")
            report_window.geometry("700x600")
            
            report_text = scrolledtext.ScrolledText(report_window, wrap=tk.WORD, font=("Consolas", 10))
            report_text.pack(fill="both", expand=True, padx=10, pady=10)
            
            report_text.insert(tk.END, "\n".join(report))
            report_text.config(state="disabled")
            
            # Add export button
            export_frame = ttk.Frame(report_window)
            export_frame.pack(fill="x", padx=10, pady=5)
            
            ttk.Button(export_frame, text="💾 Save Report", 
                      command=lambda: self.save_report_to_file("\n".join(report))).pack(side="right")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {e}")
    
    def save_report_to_file(self, report_content):
        """Save report to file"""
        try:
            file_path = filedialog.asksaveasfilename(
                title="Save Report",
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                messagebox.showinfo("Success", f"Report saved to {file_path}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save report: {e}")
    
    def export_results(self):
        """Export results to CSV file"""
        if not self.accuracy_history:
            messagebox.showwarning("Warning", "No data to export")
            return
        
        try:
            file_path = filedialog.asksaveasfilename(
                title="Export Results",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if file_path:
                data = {
                    'Session': range(1, len(self.accuracy_history) + 1),
                    'Accuracy': [acc * 100 for acc in self.accuracy_history],
                    'Timestamp': [time.strftime('%Y-%m-%d %H:%M:%S')] * len(self.accuracy_history),
                    'Performance_Rating': [
                        'Excellent' if acc >= config.EXCELLENT_THRESHOLD else
                        'Good' if acc >= config.GOOD_THRESHOLD else
                        'Fair' if acc >= config.FAIR_THRESHOLD else 'Poor'
                        for acc in self.accuracy_history
                    ]
                }
                
                df = pd.DataFrame(data)
                df.to_csv(file_path, index=False)
                
                messagebox.showinfo("Success", f"Results exported to {file_path}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export results: {e}")
    
    def clear_history(self):
        """Clear accuracy history"""
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all accuracy history?"):
            self.accuracy_history.clear()
            self.comparison_text.delete(1.0, tk.END)
            self.comparison_text.insert(tk.END, "Accuracy history cleared.\nRun some detections to see results.")
            self.update_accuracy_charts()
    
    # Settings update methods
    def update_confidence_label(self, *args):
        """Update confidence threshold label"""
        self.confidence_label.config(text=f"{self.confidence_var.get():.1f}")
    
    def update_max_results_label(self, *args):
        """Update max results label"""
        self.max_results_label.config(text=str(int(self.max_results_var.get())))
    
    def update_similarity_label(self, *args):
        """Update similarity threshold label"""
        self.similarity_label.config(text=f"{self.similarity_var.get():.1f}")
    
    def update_interval_label(self, *args):
        """Update processing interval label"""
        self.interval_label.config(text=str(int(self.interval_var.get())))
    
    def on_closing(self):
        """Handle application closing"""
        if self.camera_running:
            self.stop_camera()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = EnhancedLabelInspectionGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()