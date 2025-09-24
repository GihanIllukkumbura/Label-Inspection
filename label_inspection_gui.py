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


class LabelInspectionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Label Inspection System with Real-time Detection")
        self.root.geometry("1400x900")
        
        # Initialize variables
        self.correct_labels = []
        self.detected_labels = []
        self.accuracy_history = []
        self.camera = None
        self.camera_running = False
        self.current_frame = None
        
        # Initialize PaddleOCR
        self.ocr_engine = None
        self.initialize_ocr()
        
        # Create GUI layout
        self.setup_gui()
        
        # Start the GUI
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def initialize_ocr(self):
        """Initialize PaddleOCR engine"""
        try:
            self.ocr_engine = PaddleOCR(use_angle_cls=True, lang='en', 
                                      use_gpu=False, show_log=False)
            print("PaddleOCR initialized successfully")
        except Exception as e:
            print(f"Error initializing PaddleOCR: {e}")
            messagebox.showerror("Error", f"Failed to initialize OCR engine: {e}")
    
    def setup_gui(self):
        """Create the main GUI layout"""
        # Create main notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create tabs
        self.setup_input_tab()
        self.setup_detection_tab()
        self.setup_analysis_tab()
        
    def setup_input_tab(self):
        """Setup the correct labels input tab"""
        self.input_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.input_frame, text="Correct Labels")
        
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
        self.manual_entry = ttk.Entry(manual_frame, width=50)
        self.manual_entry.pack(side="left", padx=(0, 10))
        ttk.Button(manual_frame, text="Add Label", 
                  command=self.add_manual_label).pack(side="left")
        
        # File input
        file_frame = ttk.Frame(input_methods_frame)
        file_frame.pack(fill="x", pady=5)
        
        ttk.Button(file_frame, text="Load from Text File", 
                  command=self.load_labels_from_file).pack(side="left", padx=(0, 10))
        ttk.Button(file_frame, text="Load from Image", 
                  command=self.extract_labels_from_image).pack(side="left")
        
        # Current labels display
        labels_frame = ttk.LabelFrame(self.input_frame, text="Current Correct Labels")
        labels_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Listbox with scrollbar
        listbox_frame = ttk.Frame(labels_frame)
        listbox_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.labels_listbox = tk.Listbox(listbox_frame, height=10)
        scrollbar = ttk.Scrollbar(listbox_frame, orient="vertical", 
                                 command=self.labels_listbox.yview)
        self.labels_listbox.config(yscrollcommand=scrollbar.set)
        
        self.labels_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Control buttons
        control_frame = ttk.Frame(labels_frame)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(control_frame, text="Remove Selected", 
                  command=self.remove_selected_label).pack(side="left", padx=(0, 10))
        ttk.Button(control_frame, text="Clear All", 
                  command=self.clear_all_labels).pack(side="left")
        
    def setup_detection_tab(self):
        """Setup the real-time detection tab"""
        self.detection_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.detection_frame, text="Real-time Detection")
        
        # Title
        title_label = ttk.Label(self.detection_frame, text="Real-time Label Detection", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Camera controls
        camera_controls = ttk.Frame(self.detection_frame)
        camera_controls.pack(fill="x", padx=20, pady=5)
        
        self.start_camera_btn = ttk.Button(camera_controls, text="Start Camera", 
                                         command=self.start_camera)
        self.start_camera_btn.pack(side="left", padx=(0, 10))
        
        self.stop_camera_btn = ttk.Button(camera_controls, text="Stop Camera", 
                                        command=self.stop_camera, state="disabled")
        self.stop_camera_btn.pack(side="left", padx=(0, 10))
        
        ttk.Button(camera_controls, text="Capture Frame", 
                  command=self.capture_frame).pack(side="left", padx=(0, 10))
        
        ttk.Button(camera_controls, text="Load Image", 
                  command=self.load_image_for_detection).pack(side="left")
        
        # Main detection area
        detection_area = ttk.Frame(self.detection_frame)
        detection_area.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Camera feed
        camera_frame = ttk.LabelFrame(detection_area, text="Camera Feed / Image")
        camera_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.camera_label = ttk.Label(camera_frame, text="No camera feed")
        self.camera_label.pack(expand=True)
        
        # Detection results
        results_frame = ttk.LabelFrame(detection_area, text="Detection Results")
        results_frame.pack(side="right", fill="both", expand=True)
        
        # Detected text display
        self.detected_text = scrolledtext.ScrolledText(results_frame, height=15, width=40)
        self.detected_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Real-time processing controls
        processing_frame = ttk.Frame(self.detection_frame)
        processing_frame.pack(fill="x", padx=20, pady=5)
        
        ttk.Label(processing_frame, text="Detection Confidence:").pack(side="left")
        self.confidence_var = tk.DoubleVar(value=0.5)
        confidence_scale = ttk.Scale(processing_frame, from_=0.1, to=1.0, 
                                   variable=self.confidence_var, orient="horizontal", length=200)
        confidence_scale.pack(side="left", padx=10)
        
        self.confidence_label = ttk.Label(processing_frame, text="0.5")
        self.confidence_label.pack(side="left")
        self.confidence_var.trace("w", self.update_confidence_label)
        
    def setup_analysis_tab(self):
        """Setup the analysis and visualization tab"""
        self.analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analysis_frame, text="Analysis & Results")
        
        # Title
        title_label = ttk.Label(self.analysis_frame, text="Label Accuracy Analysis", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Analysis controls
        control_frame = ttk.Frame(self.analysis_frame)
        control_frame.pack(fill="x", padx=20, pady=5)
        
        ttk.Button(control_frame, text="Compare Labels", 
                  command=self.compare_labels).pack(side="left", padx=(0, 10))
        ttk.Button(control_frame, text="Generate Report", 
                  command=self.generate_report).pack(side="left", padx=(0, 10))
        ttk.Button(control_frame, text="Export Results", 
                  command=self.export_results).pack(side="left")
        
        # Results area
        results_area = ttk.Frame(self.analysis_frame)
        results_area.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Comparison results
        comparison_frame = ttk.LabelFrame(results_area, text="Comparison Results")
        comparison_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.comparison_text = scrolledtext.ScrolledText(comparison_frame, height=20)
        self.comparison_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Visualization area
        viz_frame = ttk.LabelFrame(results_area, text="Accuracy Visualization")
        viz_frame.pack(side="right", fill="both", expand=True)
        
        # Matplotlib figure
        self.fig, self.ax = plt.subplots(figsize=(6, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, viz_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        
    def add_manual_label(self):
        """Add manually entered label"""
        label = self.manual_entry.get().strip()
        if label:
            self.correct_labels.append(label)
            self.labels_listbox.insert(tk.END, label)
            self.manual_entry.delete(0, tk.END)
            print(f"Added label: {label}")
        
    def load_labels_from_file(self):
        """Load correct labels from a text file"""
        file_path = filedialog.askopenfilename(
            title="Select labels file",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    labels = [line.strip() for line in file.readlines() if line.strip()]
                    self.correct_labels.extend(labels)
                    for label in labels:
                        self.labels_listbox.insert(tk.END, label)
                messagebox.showinfo("Success", f"Loaded {len(labels)} labels from file")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {e}")
    
    def extract_labels_from_image(self):
        """Extract labels from an image using OCR"""
        file_path = filedialog.askopenfilename(
            title="Select image file",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff"), ("All files", "*.*")]
        )
        if file_path and self.ocr_engine:
            try:
                # Use PaddleOCR to extract text
                result = self.ocr_engine.ocr(file_path, cls=True)
                
                extracted_labels = []
                if result and result[0]:
                    for line in result[0]:
                        text = line[1][0]
                        confidence = line[1][1]
                        if confidence > self.confidence_var.get():
                            extracted_labels.append(text.strip())
                
                if extracted_labels:
                    self.correct_labels.extend(extracted_labels)
                    for label in extracted_labels:
                        self.labels_listbox.insert(tk.END, label)
                    messagebox.showinfo("Success", f"Extracted {len(extracted_labels)} labels from image")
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
    
    def clear_all_labels(self):
        """Clear all correct labels"""
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all labels?"):
            self.correct_labels.clear()
            self.labels_listbox.delete(0, tk.END)
    
    def start_camera(self):
        """Start the camera feed"""
        try:
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                messagebox.showerror("Error", "Could not open camera")
                return
            
            self.camera_running = True
            self.start_camera_btn.config(state="disabled")
            self.stop_camera_btn.config(state="normal")
            
            # Start camera thread
            self.camera_thread = threading.Thread(target=self.update_camera_feed)
            self.camera_thread.daemon = True
            self.camera_thread.start()
            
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
    
    def update_camera_feed(self):
        """Update camera feed in real-time"""
        while self.camera_running and self.camera:
            try:
                ret, frame = self.camera.read()
                if ret:
                    self.current_frame = frame.copy()
                    
                    # Convert frame for display
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frame_resized = cv2.resize(frame_rgb, (400, 300))
                    
                    # Convert to PhotoImage
                    image = Image.fromarray(frame_resized)
                    photo = ImageTk.PhotoImage(image)
                    
                    # Update GUI in main thread
                    self.root.after(0, self.update_camera_display, photo)
                    
                    # Process frame for OCR (every few frames to avoid overload)
                    if hasattr(self, 'frame_counter'):
                        self.frame_counter += 1
                    else:
                        self.frame_counter = 0
                    
                    if self.frame_counter % 30 == 0:  # Process every 30 frames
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
        """Process current frame with OCR"""
        if not self.ocr_engine:
            return
            
        try:
            # Convert frame to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Use PaddleOCR
            result = self.ocr_engine.ocr(frame_rgb, cls=True)
            
            detected_text = []
            if result and result[0]:
                for line in result[0]:
                    text = line[1][0]
                    confidence = line[1][1]
                    if confidence > self.confidence_var.get():
                        detected_text.append(f"{text} (conf: {confidence:.2f})")
            
            # Update detected text display in main thread
            self.root.after(0, self.update_detected_text, detected_text)
            
        except Exception as e:
            print(f"OCR processing error: {e}")
    
    def update_detected_text(self, detected_text):
        """Update detected text display"""
        self.detected_text.delete(1.0, tk.END)
        if detected_text:
            self.detected_text.insert(tk.END, "Detected Labels:\n\n")
            for text in detected_text:
                self.detected_text.insert(tk.END, f"• {text}\n")
        else:
            self.detected_text.insert(tk.END, "No labels detected")
    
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
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff"), ("All files", "*.*")]
        )
        if file_path:
            try:
                image = cv2.imread(file_path)
                self.process_single_frame(image)
                
                # Display image
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                image_resized = cv2.resize(image_rgb, (400, 300))
                image_pil = Image.fromarray(image_resized)
                photo = ImageTk.PhotoImage(image_pil)
                self.camera_label.config(image=photo, text="")
                self.camera_label.image = photo
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {e}")
    
    def process_single_frame(self, frame):
        """Process a single frame/image with OCR"""
        if not self.ocr_engine:
            messagebox.showerror("Error", "OCR engine not initialized")
            return
            
        try:
            # Convert frame to RGB if needed
            if len(frame.shape) == 3:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            else:
                frame_rgb = frame
            
            # Use PaddleOCR
            result = self.ocr_engine.ocr(frame_rgb, cls=True)
            
            self.detected_labels = []
            detected_text = []
            
            if result and result[0]:
                for line in result[0]:
                    text = line[1][0].strip()
                    confidence = line[1][1]
                    if confidence > self.confidence_var.get():
                        self.detected_labels.append(text)
                        detected_text.append(f"{text} (conf: {confidence:.2f})")
            
            # Update display
            self.update_detected_text(detected_text)
            
            # Auto-compare if we have correct labels
            if self.correct_labels and self.detected_labels:
                self.compare_labels()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to process frame: {e}")
    
    def compare_labels(self):
        """Compare detected labels with correct labels"""
        if not self.correct_labels:
            messagebox.showwarning("Warning", "No correct labels to compare with")
            return
            
        if not self.detected_labels:
            messagebox.showwarning("Warning", "No detected labels to compare")
            return
        
        # Clear previous results
        self.comparison_text.delete(1.0, tk.END)
        
        # Calculate similarity scores
        results = []
        total_score = 0
        
        self.comparison_text.insert(tk.END, "LABEL COMPARISON RESULTS\n")
        self.comparison_text.insert(tk.END, "=" * 50 + "\n\n")
        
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
            
            # Display individual comparison
            self.comparison_text.insert(tk.END, f"Label {i+1}:\n")
            self.comparison_text.insert(tk.END, f"  Correct: '{correct_label}'\n")
            self.comparison_text.insert(tk.END, f"  Detected: '{best_match}'\n")
            self.comparison_text.insert(tk.END, f"  Similarity: {best_score:.2%}\n")
            
            if best_score >= 0.8:
                status = "✓ EXCELLENT"
            elif best_score >= 0.6:
                status = "~ GOOD"
            elif best_score >= 0.4:
                status = "! FAIR"
            else:
                status = "✗ POOR"
            
            self.comparison_text.insert(tk.END, f"  Status: {status}\n\n")
        
        # Overall accuracy
        overall_accuracy = total_score / len(self.correct_labels) if self.correct_labels else 0
        self.accuracy_history.append(overall_accuracy)
        
        self.comparison_text.insert(tk.END, "=" * 50 + "\n")
        self.comparison_text.insert(tk.END, f"OVERALL ACCURACY: {overall_accuracy:.2%}\n")
        self.comparison_text.insert(tk.END, f"Total Labels: {len(self.correct_labels)}\n")
        self.comparison_text.insert(tk.END, f"Detected Labels: {len(self.detected_labels)}\n")
        
        # Update visualization
        self.update_accuracy_chart()
        
        return overall_accuracy
    
    def update_accuracy_chart(self):
        """Update the accuracy visualization chart"""
        self.ax.clear()
        
        if self.accuracy_history:
            x = range(1, len(self.accuracy_history) + 1)
            self.ax.plot(x, [acc * 100 for acc in self.accuracy_history], 
                        marker='o', linewidth=2, markersize=6)
            self.ax.set_xlabel('Detection Session')
            self.ax.set_ylabel('Accuracy (%)')
            self.ax.set_title('Label Detection Accuracy Over Time')
            self.ax.grid(True, alpha=0.3)
            self.ax.set_ylim(0, 100)
            
            # Add average line
            if len(self.accuracy_history) > 1:
                avg_accuracy = np.mean(self.accuracy_history) * 100
                self.ax.axhline(y=avg_accuracy, color='red', linestyle='--', 
                               alpha=0.7, label=f'Average: {avg_accuracy:.1f}%')
                self.ax.legend()
        else:
            self.ax.text(0.5, 0.5, 'No data to display', 
                        horizontalalignment='center', verticalalignment='center',
                        transform=self.ax.transAxes)
        
        self.canvas.draw()
    
    def generate_report(self):
        """Generate a detailed inspection report"""
        if not self.accuracy_history:
            messagebox.showwarning("Warning", "No detection data to generate report")
            return
        
        try:
            report = []
            report.append("LABEL INSPECTION REPORT")
            report.append("=" * 50)
            report.append(f"Generated on: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            report.append(f"Total Correct Labels: {len(self.correct_labels)}")
            report.append(f"Detection Sessions: {len(self.accuracy_history)}")
            report.append("")
            
            if self.accuracy_history:
                avg_accuracy = np.mean(self.accuracy_history) * 100
                max_accuracy = max(self.accuracy_history) * 100
                min_accuracy = min(self.accuracy_history) * 100
                
                report.append("ACCURACY STATISTICS:")
                report.append(f"  Average Accuracy: {avg_accuracy:.2f}%")
                report.append(f"  Best Performance: {max_accuracy:.2f}%")
                report.append(f"  Worst Performance: {min_accuracy:.2f}%")
                report.append("")
            
            report.append("CORRECT LABELS:")
            for i, label in enumerate(self.correct_labels, 1):
                report.append(f"  {i}. {label}")
            
            if self.detected_labels:
                report.append("")
                report.append("LAST DETECTED LABELS:")
                for i, label in enumerate(self.detected_labels, 1):
                    report.append(f"  {i}. {label}")
            
            # Display report
            report_window = tk.Toplevel(self.root)
            report_window.title("Inspection Report")
            report_window.geometry("600x500")
            
            report_text = scrolledtext.ScrolledText(report_window, wrap=tk.WORD)
            report_text.pack(fill="both", expand=True, padx=10, pady=10)
            
            report_text.insert(tk.END, "\n".join(report))
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {e}")
    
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
                    'Accuracy': [acc * 100 for acc in self.accuracy_history]
                }
                
                df = pd.DataFrame(data)
                df.to_csv(file_path, index=False)
                
                messagebox.showinfo("Success", f"Results exported to {file_path}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export results: {e}")
    
    def update_confidence_label(self, *args):
        """Update confidence threshold label"""
        self.confidence_label.config(text=f"{self.confidence_var.get():.1f}")
    
    def on_closing(self):
        """Handle application closing"""
        if self.camera_running:
            self.stop_camera()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = LabelInspectionGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()