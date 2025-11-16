"""
Spatial Analysis Utilities
Advanced spatial processing and analytics for label inspection
"""

import numpy as np
from typing import List, Tuple, Dict
from dataclasses import dataclass
import cv2


@dataclass
class SpatialMetrics:
    """Spatial metrics for a set of detections"""
    centroid: Tuple[float, float]
    spread: float  # Standard deviation of positions
    density: float  # Detections per unit area
    clustering_score: float  # How clustered vs dispersed
    
    
class SpatialAnalyzer:
    """Advanced spatial analysis tools"""
    
    @staticmethod
    def calculate_centroid(detections) -> Tuple[float, float]:
        """Calculate center of mass for all detections"""
        if not detections:
            return (0, 0)
        
        centers = [d.center for d in detections]
        cx = np.mean([c[0] for c in centers])
        cy = np.mean([c[1] for c in centers])
        return (cx, cy)
    
    @staticmethod
    def calculate_spread(detections) -> float:
        """Calculate spatial spread (standard deviation)"""
        if len(detections) < 2:
            return 0.0
        
        centers = np.array([d.center for d in detections])
        return np.std(centers)
    
    @staticmethod
    def calculate_density(detections, image_shape) -> float:
        """Calculate text density (detections per 10k pixels)"""
        if not detections:
            return 0.0
        
        h, w = image_shape[:2]
        area = h * w
        return (len(detections) / area) * 10000
    
    @staticmethod
    def calculate_clustering_score(detections) -> float:
        """Calculate how clustered the detections are (0-1)"""
        if len(detections) < 3:
            return 0.0
        
        centers = np.array([d.center for d in detections])
        
        # Calculate pairwise distances
        distances = []
        for i in range(len(centers)):
            for j in range(i + 1, len(centers)):
                dist = np.linalg.norm(centers[i] - centers[j])
                distances.append(dist)
        
        if not distances:
            return 0.0
        
        # Normalize: smaller average distance = more clustered
        avg_dist = np.mean(distances)
        max_possible = np.linalg.norm(np.array([1000, 1000]))  # Assume max 1000x1000
        
        clustering = 1.0 - (avg_dist / max_possible)
        return max(0.0, min(1.0, clustering))
    
    @staticmethod
    def get_spatial_metrics(detections, image_shape) -> SpatialMetrics:
        """Get all spatial metrics"""
        return SpatialMetrics(
            centroid=SpatialAnalyzer.calculate_centroid(detections),
            spread=SpatialAnalyzer.calculate_spread(detections),
            density=SpatialAnalyzer.calculate_density(detections, image_shape),
            clustering_score=SpatialAnalyzer.calculate_clustering_score(detections)
        )
    
    @staticmethod
    def find_nearest_neighbor(detection, others) -> Tuple[any, float]:
        """Find nearest detection and distance"""
        if not others:
            return None, float('inf')
        
        min_dist = float('inf')
        nearest = None
        
        for other in others:
            if other == detection:
                continue
            
            dist = np.linalg.norm(
                np.array(detection.center) - np.array(other.center)
            )
            
            if dist < min_dist:
                min_dist = dist
                nearest = other
        
        return nearest, min_dist
    
    @staticmethod
    def cluster_by_proximity(detections, max_distance=50) -> List[List]:
        """Cluster detections by spatial proximity"""
        if not detections:
            return []
        
        clusters = []
        remaining = detections.copy()
        
        while remaining:
            # Start new cluster with first remaining detection
            cluster = [remaining.pop(0)]
            
            # Find all detections within max_distance
            changed = True
            while changed:
                changed = False
                to_remove = []
                
                for det in remaining:
                    for cluster_det in cluster:
                        dist = np.linalg.norm(
                            np.array(det.center) - np.array(cluster_det.center)
                        )
                        if dist <= max_distance:
                            cluster.append(det)
                            to_remove.append(det)
                            changed = True
                            break
                
                for det in to_remove:
                    remaining.remove(det)
            
            clusters.append(cluster)
        
        return clusters
    
    @staticmethod
    def align_detections(ref_detections, test_detections) -> Dict:
        """Align test detections to reference using spatial matching"""
        alignments = []
        unmatched_ref = ref_detections.copy()
        unmatched_test = test_detections.copy()
        
        # Sort by area (larger first) for stable matching
        unmatched_ref.sort(key=lambda d: d.area, reverse=True)
        unmatched_test.sort(key=lambda d: d.area, reverse=True)
        
        # Match by proximity and text similarity
        from difflib import SequenceMatcher
        
        for ref_det in ref_detections:
            best_match = None
            best_score = 0
            
            for test_det in unmatched_test:
                # Calculate position distance
                pos_dist = np.linalg.norm(
                    np.array(ref_det.center) - np.array(test_det.center)
                )
                
                # Calculate text similarity
                text_sim = SequenceMatcher(
                    None, ref_det.text.lower(), test_det.text.lower()
                ).ratio()
                
                # Combined score (favor text similarity more)
                pos_score = max(0, 1.0 - (pos_dist / 500))  # Normalize distance
                combined_score = 0.7 * text_sim + 0.3 * pos_score
                
                if combined_score > best_score and combined_score > 0.5:
                    best_score = combined_score
                    best_match = test_det
            
            if best_match:
                alignments.append({
                    'reference': ref_det,
                    'test': best_match,
                    'match_score': best_score
                })
                
                if ref_det in unmatched_ref:
                    unmatched_ref.remove(ref_det)
                if best_match in unmatched_test:
                    unmatched_test.remove(best_match)
        
        return {
            'alignments': alignments,
            'unmatched_reference': unmatched_ref,
            'unmatched_test': unmatched_test
        }
    
    @staticmethod
    def calculate_layout_similarity(ref_detections, test_detections) -> float:
        """Calculate overall layout similarity (0-1)"""
        if not ref_detections or not test_detections:
            return 0.0
        
        # Get spatial metrics for both
        ref_centers = np.array([d.center for d in ref_detections])
        test_centers = np.array([d.center for d in test_detections])
        
        # Calculate centroids
        ref_centroid = np.mean(ref_centers, axis=0)
        test_centroid = np.mean(test_centers, axis=0)
        
        # Centroid distance (normalized)
        centroid_dist = np.linalg.norm(ref_centroid - test_centroid)
        centroid_score = max(0, 1.0 - (centroid_dist / 500))
        
        # Spread similarity
        ref_spread = np.std(ref_centers)
        test_spread = np.std(test_centers)
        spread_diff = abs(ref_spread - test_spread)
        spread_score = max(0, 1.0 - (spread_diff / 500))
        
        # Count similarity
        count_ratio = min(len(ref_detections), len(test_detections)) / max(len(ref_detections), len(test_detections))
        
        # Combined score
        layout_similarity = 0.4 * centroid_score + 0.3 * spread_score + 0.3 * count_ratio
        
        return layout_similarity
    
    @staticmethod
    def detect_rotation(ref_detections, test_detections) -> float:
        """Detect if test image is rotated relative to reference (in degrees)"""
        if len(ref_detections) < 3 or len(test_detections) < 3:
            return 0.0
        
        try:
            ref_centers = np.array([d.center for d in ref_detections[:5]])
            test_centers = np.array([d.center for d in test_detections[:5]])
            
            # Use PCA to find principal axis
            from scipy.linalg import eig
            
            # Reference principal axis
            ref_cov = np.cov(ref_centers.T)
            ref_vals, ref_vecs = eig(ref_cov)
            ref_angle = np.arctan2(ref_vecs[1, 0], ref_vecs[0, 0])
            
            # Test principal axis
            test_cov = np.cov(test_centers.T)
            test_vals, test_vecs = eig(test_cov)
            test_angle = np.arctan2(test_vecs[1, 0], test_vecs[0, 0])
            
            # Angle difference
            angle_diff = np.degrees(test_angle - ref_angle)
            
            # Normalize to -180 to 180
            while angle_diff > 180:
                angle_diff -= 360
            while angle_diff < -180:
                angle_diff += 360
            
            return angle_diff
        
        except:
            return 0.0
    
    @staticmethod
    def detect_scale_change(ref_detections, test_detections) -> float:
        """Detect if test image is scaled relative to reference (ratio)"""
        if not ref_detections or not test_detections:
            return 1.0
        
        # Calculate average text area for both
        ref_avg_area = np.mean([d.area for d in ref_detections])
        test_avg_area = np.mean([d.area for d in test_detections])
        
        if ref_avg_area == 0:
            return 1.0
        
        scale_ratio = np.sqrt(test_avg_area / ref_avg_area)
        return scale_ratio
    
    @staticmethod
    def create_density_map(detections, image_shape, grid_size=20):
        """Create a density heatmap"""
        h, w = image_shape[:2]
        density_map = np.zeros((grid_size, grid_size))
        
        cell_h = h / grid_size
        cell_w = w / grid_size
        
        for det in detections:
            x, y = det.center
            grid_x = int(x / cell_w)
            grid_y = int(y / cell_h)
            
            if 0 <= grid_x < grid_size and 0 <= grid_y < grid_size:
                density_map[grid_y, grid_x] += 1
        
        return density_map
    
    @staticmethod
    def find_reading_order(detections) -> List:
        """Order detections by typical reading order (top-to-bottom, left-to-right)"""
        if not detections:
            return []
        
        # Sort by y-coordinate (top to bottom), then x-coordinate (left to right)
        sorted_dets = sorted(detections, key=lambda d: (d.center[1], d.center[0]))
        
        # Group by horizontal rows (tolerance: 30 pixels)
        rows = []
        current_row = [sorted_dets[0]]
        current_y = sorted_dets[0].center[1]
        
        for det in sorted_dets[1:]:
            if abs(det.center[1] - current_y) < 30:
                current_row.append(det)
            else:
                # Sort current row by x-coordinate
                current_row.sort(key=lambda d: d.center[0])
                rows.append(current_row)
                current_row = [det]
                current_y = det.center[1]
        
        # Add last row
        if current_row:
            current_row.sort(key=lambda d: d.center[0])
            rows.append(current_row)
        
        # Flatten rows
        ordered = [det for row in rows for det in row]
        
        return ordered


class LayoutComparator:
    """Compare layouts between reference and test"""
    
    @staticmethod
    def compare_layouts(ref_detections, test_detections, image_shape) -> Dict:
        """Comprehensive layout comparison"""
        analyzer = SpatialAnalyzer()
        
        ref_metrics = analyzer.get_spatial_metrics(ref_detections, image_shape)
        test_metrics = analyzer.get_spatial_metrics(test_detections, image_shape)
        
        layout_similarity = analyzer.calculate_layout_similarity(ref_detections, test_detections)
        rotation = analyzer.detect_rotation(ref_detections, test_detections)
        scale = analyzer.detect_scale_change(ref_detections, test_detections)
        
        alignment = analyzer.align_detections(ref_detections, test_detections)
        
        # Calculate average position shift for matched pairs
        shifts = []
        for align in alignment['alignments']:
            ref_pos = np.array(align['reference'].center)
            test_pos = np.array(align['test'].center)
            shift = np.linalg.norm(test_pos - ref_pos)
            shifts.append(shift)
        
        avg_shift = np.mean(shifts) if shifts else 0
        
        return {
            'reference_metrics': ref_metrics,
            'test_metrics': test_metrics,
            'layout_similarity': layout_similarity,
            'rotation_degrees': rotation,
            'scale_ratio': scale,
            'average_position_shift': avg_shift,
            'alignment_data': alignment,
            'matched_pairs': len(alignment['alignments']),
            'unmatched_reference': len(alignment['unmatched_reference']),
            'unmatched_test': len(alignment['unmatched_test'])
        }


# Export main classes
__all__ = ['SpatialAnalyzer', 'LayoutComparator', 'SpatialMetrics']
