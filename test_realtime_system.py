"""
Quick Test Script for Real-Time Label Inspector
Tests all major components without GUI
"""

import sys
import cv2
import numpy as np
from paddleocr import PaddleOCR
import easyocr
import time

def test_ocr_engines():
    """Test OCR engines initialization"""
    print("=" * 60)
    print("TESTING OCR ENGINES")
    print("=" * 60)
    
    # Test PaddleOCR
    print("\n1. Testing PaddleOCR...")
    try:
        # Try with minimal parameters (version-agnostic)
        paddle = PaddleOCR(lang='en')
        print("   ✓ PaddleOCR initialized successfully")
    except Exception as e:
        print(f"   ✗ PaddleOCR failed: {e}")
        paddle = None
    
    # Test EasyOCR
    print("\n2. Testing EasyOCR...")
    try:
        easy = easyocr.Reader(['en'], gpu=False)
        print("   ✓ EasyOCR initialized successfully")
    except Exception as e:
        print(f"   ✗ EasyOCR failed: {e}")
        easy = None
    
    return paddle, easy

def test_camera():
    """Test camera access"""
    print("\n" + "=" * 60)
    print("TESTING CAMERA")
    print("=" * 60)
    
    for idx in range(3):
        print(f"\nTrying camera index {idx}...")
        cap = cv2.VideoCapture(idx)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"   ✓ Camera {idx} working - Frame size: {frame.shape}")
                cap.release()
                return True, idx
            else:
                print(f"   ✗ Camera {idx} opened but no frame")
                cap.release()
        else:
            print(f"   ✗ Camera {idx} not available")
    
    return False, -1

def test_preprocessing():
    """Test image preprocessing"""
    print("\n" + "=" * 60)
    print("TESTING PREPROCESSING")
    print("=" * 60)
    
    # Create test image
    test_img = np.ones((480, 640), dtype=np.uint8) * 200
    cv2.putText(test_img, "TEST LABEL 12345", (100, 240), 
                cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
    
    print("\n1. Testing CLAHE enhancement...")
    try:
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(test_img)
        print(f"   ✓ CLAHE successful - Output shape: {enhanced.shape}")
    except Exception as e:
        print(f"   ✗ CLAHE failed: {e}")
        return False
    
    print("\n2. Testing fast denoising...")
    try:
        denoised = cv2.fastNlMeansDenoising(enhanced, h=10)
        print(f"   ✓ Denoising successful - Output shape: {denoised.shape}")
    except Exception as e:
        print(f"   ✗ Denoising failed: {e}")
        return False
    
    return True, test_img

def test_ocr_performance(paddle, test_img):
    """Test OCR performance"""
    print("\n" + "=" * 60)
    print("TESTING OCR PERFORMANCE")
    print("=" * 60)
    
    if paddle is None:
        print("   ✗ PaddleOCR not available, skipping")
        return
    
    print("\n1. Running OCR on test image...")
    
    # Time the OCR
    start_time = time.time()
    try:
        result = paddle.predict(test_img)
    except:
        result = paddle.ocr(test_img)
    elapsed = time.time() - start_time
    
    print(f"   ✓ OCR completed in {elapsed:.3f}s")
    
    if result and result[0]:
        print(f"   ✓ Detected {len(result[0])} text region(s)")
        for i, line in enumerate(result[0], 1):
            text = line[1][0]
            conf = line[1][1]
            print(f"      {i}. '{text}' (confidence: {conf:.2f})")
    else:
        print("   ⚠ No text detected (expected on simple test)")
    
    # Calculate FPS potential
    fps = 1.0 / elapsed if elapsed > 0 else 0
    print(f"\n   Potential FPS: {fps:.1f} (without frame skipping)")
    print(f"   With frame_skip=3: ~{fps*3:.1f} FPS")

def test_frame_processing():
    """Test frame processing pipeline"""
    print("\n" + "=" * 60)
    print("TESTING FRAME PROCESSING PIPELINE")
    print("=" * 60)
    
    # Simulate frame processing with skipping
    print("\n1. Testing frame skip logic...")
    frame_counter = 0
    frame_skip = 3
    processed = 0
    
    for i in range(10):
        frame_counter += 1
        if frame_counter % frame_skip == 0:
            processed += 1
            print(f"   Frame {i+1}: PROCESSED")
        else:
            print(f"   Frame {i+1}: skipped")
    
    print(f"\n   ✓ Processed {processed}/10 frames with frame_skip={frame_skip}")
    print(f"   Performance boost: {10/processed:.1f}x")

def main():
    """Run all tests"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "REAL-TIME LABEL INSPECTOR TEST SUITE" + " " * 11 + "║")
    print("╚" + "=" * 58 + "╝")
    
    # Test OCR engines
    paddle, easy = test_ocr_engines()
    
    # Test camera
    camera_ok, camera_idx = test_camera()
    
    # Test preprocessing
    prep_ok, test_img = test_preprocessing()
    
    # Test OCR performance
    if paddle and prep_ok:
        test_ocr_performance(paddle, test_img)
    
    # Test frame processing
    test_frame_processing()
    
    # Final summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    paddle_status = "✓ PASS" if paddle else "✗ FAIL"
    easy_status = "✓ PASS" if easy else "✗ FAIL"
    camera_status = "✓ PASS" if camera_ok else "✗ FAIL"
    prep_status = "✓ PASS" if prep_ok else "✗ FAIL"
    
    print(f"\nPaddleOCR:     {paddle_status}")
    print(f"EasyOCR:       {easy_status}")
    print(f"Camera:        {camera_status}")
    print(f"Preprocessing: {prep_status}")
    
    if paddle and camera_ok and prep_ok:
        if camera_ok:
            print(f"\nCamera Index:  {camera_idx}")
        
        print("\n" + "╔" + "=" * 58 + "╗")
        print("║" + " " * 8 + "ALL CORE COMPONENTS WORKING - READY TO RUN!" + " " * 8 + "║")
        print("╚" + "=" * 58 + "╝")
        print("\nRun the application with:")
        print("  python advanced_label_inspector_realtime.py")
        print("or")
        print("  run_realtime.bat")
        return True
    else:
        print("\n⚠ WARNING: Some components failed")
        print("Application may work with limited functionality")
        return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
