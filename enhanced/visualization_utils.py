"""
Visualization Utilities
Advanced visualization tools for spatial label inspection
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict, Tuple
import io


class VisualizationEngine:
    """Advanced visualization tools"""
    
    # Color schemes
    COLORS = {
        'reference': (0, 0, 255),      # Blue
        'test': (255, 0, 0),            # Red
        'match': (0, 255, 0),           # Green
        'missing': (255, 165, 0),       # Orange
        'extra': (255, 0, 255),         # Magenta
        'shift': (255, 255, 0),         # Yellow
        'zone_grid': (200, 200, 200),   # Light gray
        'text': (255, 255, 255),        # White
        'background': (0, 0, 0)         # Black
    }
    
    @staticmethod
    def draw_bbox(image, bbox, color=(0, 255, 0), thickness=2):
        """Draw bounding box on image"""
        img = image.copy()
        points = np.array(bbox, dtype=np.int32)
        cv2.polylines(img, [points], True, color, thickness)
        return img
    
    @staticmethod
    def draw_center_point(image, center, color=(255, 0, 0), radius=5):
        """Draw center point on image"""
        img = image.copy()
        cv2.circle(img, tuple(center), radius, color, -1)
        return img
    
    @staticmethod
    def draw_zone_grid(image, alpha=0.3):
        """Draw 3x3 zone grid overlay"""
        h, w = image.shape[:2]
        overlay = image.copy()
        
        # Vertical lines
        cv2.line(overlay, (w//3, 0), (w//3, h), VisualizationEngine.COLORS['zone_grid'], 2)
        cv2.line(overlay, (2*w//3, 0), (2*w//3, h), VisualizationEngine.COLORS['zone_grid'], 2)
        
        # Horizontal lines
        cv2.line(overlay, (0, h//3), (w, h//3), VisualizationEngine.COLORS['zone_grid'], 2)
        cv2.line(overlay, (0, 2*h//3), (w, 2*h//3), VisualizationEngine.COLORS['zone_grid'], 2)
        
        # Blend with original
        result = cv2.addWeighted(overlay, alpha, image, 1-alpha, 0)
        return result
    
    @staticmethod
    def draw_text_label(image, text, position, color=(255, 255, 255), 
                       bg_color=(0, 0, 0), font_scale=0.5, thickness=1):
        """Draw text label with background"""
        img = image.copy()
        
        # Get text size
        (text_w, text_h), baseline = cv2.getTextSize(
            text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
        )
        
        # Draw background rectangle
        x, y = position
        cv2.rectangle(img, (x, y - text_h - 5), (x + text_w + 5, y + 5), bg_color, -1)
        
        # Draw text
        cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 
                   font_scale, color, thickness)
        
        return img
    
    @staticmethod
    def create_comparison_visualization(ref_image, test_image, ref_detections, 
                                       test_detections, alignment_data):
        """Create side-by-side comparison with annotations"""
        # Ensure images are same size
        h = max(ref_image.shape[0], test_image.shape[0])
        w = max(ref_image.shape[1], test_image.shape[1])
        
        ref_resized = cv2.resize(ref_image, (w, h))
        test_resized = cv2.resize(test_image, (w, h))
        
        # Annotate reference (blue boxes)
        ref_annotated = ref_resized.copy()
        for det in ref_detections:
            ref_annotated = VisualizationEngine.draw_bbox(
                ref_annotated, det.bbox, VisualizationEngine.COLORS['reference'], 2
            )
            ref_annotated = VisualizationEngine.draw_center_point(
                ref_annotated, det.center, VisualizationEngine.COLORS['reference'], 4
            )
        
        # Annotate test (green for matched, red for unmatched)
        test_annotated = test_resized.copy()
        matched_test = [a['test'] for a in alignment_data['alignments']]
        
        for det in test_detections:
            if det in matched_test:
                color = VisualizationEngine.COLORS['match']
            else:
                color = VisualizationEngine.COLORS['extra']
            
            test_annotated = VisualizationEngine.draw_bbox(
                test_annotated, det.bbox, color, 2
            )
            test_annotated = VisualizationEngine.draw_center_point(
                test_annotated, det.center, color, 4
            )
        
        # Mark missing in reference (orange)
        for det in alignment_data['unmatched_reference']:
            ref_annotated = VisualizationEngine.draw_bbox(
                ref_annotated, det.bbox, VisualizationEngine.COLORS['missing'], 3
            )
        
        # Concatenate side by side
        comparison = np.hstack([ref_annotated, test_annotated])
        
        # Add labels
        cv2.putText(comparison, "REFERENCE", (20, 40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
        cv2.putText(comparison, "TEST", (w + 20, 40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
        
        return comparison
    
    @staticmethod
    def create_difference_heatmap(ref_detections, test_detections, image_shape, grid_size=30):
        """Create heatmap showing differences in text density"""
        h, w = image_shape[:2]
        
        # Create density maps
        ref_density = np.zeros((grid_size, grid_size))
        test_density = np.zeros((grid_size, grid_size))
        
        cell_h = h / grid_size
        cell_w = w / grid_size
        
        for det in ref_detections:
            x, y = det.center
            grid_x = min(int(x / cell_w), grid_size - 1)
            grid_y = min(int(y / cell_h), grid_size - 1)
            ref_density[grid_y, grid_x] += 1
        
        for det in test_detections:
            x, y = det.center
            grid_x = min(int(x / cell_w), grid_size - 1)
            grid_y = min(int(y / cell_h), grid_size - 1)
            test_density[grid_y, grid_x] += 1
        
        # Calculate difference (positive = more in test, negative = more in ref)
        difference = test_density - ref_density
        
        # Create visualization
        plt.figure(figsize=(10, 8))
        sns.heatmap(difference, cmap='RdBu_r', center=0, 
                   cbar_kws={'label': 'Difference (Test - Reference)'},
                   annot=True, fmt='.0f', linewidths=0.5)
        plt.title('Text Density Difference Heatmap', fontsize=14, fontweight='bold')
        plt.xlabel('Horizontal Position')
        plt.ylabel('Vertical Position')
        
        # Convert to image
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        img = Image.open(buf)
        plt.close()
        
        return np.array(img)
    
    @staticmethod
    def create_location_shift_visualization(alignment_data, image_shape):
        """Create visualization showing location shifts with arrows"""
        h, w = image_shape[:2]
        canvas = np.ones((h, w, 3), dtype=np.uint8) * 255
        
        # Draw arrows for matched pairs
        for align in alignment_data['alignments']:
            ref_pos = align['reference'].center
            test_pos = align['test'].center
            
            # Calculate shift
            shift_dist = np.linalg.norm(
                np.array(test_pos) - np.array(ref_pos)
            )
            
            # Color based on shift magnitude
            if shift_dist < 20:
                color = (0, 255, 0)  # Green - minimal shift
            elif shift_dist < 50:
                color = (255, 165, 0)  # Orange - moderate shift
            else:
                color = (255, 0, 0)  # Red - significant shift
            
            # Draw arrow from reference to test position
            cv2.arrowedLine(canvas, ref_pos, test_pos, color, 2, tipLength=0.3)
            
            # Draw circles at endpoints
            cv2.circle(canvas, ref_pos, 5, (0, 0, 255), -1)  # Blue - reference
            cv2.circle(canvas, test_pos, 5, color, -1)
            
            # Add text label
            mid_point = (
                (ref_pos[0] + test_pos[0]) // 2,
                (ref_pos[1] + test_pos[1]) // 2
            )
            cv2.putText(canvas, f"{shift_dist:.0f}px", mid_point,
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
        
        # Add legend
        cv2.putText(canvas, "Location Shifts", (20, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.circle(canvas, (20, 60), 5, (0, 0, 255), -1)
        cv2.putText(canvas, "Reference Position", (30, 65),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        cv2.circle(canvas, (20, 90), 5, (0, 255, 0), -1)
        cv2.putText(canvas, "Minimal Shift (<20px)", (30, 95),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
        return canvas
    
    @staticmethod
    def create_zone_comparison_chart(ref_detections, test_detections):
        """Create bar chart comparing zone distributions"""
        zones = ['top-left', 'top-center', 'top-right',
                'middle-left', 'center', 'middle-right',
                'bottom-left', 'bottom-center', 'bottom-right']
        
        ref_counts = {zone: 0 for zone in zones}
        test_counts = {zone: 0 for zone in zones}
        
        for det in ref_detections:
            if det.zone in ref_counts:
                ref_counts[det.zone] += 1
        
        for det in test_detections:
            if det.zone in test_counts:
                test_counts[det.zone] += 1
        
        # Create bar chart
        x = np.arange(len(zones))
        width = 0.35
        
        fig, ax = plt.subplots(figsize=(12, 6))
        bars1 = ax.bar(x - width/2, [ref_counts[z] for z in zones], width, 
                      label='Reference', color='steelblue')
        bars2 = ax.bar(x + width/2, [test_counts[z] for z in zones], width,
                      label='Test', color='coral')
        
        ax.set_xlabel('Zone', fontsize=12, fontweight='bold')
        ax.set_ylabel('Text Count', fontsize=12, fontweight='bold')
        ax.set_title('Zone-by-Zone Text Distribution Comparison', 
                    fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(zones, rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{int(height)}',
                           ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        
        # Convert to image
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        img = Image.open(buf)
        plt.close()
        
        return np.array(img)
    
    @staticmethod
    def create_confidence_distribution(detections, title="Confidence Distribution"):
        """Create histogram of confidence scores"""
        if not detections:
            return None
        
        confidences = [d.confidence for d in detections]
        
        plt.figure(figsize=(10, 6))
        plt.hist(confidences, bins=20, color='skyblue', edgecolor='black', alpha=0.7)
        plt.axvline(np.mean(confidences), color='red', linestyle='--', 
                   linewidth=2, label=f'Mean: {np.mean(confidences):.2f}')
        plt.axvline(np.median(confidences), color='green', linestyle='--',
                   linewidth=2, label=f'Median: {np.median(confidences):.2f}')
        
        plt.xlabel('Confidence Score', fontsize=12, fontweight='bold')
        plt.ylabel('Frequency', fontsize=12, fontweight='bold')
        plt.title(title, fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(axis='y', alpha=0.3)
        
        # Convert to image
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        img = Image.open(buf)
        plt.close()
        
        return np.array(img)
    
    @staticmethod
    def create_summary_dashboard(comparison_results, ref_image, test_image,
                                 ref_detections, test_detections):
        """Create comprehensive summary dashboard"""
        # Create figure with subplots
        fig = plt.figure(figsize=(20, 12))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # 1. Reference image
        ax1 = fig.add_subplot(gs[0, 0])
        ax1.imshow(cv2.cvtColor(ref_image, cv2.COLOR_BGR2RGB))
        ax1.set_title('Reference Label', fontweight='bold')
        ax1.axis('off')
        
        # 2. Test image
        ax2 = fig.add_subplot(gs[0, 1])
        ax2.imshow(cv2.cvtColor(test_image, cv2.COLOR_BGR2RGB))
        ax2.set_title('Test Label', fontweight='bold')
        ax2.axis('off')
        
        # 3. Accuracy gauge
        ax3 = fig.add_subplot(gs[0, 2])
        accuracy = comparison_results.get('accuracy', 0)
        colors_list = ['#d32f2f', '#f57c00', '#fbc02d', '#689f38', '#388e3c']
        color_index = min(int(accuracy / 20), 4)
        ax3.barh([0], [accuracy], color=colors_list[color_index])
        ax3.set_xlim(0, 100)
        ax3.set_ylim(-0.5, 0.5)
        ax3.set_xlabel('Accuracy (%)', fontweight='bold')
        ax3.set_title(f'Overall Accuracy: {accuracy:.1f}%', fontweight='bold')
        ax3.set_yticks([])
        
        # 4. Zone comparison
        ax4 = fig.add_subplot(gs[1, :])
        zones = ['top-left', 'top-center', 'top-right',
                'middle-left', 'center', 'middle-right',
                'bottom-left', 'bottom-center', 'bottom-right']
        ref_counts = [sum(1 for d in ref_detections if d.zone == z) for z in zones]
        test_counts = [sum(1 for d in test_detections if d.zone == z) for z in zones]
        
        x = np.arange(len(zones))
        width = 0.35
        ax4.bar(x - width/2, ref_counts, width, label='Reference', color='steelblue')
        ax4.bar(x + width/2, test_counts, width, label='Test', color='coral')
        ax4.set_xlabel('Zone', fontweight='bold')
        ax4.set_ylabel('Text Count', fontweight='bold')
        ax4.set_title('Zone Distribution Comparison', fontweight='bold')
        ax4.set_xticks(x)
        ax4.set_xticklabels(zones, rotation=45, ha='right')
        ax4.legend()
        ax4.grid(axis='y', alpha=0.3)
        
        # 5. Statistics summary
        ax5 = fig.add_subplot(gs[2, 0])
        ax5.axis('off')
        stats_text = f"""
DETECTION STATISTICS

Reference: {len(ref_detections)} texts
Test: {len(test_detections)} texts

Matches: {len(comparison_results.get('matches', []))}
Missing: {len(comparison_results.get('missing', []))}
Extra: {len(comparison_results.get('extra', []))}

Location Shifts: {len(comparison_results.get('location_shifts', []))}
Zone Mismatches: {len(comparison_results.get('zone_mismatches', []))}
"""
        ax5.text(0.1, 0.5, stats_text, fontsize=11, family='monospace',
                verticalalignment='center')
        
        # 6. Confidence comparison
        ax6 = fig.add_subplot(gs[2, 1])
        ref_conf = [d.confidence for d in ref_detections] if ref_detections else [0]
        test_conf = [d.confidence for d in test_detections] if test_detections else [0]
        
        ax6.boxplot([ref_conf, test_conf], labels=['Reference', 'Test'])
        ax6.set_ylabel('Confidence Score', fontweight='bold')
        ax6.set_title('Confidence Score Distribution', fontweight='bold')
        ax6.grid(axis='y', alpha=0.3)
        
        # 7. Issues summary
        ax7 = fig.add_subplot(gs[2, 2])
        ax7.axis('off')
        
        issues_text = "KEY ISSUES:\n\n"
        if accuracy >= 95:
            issues_text += "✓ Excellent accuracy\n"
        elif accuracy >= 85:
            issues_text += "⚠ Good accuracy\n"
        else:
            issues_text += "✗ Low accuracy\n"
        
        if len(comparison_results.get('location_shifts', [])) > 0:
            issues_text += f"⚠ {len(comparison_results.get('location_shifts', []))} position shifts\n"
        else:
            issues_text += "✓ No position shifts\n"
        
        if len(comparison_results.get('missing', [])) > 0:
            issues_text += f"✗ {len(comparison_results.get('missing', []))} missing texts\n"
        else:
            issues_text += "✓ No missing texts\n"
        
        ax7.text(0.1, 0.5, issues_text, fontsize=11, family='monospace',
                verticalalignment='center')
        
        plt.suptitle('Label Inspection Summary Dashboard', 
                    fontsize=16, fontweight='bold', y=0.98)
        
        # Convert to image
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        img = Image.open(buf)
        plt.close()
        
        return np.array(img)


# Export
__all__ = ['VisualizationEngine']
