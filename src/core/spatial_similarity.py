"""
Spatial distance calculator for combined similarity metrics.
"""

import math
from typing import List, Tuple, Dict, Optional, Any, Union
from dataclasses import dataclass
from .data_models import MusicFeatures
from .segment_extractor import MelodySegment
from .alignment_similarity import AlignmentResult


@dataclass
class SpatialSimilarityResult:
    """Result of spatial similarity calculation."""
    overall_similarity: float
    tempo_similarity: float
    loudness_similarity: float
    rhythm_similarity: float
    melodic_similarity: float
    structural_similarity: float
    spatial_distance: float
    feature_weights: Dict[str, float]


class SpatialSimilarityCalculator:
    """Calculate spatial similarity using multiple metrics and distance measures."""
    
    def __init__(self, weights: Optional[Dict[str, float]] = None):
        """
        Initialize with custom feature weights.
        
        Args:
            weights: Dictionary of feature weights. Default weights:
                - tempo: 0.2
                - loudness: 0.15
                - rhythm: 0.25
                - melody: 0.25
                - structure: 0.15
        """
        self.weights = weights or {
            'tempo': 0.2,
            'loudness': 0.15,
            'rhythm': 0.25,
            'melody': 0.25,
            'structure': 0.15
        }
        
        # Normalize weights
        total_weight = sum(self.weights.values())
        if total_weight > 0:
            self.weights = {k: v / total_weight for k, v in self.weights.items()}
    
    def calculate_similarity(self, features1: Union[MusicFeatures, MelodySegment], 
                          features2: Union[MusicFeatures, MelodySegment]) -> SpatialSimilarityResult:
        """Calculate comprehensive spatial similarity between two music features."""
        
        # Calculate individual similarity metrics
        tempo_sim = self._calculate_tempo_similarity(features1, features2)
        loudness_sim = self._calculate_loudness_similarity(features1, features2)
        rhythm_sim = self._calculate_rhythm_similarity(features1, features2)
        melodic_sim = self._calculate_melodic_similarity(features1, features2)
        structural_sim = self._calculate_structural_similarity(features1, features2)
        
        # Calculate weighted overall similarity
        overall_similarity = (
            tempo_sim * self.weights['tempo'] +
            loudness_sim * self.weights['loudness'] +
            rhythm_sim * self.weights['rhythm'] +
            melodic_sim * self.weights['melody'] +
            structural_sim * self.weights['structure']
        )
        
        # Calculate spatial distance (inverse of similarity)
        spatial_distance = 1.0 - overall_similarity
        
        return SpatialSimilarityResult(
            overall_similarity=overall_similarity,
            tempo_similarity=tempo_sim,
            loudness_similarity=loudness_sim,
            rhythm_similarity=rhythm_sim,
            melodic_similarity=melodic_sim,
            structural_similarity=structural_sim,
            spatial_distance=spatial_distance,
            feature_weights=self.weights.copy()
        )
    
    def _calculate_tempo_similarity(self, features1: Union[MusicFeatures, MelodySegment], 
                                  features2: Union[MusicFeatures, MelodySegment]) -> float:
        """Calculate tempo similarity between two features."""
        tempo1 = self._get_tempo(features1)
        tempo2 = self._get_tempo(features2)
        
        if tempo1 == 0 or tempo2 == 0:
            return 0.0
        
        # Calculate relative tempo difference
        tempo_ratio = min(tempo1, tempo2) / max(tempo1, tempo2)
        
        # Convert to similarity (0-1 scale)
        # Perfect match = 1.0, very different = 0.0
        similarity = tempo_ratio ** 0.5  # Square root for gentler falloff
        
        return similarity
    
    def _calculate_loudness_similarity(self, features1: Union[MusicFeatures, MelodySegment], 
                                     features2: Union[MusicFeatures, MelodySegment]) -> float:
        """Calculate loudness similarity between two features."""
        loudness1 = self._get_loudness(features1)
        loudness2 = self._get_loudness(features2)
        
        # Calculate absolute difference
        diff = abs(loudness1 - loudness2)
        
        # Convert to similarity (0-1 scale)
        # Difference of 0 = 1.0, difference of 4+ = 0.0
        similarity = max(0.0, 1.0 - (diff / 4.0))
        
        return similarity
    
    def _calculate_rhythm_similarity(self, features1: Union[MusicFeatures, MelodySegment], 
                                   features2: Union[MusicFeatures, MelodySegment]) -> float:
        """Calculate rhythm similarity between two features."""
        if isinstance(features1, MelodySegment) and isinstance(features2, MelodySegment):
            return self._calculate_segment_rhythm_similarity(features1, features2)
        else:
            return self._calculate_feature_rhythm_similarity(features1, features2)
    
    def _calculate_segment_rhythm_similarity(self, segment1: MelodySegment, 
                                          segment2: MelodySegment) -> float:
        """Calculate rhythm similarity between two segments."""
        durations1 = segment1.durations
        durations2 = segment2.durations
        
        if not durations1 or not durations2:
            return 0.0
        
        # Normalize durations
        norm_durations1 = self._normalize_durations(durations1)
        norm_durations2 = self._normalize_durations(durations2)
        
        # Calculate rhythm pattern similarity
        return self._calculate_rhythm_pattern_similarity(norm_durations1, norm_durations2)
    
    def _calculate_feature_rhythm_similarity(self, features1: MusicFeatures, 
                                           features2: MusicFeatures) -> float:
        """Calculate rhythm similarity between two feature sets."""
        # Use rhythmic complexity and note density
        complexity1 = features1.rhythmic_complexity
        complexity2 = features2.rhythmic_complexity
        density1 = features1.note_density
        density2 = features2.note_density
        
        # Calculate similarity for each metric
        complexity_sim = self._calculate_metric_similarity(complexity1, complexity2)
        density_sim = self._calculate_metric_similarity(density1, density2)
        
        # Combine with equal weights
        return (complexity_sim + density_sim) / 2.0
    
    def _calculate_melodic_similarity(self, features1: Union[MusicFeatures, MelodySegment], 
                                   features2: Union[MusicFeatures, MelodySegment]) -> float:
        """Calculate melodic similarity between two features."""
        if isinstance(features1, MelodySegment) and isinstance(features2, MelodySegment):
            return self._calculate_segment_melodic_similarity(features1, features2)
        else:
            return self._calculate_feature_melodic_similarity(features1, features2)
    
    def _calculate_segment_melodic_similarity(self, segment1: MelodySegment, 
                                           segment2: MelodySegment) -> float:
        """Calculate melodic similarity between two segments."""
        pitches1 = [p for p in segment1.pitches if p > 0]
        pitches2 = [p for p in segment2.pitches if p > 0]
        
        if not pitches1 or not pitches2:
            return 0.0
        
        # Calculate pitch class similarity
        pitch_classes1 = [p % 12 for p in pitches1]
        pitch_classes2 = [p % 12 for p in pitches2]
        
        # Calculate interval similarity
        intervals1 = segment1.intervals
        intervals2 = segment2.intervals
        
        # Combine pitch class and interval similarities
        pitch_class_sim = self._calculate_pitch_class_similarity(pitch_classes1, pitch_classes2)
        interval_sim = self._calculate_interval_similarity(intervals1, intervals2)
        
        return (pitch_class_sim + interval_sim) / 2.0
    
    def _calculate_feature_melodic_similarity(self, features1: MusicFeatures, 
                                            features2: MusicFeatures) -> float:
        """Calculate melodic similarity between two feature sets."""
        range1 = features1.melodic_range
        range2 = features2.melodic_range
        
        # Calculate range similarity
        range_sim = self._calculate_metric_similarity(range1, range2)
        
        # If we have pitch classes, use them too
        if features1.pitch_classes and features2.pitch_classes:
            pitch_class_sim = self._calculate_pitch_class_similarity(
                features1.pitch_classes, features2.pitch_classes
            )
            return (range_sim + pitch_class_sim) / 2.0
        
        return range_sim
    
    def _calculate_structural_similarity(self, features1: Union[MusicFeatures, MelodySegment], 
                                      features2: Union[MusicFeatures, MelodySegment]) -> float:
        """Calculate structural similarity between two features."""
        # Use key signature and time signature
        key1 = self._get_key_signature(features1)
        key2 = self._get_key_signature(features2)
        time1 = self._get_time_signature(features1)
        time2 = self._get_time_signature(features2)
        
        # Calculate key similarity
        key_sim = 1.0 if key1 == key2 else 0.0
        
        # Calculate time signature similarity
        time_sim = 1.0 if time1 == time2 else 0.0
        
        return (key_sim + time_sim) / 2.0
    
    def _get_tempo(self, features: Union[MusicFeatures, MelodySegment]) -> float:
        """Get tempo from features or segment."""
        if isinstance(features, MelodySegment):
            return features.segment_features.get('tempo', 120.0)
        else:
            return features.tempo_estimate
    
    def _get_loudness(self, features: Union[MusicFeatures, MelodySegment]) -> float:
        """Get loudness from features or segment."""
        if isinstance(features, MelodySegment):
            return features.segment_features.get('average_loudness', 4.0)
        else:
            return features.average_loudness
    
    def _get_key_signature(self, features: Union[MusicFeatures, MelodySegment]) -> str:
        """Get key signature from features or segment."""
        if isinstance(features, MelodySegment):
            return "C"  # Default for segments
        else:
            return features.key_signature
    
    def _get_time_signature(self, features: Union[MusicFeatures, MelodySegment]) -> str:
        """Get time signature from features or segment."""
        if isinstance(features, MelodySegment):
            return "4/4"  # Default for segments
        else:
            return features.time_signature
    
    def _normalize_durations(self, durations: List[float]) -> List[float]:
        """Normalize duration sequence."""
        if not durations:
            return []
        
        total = sum(durations)
        if total == 0:
            return durations
        
        return [d / total for d in durations]
    
    def _calculate_rhythm_pattern_similarity(self, durations1: List[float], 
                                          durations2: List[float]) -> float:
        """Calculate similarity between rhythm patterns."""
        # Use dynamic time warping for rhythm alignment
        dtw_distance = self._dynamic_time_warping(durations1, durations2)
        
        # Convert distance to similarity
        max_distance = len(durations1) + len(durations2)
        similarity = max(0.0, 1.0 - (dtw_distance / max_distance))
        
        return similarity
    
    def _dynamic_time_warping(self, seq1: List[float], seq2: List[float]) -> float:
        """Calculate dynamic time warping distance."""
        m, n = len(seq1), len(seq2)
        
        # Initialize DTW matrix
        dtw = [[float('inf')] * (n + 1) for _ in range(m + 1)]
        dtw[0][0] = 0
        
        # Fill DTW matrix
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                cost = abs(seq1[i-1] - seq2[j-1])
                dtw[i][j] = cost + min(
                    dtw[i-1][j],      # insertion
                    dtw[i][j-1],      # deletion
                    dtw[i-1][j-1]      # match
                )
        
        return dtw[m][n]
    
    def _calculate_metric_similarity(self, value1: float, value2: float) -> float:
        """Calculate similarity between two metric values."""
        if value1 == 0 and value2 == 0:
            return 1.0
        
        if value1 == 0 or value2 == 0:
            return 0.0
        
        # Calculate relative difference
        ratio = min(value1, value2) / max(value1, value2)
        return ratio
    
    def _calculate_pitch_class_similarity(self, classes1: List[str], 
                                        classes2: List[str]) -> float:
        """Calculate similarity between pitch class sequences."""
        if not classes1 or not classes2:
            return 0.0
        
        # Create pitch class histograms
        hist1 = [0] * 12
        hist2 = [0] * 12
        
        # Convert pitch class strings to integers
        pitch_map = {
            'c': 0, 'c#': 1, 'd-': 1, 'd': 2, 'd#': 3, 'e-': 3, 'e': 4, 'e#': 5,
            'f-': 4, 'f': 5, 'f#': 6, 'g-': 6, 'g': 7, 'g#': 8, 'a-': 8, 'a': 9,
            'a#': 10, 'b-': 10, 'b': 11, 'b#': 0
        }
        
        for pc in classes1:
            if isinstance(pc, str) and pc.lower() in pitch_map:
                pc_int = pitch_map[pc.lower()]
                if 0 <= pc_int < 12:
                    hist1[pc_int] += 1
            elif isinstance(pc, int) and 0 <= pc < 12:
                hist1[pc] += 1
        
        for pc in classes2:
            if isinstance(pc, str) and pc.lower() in pitch_map:
                pc_int = pitch_map[pc.lower()]
                if 0 <= pc_int < 12:
                    hist2[pc_int] += 1
            elif isinstance(pc, int) and 0 <= pc < 12:
                hist2[pc] += 1
        
        # Normalize histograms
        total1 = sum(hist1)
        total2 = sum(hist2)
        
        if total1 == 0 or total2 == 0:
            return 0.0
        
        hist1 = [h / total1 for h in hist1]
        hist2 = [h / total2 for h in hist2]
        
        # Calculate cosine similarity
        return self._cosine_similarity(hist1, hist2)
    
    def _calculate_interval_similarity(self, intervals1: List[int], 
                                     intervals2: List[int]) -> float:
        """Calculate similarity between interval sequences."""
        if not intervals1 or not intervals2:
            return 0.0
        
        # Create interval histograms
        hist1 = [0] * 25  # -12 to +12
        hist2 = [0] * 25
        
        for interval in intervals1:
            if -12 <= interval <= 12:
                hist1[interval + 12] += 1
        
        for interval in intervals2:
            if -12 <= interval <= 12:
                hist2[interval + 12] += 1
        
        # Normalize histograms
        total1 = sum(hist1)
        total2 = sum(hist2)
        
        if total1 == 0 or total2 == 0:
            return 0.0
        
        hist1 = [h / total1 for h in hist1]
        hist2 = [h / total2 for h in hist2]
        
        # Calculate cosine similarity
        return self._cosine_similarity(hist1, hist2)
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        if len(vec1) != len(vec2):
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1_squared = sum(a * a for a in vec1)
        norm2_squared = sum(b * b for b in vec2)
        
        # Ensure non-negative values before taking square root
        norm1_squared = max(0.0, norm1_squared)
        norm2_squared = max(0.0, norm2_squared)
        
        norm1 = math.sqrt(norm1_squared)
        norm2 = math.sqrt(norm2_squared)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def find_most_similar(self, target: Union[MusicFeatures, MelodySegment], 
                         candidates: List[Union[MusicFeatures, MelodySegment]], 
                         top_k: int = 5) -> List[Tuple[Union[MusicFeatures, MelodySegment], SpatialSimilarityResult]]:
        """Find the most similar candidates to a target."""
        similarities = []
        
        for candidate in candidates:
            if candidate == target:
                continue
            
            similarity = self.calculate_similarity(target, candidate)
            similarities.append((candidate, similarity))
        
        # Sort by overall similarity (descending)
        similarities.sort(key=lambda x: x[1].overall_similarity, reverse=True)
        
        return similarities[:top_k]
