import cv2
import numpy as np
from PIL import Image
import pytesseract
from paddleocr import PaddleOCR
import easyocr
import re
from difflib import SequenceMatcher


class AdvancedOCR:
    """
    Advanced OCR class that combines multiple OCR engines for better accuracy
    """
    
    def __init__(self):
        self.paddle_ocr = None
        self.easy_reader = None
        self.tesseract_available = False
        
        self.initialize_engines()
    
    def initialize_engines(self):
        """Initialize all available OCR engines"""
        try:
            # Initialize PaddleOCR
            self.paddle_ocr = PaddleOCR(use_angle_cls=True, lang='en', 
                                      use_gpu=False, show_log=False)
            print("PaddleOCR initialized successfully")
        except Exception as e:
            print(f"PaddleOCR initialization failed: {e}")
        
        try:
            # Initialize EasyOCR
            self.easy_reader = easyocr.Reader(['en'])
            print("EasyOCR initialized successfully")
        except Exception as e:
            print(f"EasyOCR initialization failed: {e}")
        
        try:
            # Check if Tesseract is available
            pytesseract.get_tesseract_version()
            self.tesseract_available = True
            print("Tesseract OCR available")
        except Exception as e:
            print(f"Tesseract OCR not available: {e}")
    
    def preprocess_image(self, image):
        """
        Preprocess image for better OCR accuracy
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Apply different preprocessing techniques
        processed_images = []
        
        # Original grayscale
        processed_images.append(("original", gray))
        
        # Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        processed_images.append(("blurred", blurred))
        
        # Thresholding
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        processed_images.append(("threshold", thresh))
        
        # Adaptive thresholding
        adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                        cv2.THRESH_BINARY, 11, 2)
        processed_images.append(("adaptive", adaptive))
        
        # Morphological operations
        kernel = np.ones((2, 2), np.uint8)
        morph = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        processed_images.append(("morphological", morph))
        
        # Edge enhancement
        edges = cv2.Canny(gray, 50, 150)
        processed_images.append(("edges", edges))
        
        return processed_images
    
    def extract_text_paddle(self, image, confidence_threshold=0.5):
        """Extract text using PaddleOCR"""
        if not self.paddle_ocr:
            return []
        
        try:
            result = self.paddle_ocr.ocr(image, cls=True)
            
            texts = []
            if result and result[0]:
                for line in result[0]:
                    text = line[1][0].strip()
                    confidence = line[1][1]
                    if confidence > confidence_threshold:
                        texts.append({
                            'text': text,
                            'confidence': confidence,
                            'engine': 'PaddleOCR'
                        })
            
            return texts
            
        except Exception as e:
            print(f"PaddleOCR error: {e}")
            return []
    
    def extract_text_easy(self, image, confidence_threshold=0.5):
        """Extract text using EasyOCR"""
        if not self.easy_reader:
            return []
        
        try:
            result = self.easy_reader.readtext(image)
            
            texts = []
            for detection in result:
                text = detection[1].strip()
                confidence = detection[2]
                if confidence > confidence_threshold:
                    texts.append({
                        'text': text,
                        'confidence': confidence,
                        'engine': 'EasyOCR'
                    })
            
            return texts
            
        except Exception as e:
            print(f"EasyOCR error: {e}")
            return []
    
    def extract_text_tesseract(self, image, confidence_threshold=0.5):
        """Extract text using Tesseract OCR"""
        if not self.tesseract_available:
            return []
        
        try:
            # Get text with confidence scores
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            texts = []
            for i in range(len(data['text'])):
                text = data['text'][i].strip()
                confidence = float(data['conf'][i]) / 100.0  # Convert to 0-1 scale
                
                if text and confidence > confidence_threshold:
                    texts.append({
                        'text': text,
                        'confidence': confidence,
                        'engine': 'Tesseract'
                    })
            
            return texts
            
        except Exception as e:
            print(f"Tesseract error: {e}")
            return []
    
    def combine_results(self, all_results):
        """
        Combine results from multiple OCR engines and preprocessing methods
        """
        # Flatten all results
        all_texts = []
        for results in all_results:
            all_texts.extend(results)
        
        if not all_texts:
            return []
        
        # Group similar texts
        grouped_texts = self.group_similar_texts(all_texts)
        
        # Calculate consensus scores
        final_results = []
        for group in grouped_texts:
            # Get the most confident text in the group
            best_text = max(group, key=lambda x: x['confidence'])
            
            # Calculate average confidence
            avg_confidence = np.mean([t['confidence'] for t in group])
            
            # Calculate consensus score (number of engines agreeing)
            engines = set([t['engine'] for t in group])
            consensus_score = len(engines) / 3  # Normalize by number of possible engines
            
            # Combined score
            combined_score = (avg_confidence * 0.7 + consensus_score * 0.3)
            
            final_results.append({
                'text': best_text['text'],
                'confidence': combined_score,
                'engines': list(engines),
                'count': len(group)
            })
        
        # Sort by combined score
        final_results.sort(key=lambda x: x['confidence'], reverse=True)
        
        return final_results
    
    def group_similar_texts(self, texts, similarity_threshold=0.8):
        """Group similar text detections"""
        groups = []
        
        for text_obj in texts:
            text = text_obj['text']
            placed = False
            
            # Try to place in existing group
            for group in groups:
                for existing in group:
                    similarity = SequenceMatcher(None, text.lower(), 
                                               existing['text'].lower()).ratio()
                    if similarity >= similarity_threshold:
                        group.append(text_obj)
                        placed = True
                        break
                if placed:
                    break
            
            # Create new group if not placed
            if not placed:
                groups.append([text_obj])
        
        return groups
    
    def extract_text_advanced(self, image, confidence_threshold=0.5):
        """
        Extract text using multiple OCR engines and preprocessing techniques
        """
        # Preprocess image
        processed_images = self.preprocess_image(image)
        
        all_results = []
        
        for name, processed_img in processed_images:
            # Try each OCR engine
            paddle_results = self.extract_text_paddle(processed_img, confidence_threshold)
            easy_results = self.extract_text_easy(processed_img, confidence_threshold)
            tesseract_results = self.extract_text_tesseract(processed_img, confidence_threshold)
            
            # Add preprocessing info
            for result in paddle_results:
                result['preprocessing'] = name
            for result in easy_results:
                result['preprocessing'] = name
            for result in tesseract_results:
                result['preprocessing'] = name
            
            all_results.extend([paddle_results, easy_results, tesseract_results])
        
        # Combine and rank results
        final_results = self.combine_results(all_results)
        
        return final_results
    
    def clean_text(self, text):
        """Clean extracted text"""
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove special characters if needed
        # text = re.sub(r'[^\w\s-.]', '', text)
        
        return text.strip()
    
    def extract_labels(self, image, confidence_threshold=0.5, max_results=10):
        """
        Main method to extract labels from an image
        """
        results = self.extract_text_advanced(image, confidence_threshold)
        
        # Clean and format results
        labels = []
        for result in results[:max_results]:
            clean_text = self.clean_text(result['text'])
            if clean_text:  # Only add non-empty results
                labels.append({
                    'text': clean_text,
                    'confidence': result['confidence'],
                    'engines': result['engines'],
                    'agreement': result['count']
                })
        
        return labels


# Utility functions for image processing
def enhance_image_quality(image):
    """Enhance image quality for better OCR"""
    # Convert to grayscale if needed
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    
    # Denoise
    denoised = cv2.fastNlMeansDenoising(enhanced)
    
    # Sharpen
    kernel = np.array([[-1, -1, -1],
                      [-1, 9, -1],
                      [-1, -1, -1]])
    sharpened = cv2.filter2D(denoised, -1, kernel)
    
    return sharpened


def detect_text_regions(image):
    """Detect regions that likely contain text"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
    
    # Use MSER (Maximally Stable Extremal Regions) for text detection
    mser = cv2.MSER_create()
    regions, _ = mser.detectRegions(gray)
    
    # Create bounding rectangles
    hulls = [cv2.convexHull(p.reshape(-1, 1, 2)) for p in regions]
    
    # Filter regions by area and aspect ratio
    text_regions = []
    for hull in hulls:
        x, y, w, h = cv2.boundingRect(hull)
        aspect_ratio = w / float(h)
        area = w * h
        
        # Filter based on typical text characteristics
        if 0.1 < aspect_ratio < 10 and 100 < area < 10000:
            text_regions.append((x, y, w, h))
    
    return text_regions


def extract_roi_text(image, ocr_engine, regions):
    """Extract text from specific regions of interest"""
    results = []
    
    for x, y, w, h in regions:
        roi = image[y:y+h, x:x+w]
        
        # Enhance ROI
        enhanced_roi = enhance_image_quality(roi)
        
        # Extract text from ROI
        roi_results = ocr_engine.extract_labels(enhanced_roi)
        
        # Add position information
        for result in roi_results:
            result['position'] = (x, y, w, h)
            results.append(result)
    
    return results