#!/usr/bin/env python3
"""
Test script to demonstrate the enhanced color highlighting features
"""
import tkinter as tk
from tkinter import scrolledtext
from difflib import SequenceMatcher

def configure_text_tags(text_widget):
    """Configure color tags for demonstration"""
    # Excellent match - dark green
    text_widget.tag_configure("excellent", foreground="#006400", font=("Consolas", 10, "bold"))
    # Good match - green
    text_widget.tag_configure("good", foreground="#228B22", font=("Consolas", 10))
    # Fair match - orange
    text_widget.tag_configure("fair", foreground="#FF8C00", font=("Consolas", 10))
    # Poor match - red
    text_widget.tag_configure("poor", foreground="#DC143C", font=("Consolas", 10, "bold"))
    
    # Correct labels - blue
    text_widget.tag_configure("correct", foreground="#0000CD", font=("Consolas", 10, "bold"))
    # Detected labels - purple
    text_widget.tag_configure("detected", foreground="#8B008B", font=("Consolas", 10, "bold"))
    
    # Mismatch highlighting
    text_widget.tag_configure("mismatch_char", background="#FFE4E1", foreground="#8B0000", font=("Consolas", 10, "bold"))
    text_widget.tag_configure("match_char", background="#F0FFF0", foreground="#006400", font=("Consolas", 10))
    
    # Headers
    text_widget.tag_configure("header", foreground="#4169E1", font=("Consolas", 12, "bold"))
    text_widget.tag_configure("stats", foreground="#2F4F4F", font=("Consolas", 10, "bold"))

def display_character_comparison(text_widget, correct, detected):
    """Display character-level comparison with highlighting"""
    text_widget.insert(tk.END, "  🔤 Character Analysis:\n", "stats")
    
    # Use SequenceMatcher to find matching blocks
    matcher = SequenceMatcher(None, correct, detected)
    
    # Display correct string with highlighting
    text_widget.insert(tk.END, "     Correct:  ", "stats")
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        text_part = correct[i1:i2]
        if tag == 'equal':
            text_widget.insert(tk.END, text_part, "match_char")
        else:
            text_widget.insert(tk.END, text_part, "mismatch_char")
    text_widget.insert(tk.END, "\n")
    
    # Display detected string with highlighting
    text_widget.insert(tk.END, "     Detected: ", "stats")
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        text_part = detected[j1:j2]
        if tag == 'equal':
            text_widget.insert(tk.END, text_part, "match_char")
        else:
            text_widget.insert(tk.END, text_part, "mismatch_char")
    text_widget.insert(tk.END, "\n")
    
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
        text_widget.insert(tk.END, "     Issues:   ", "stats")
        text_widget.insert(tk.END, " | ".join(differences[:3]), "poor")  # Show first 3
        if len(differences) > 3:
            text_widget.insert(tk.END, f" (+{len(differences)-3} more)", "poor")
        text_widget.insert(tk.END, "\n\n")

def demonstrate_color_highlighting():
    """Demonstrate the color highlighting features"""
    root = tk.Tk()
    root.title("🎨 Enhanced Color Highlighting Demo")
    root.geometry("800x600")
    
    # Create text widget
    text_frame = tk.Frame(root)
    text_frame.pack(fill="both", expand=True, padx=10, pady=10)
    
    text_widget = scrolledtext.ScrolledText(text_frame, font=("Consolas", 10), wrap=tk.WORD)
    text_widget.pack(fill="both", expand=True)
    
    # Configure color tags
    configure_text_tags(text_widget)
    
    # Demo header
    text_widget.insert(tk.END, "🎨 ENHANCED LABEL COMPARISON WITH COLOR HIGHLIGHTING\n", "header")
    text_widget.insert(tk.END, "=" * 60 + "\n\n")
    
    # Test cases
    test_cases = [
        ("Product Code: ABC123", "Product Code: ABC123", "excellent"),  # Perfect match
        ("Serial Number: SN789456", "Serial Number: SN789456", "excellent"),  # Perfect match  
        ("Batch Number: BT2024001", "Batch Number: BT2024O01", "good"),  # O instead of 0
        ("Expiry Date: 12/31/2025", "Expiry Date: 12/3l/2025", "fair"),  # l instead of 1
        ("Manufacturing Date: 01/15/2024", "Manufacturing: 01/15/2024", "fair"),  # Missing word
        ("Quality Check: PASSED", "Quality Check: FAILED", "poor"),  # Complete change
        ("Barcode: 123456789012", "Barcode: 123456", "poor"),  # Truncated
        ("Model: XYZ-500", "Model XYZ500", "good"),  # Missing punctuation
        ("Version: v2.1", "Version v21", "fair"),  # Missing dot
        ("Origin: Made in USA", "Origin Made in USA", "good")  # Missing colon
    ]
    
    for i, (correct, detected, expected_quality) in enumerate(test_cases, 1):
        # Calculate similarity
        similarity = SequenceMatcher(None, correct.lower(), detected.lower()).ratio()
        
        # Display comparison
        text_widget.insert(tk.END, f"Example {i:2d}:\n", "stats")
        text_widget.insert(tk.END, "  ✓ Correct:  '", "stats")
        text_widget.insert(tk.END, correct, "correct")
        text_widget.insert(tk.END, "'\n", "stats")
        
        text_widget.insert(tk.END, "  🔍 Detected: '", "stats")
        text_widget.insert(tk.END, detected, "detected")
        text_widget.insert(tk.END, "'\n", "stats")
        
        # Character-level comparison
        display_character_comparison(text_widget, correct, detected)
        
        # Similarity score with color
        text_widget.insert(tk.END, f"  📊 Similarity: {similarity:.1%} - ", "stats")
        
        if similarity >= 0.95:
            status = "🟢 EXCELLENT"
            status_tag = "excellent"
        elif similarity >= 0.8:
            status = "🟡 GOOD" 
            status_tag = "good"
        elif similarity >= 0.6:
            status = "🟠 FAIR"
            status_tag = "fair"
        else:
            status = "🔴 POOR"
            status_tag = "poor"
        
        text_widget.insert(tk.END, status + "\n", status_tag)
        text_widget.insert(tk.END, "-" * 50 + "\n\n")
    
    # Summary
    text_widget.insert(tk.END, "\n" + "=" * 60 + "\n", "header")
    text_widget.insert(tk.END, "🌟 COLOR HIGHLIGHTING FEATURES:\n", "header")
    text_widget.insert(tk.END, "• ", "stats")
    text_widget.insert(tk.END, "Green background", "match_char")
    text_widget.insert(tk.END, " = Matching characters\n", "stats")
    
    text_widget.insert(tk.END, "• ", "stats")
    text_widget.insert(tk.END, "Red background", "mismatch_char")
    text_widget.insert(tk.END, " = Mismatched characters\n", "stats")
    
    text_widget.insert(tk.END, "• ", "stats")
    text_widget.insert(tk.END, "Blue text", "correct")
    text_widget.insert(tk.END, " = Correct labels\n", "stats")
    
    text_widget.insert(tk.END, "• ", "stats")
    text_widget.insert(tk.END, "Purple text", "detected")
    text_widget.insert(tk.END, " = Detected labels\n", "stats")
    
    text_widget.insert(tk.END, "• Quality indicators: ", "stats")
    text_widget.insert(tk.END, "🟢 Excellent", "excellent")
    text_widget.insert(tk.END, " | ", "stats")
    text_widget.insert(tk.END, "🟡 Good", "good")
    text_widget.insert(tk.END, " | ", "stats")
    text_widget.insert(tk.END, "🟠 Fair", "fair")
    text_widget.insert(tk.END, " | ", "stats")
    text_widget.insert(tk.END, "🔴 Poor", "poor")
    text_widget.insert(tk.END, "\n")
    
    # Instructions
    text_widget.insert(tk.END, "\n📋 This demo shows the enhanced comparison features that are now available in the Label Inspection System!\n", "stats")
    
    # Disable editing
    text_widget.config(state="disabled")
    
    root.mainloop()

if __name__ == "__main__":
    demonstrate_color_highlighting()