"""
Comprehensive similarity analyzer combining all similarity metrics.
"""

import math
from typing import List, Tuple, Dict, Optional, Any, Union
from dataclasses import dataclass
from pathlib import Path

from .data_models import MusicFeatures
from .segment_extractor import SegmentExtractor, MelodySegment
from .alignment_similarity import AlignmentSimilarity, AlignmentResult
from .spatial_similarity import SpatialSimilarityCalculator, SpatialSimilarityResult
from .structural_similarity import StructuralSimilarityAnalyzer, StructuralSimilarityResult


@dataclass
class ComprehensiveSimilarityResult:
    """Result of comprehensive similarity analysis."""
    overall_similarity: float
    spatial_similarity: SpatialSimilarityResult
    alignment_similarity: Optional[AlignmentResult]
    segment_similarity: Optional[float]
    structural_similarity: Optional[StructuralSimilarityResult] = None
    similarity_breakdown: Dict[str, float] = None
    analysis_method: str = "comprehensive"
    confidence_score: float = 0.5


class ComprehensiveSimilarityAnalyzer:
    """Comprehensive similarity analyzer combining multiple approaches."""
    
    def __init__(self, 
                 spatial_weights: Optional[Dict[str, float]] = None,
                 alignment_weights: Optional[Dict[str, float]] = None,
                 use_segments: bool = True,
                 segment_length: int = 8):
        """
        Initialize comprehensive similarity analyzer.
        
        Args:
            spatial_weights: Weights for spatial similarity metrics
            alignment_weights: Weights for alignment similarity metrics
            use_segments: Whether to use segment-based analysis
            segment_length: Length of segments for analysis
        """
        self.segment_extractor = SegmentExtractor()
        self.alignment_similarity = AlignmentSimilarity()
        self.spatial_calculator = SpatialSimilarityCalculator(spatial_weights)
        self.structural_analyzer = StructuralSimilarityAnalyzer()
        self.use_segments = use_segments
        self.segment_length = segment_length
        
        # Cache for segments to avoid re-reading files
        # Limit cache size to prevent memory issues (keep only last 100 files)
        self._segment_cache: Dict[str, List[MelodySegment]] = {}
        self._max_cache_size = 100  # Limit cache to prevent memory issues
        
        # Default alignment weights
        self.alignment_weights = alignment_weights or {
            'pitch': 0.4,
            'rhythm': 0.3,
            'structure': 0.3
        }
    
    def _get_cached_segments(self, file_path: str):
        """Get segments from cache or extract and cache them."""
        if file_path not in self._segment_cache:
            # Limit cache size - remove oldest entries if cache is full
            if len(self._segment_cache) >= self._max_cache_size:
                # Remove first (oldest) entry
                oldest_key = next(iter(self._segment_cache))
                del self._segment_cache[oldest_key]
            
            try:
                segments = self.segment_extractor.extract_theme_segments(
                    file_path, self.segment_length
                )
                self._segment_cache[file_path] = segments
            except Exception as e:
                # If extraction fails, cache empty list to avoid retrying
                print(f"Warning: Could not extract segments from {file_path}: {e}")
                self._segment_cache[file_path] = []
        return self._segment_cache[file_path]
    
    def clear_cache(self):
        """Clear segment cache to free memory."""
        self._segment_cache.clear()
    
    def analyze_similarity(self, 
                          features1: Union[MusicFeatures, str], 
                          features2: Union[MusicFeatures, str],
                          analysis_type: str = "comprehensive") -> ComprehensiveSimilarityResult:
        """
        Analyze similarity between two music features or files.
        
        Args:
            features1: First music features or file path
            features2: Second music features or file path
            analysis_type: Type of analysis ("comprehensive", "spatial", "alignment", "segment")
        
        Returns:
            ComprehensiveSimilarityResult with detailed similarity analysis
        """
        
        # Convert file paths to features if needed
        if isinstance(features1, str):
            features1 = self._load_features_from_file(features1)
        if isinstance(features2, str):
            features2 = self._load_features_from_file(features2)
        
        if analysis_type == "comprehensive":
            return self._comprehensive_analysis(features1, features2)
        elif analysis_type == "spatial":
            return self._spatial_analysis(features1, features2)
        elif analysis_type == "alignment":
            return self._alignment_analysis(features1, features2)
        elif analysis_type == "segment":
            return self._segment_analysis(features1, features2)
        elif analysis_type == "structural":
            return self._structural_analysis(features1, features2)
        else:
            raise ValueError(f"Unknown analysis type: {analysis_type}")
    
    def _comprehensive_analysis(self, features1: MusicFeatures, 
                               features2: MusicFeatures) -> ComprehensiveSimilarityResult:
        """Perform comprehensive similarity analysis."""
        
        # Calculate spatial similarity
        spatial_result = self.spatial_calculator.calculate_similarity(features1, features2)
        
        # Calculate alignment similarity if segments are available
        alignment_result = None
        segment_similarity = None
        
        if self.use_segments:
            try:
                # Extract segments for alignment analysis (with caching)
                segments1 = self._get_cached_segments(features1.file_path)
                segments2 = self._get_cached_segments(features2.file_path)
                
                if segments1 and segments2:
                    # Find best alignment between segments
                    # Only use first segment if both have segments
                    try:
                        best_alignment, offset1, offset2 = self.alignment_similarity.find_best_alignment(
                            segments1[0], segments2[0]
                        )
                        alignment_result = best_alignment
                        
                        # Calculate segment similarity
                        segment_similarity = self._calculate_segment_similarity(segments1, segments2)
                    except (IndexError, ValueError) as e:
                        # If segment alignment fails, skip alignment analysis
                        # Spatial and structural similarity will still be calculated
                        pass
            
            except Exception as e:
                print(f"Warning: Could not perform segment analysis: {e}")
        
        # Perform structural analysis
        structural_result = self.structural_analyzer.analyze_similarity(features1, features2)
        
        # Calculate overall similarity
        overall_similarity = self._calculate_overall_similarity(
            spatial_result, alignment_result, segment_similarity, structural_result
        )
        
        # Calculate confidence score
        confidence = self._calculate_confidence_score(
            spatial_result, alignment_result, segment_similarity
        )
        
        # Create similarity breakdown
        breakdown = {
            'spatial_similarity': spatial_result.overall_similarity,
            'tempo_similarity': spatial_result.tempo_similarity,
            'loudness_similarity': spatial_result.loudness_similarity,
            'rhythm_similarity': spatial_result.rhythm_similarity,
            'melodic_similarity': spatial_result.melodic_similarity,
            'structural_similarity': spatial_result.structural_similarity,
            'passage_similarity': structural_result.passage_similarity,
            'melodic_contour_similarity': structural_result.melodic_contour_similarity,
            'repetition_pattern_similarity': structural_result.repetition_pattern_similarity,
            'key_signature_match': 1.0 if structural_result.key_signature_match else 0.0,
            'time_signature_match': 1.0 if structural_result.time_signature_match else 0.0
        }
        
        if alignment_result:
            breakdown['alignment_similarity'] = alignment_result.similarity_score
            breakdown['pitch_similarity'] = alignment_result.pitch_similarity
            breakdown['rhythm_alignment_similarity'] = alignment_result.rhythm_similarity
            breakdown['structural_alignment_similarity'] = alignment_result.structural_similarity
        
        if segment_similarity is not None:
            breakdown['segment_similarity'] = segment_similarity
        
        return ComprehensiveSimilarityResult(
            overall_similarity=overall_similarity,
            spatial_similarity=spatial_result,
            alignment_similarity=alignment_result,
            segment_similarity=segment_similarity,
            structural_similarity=structural_result,
            similarity_breakdown=breakdown,
            analysis_method="comprehensive",
            confidence_score=confidence
        )
    
    def _spatial_analysis(self, features1: MusicFeatures, 
                         features2: MusicFeatures) -> ComprehensiveSimilarityResult:
        """Perform spatial similarity analysis only."""
        spatial_result = self.spatial_calculator.calculate_similarity(features1, features2)
        
        breakdown = {
            'spatial_similarity': spatial_result.overall_similarity,
            'tempo_similarity': spatial_result.tempo_similarity,
            'loudness_similarity': spatial_result.loudness_similarity,
            'rhythm_similarity': spatial_result.rhythm_similarity,
            'melodic_similarity': spatial_result.melodic_similarity,
            'structural_similarity': spatial_result.structural_similarity
        }
        
        return ComprehensiveSimilarityResult(
            overall_similarity=spatial_result.overall_similarity,
            spatial_similarity=spatial_result,
            alignment_similarity=None,
            segment_similarity=None,
            similarity_breakdown=breakdown,
            analysis_method="spatial",
            confidence_score=0.8  # High confidence for spatial analysis
        )
    
    def _alignment_analysis(self, features1: MusicFeatures, 
                          features2: MusicFeatures) -> ComprehensiveSimilarityResult:
        """Perform alignment-based similarity analysis."""
        try:
            # Extract segments (with caching)
            segments1 = self._get_cached_segments(features1.file_path)
            segments2 = self._get_cached_segments(features2.file_path)
            
            if not segments1 or not segments2:
                raise ValueError("Could not extract segments for alignment analysis")
            
            # Find best alignment
            best_alignment, offset1, offset2 = self.alignment_similarity.find_best_alignment(
                segments1[0], segments2[0]
            )
            
            breakdown = {
                'alignment_similarity': best_alignment.similarity_score,
                'pitch_similarity': best_alignment.pitch_similarity,
                'rhythm_similarity': best_alignment.rhythm_similarity,
                'structural_similarity': best_alignment.structural_similarity,
                'edit_distance': best_alignment.edit_distance
            }
            
            return ComprehensiveSimilarityResult(
                overall_similarity=best_alignment.similarity_score,
                spatial_similarity=None,
                alignment_similarity=best_alignment,
                segment_similarity=None,
                similarity_breakdown=breakdown,
                analysis_method="alignment",
                confidence_score=0.9  # High confidence for alignment analysis
            )
        
        except Exception as e:
            raise ValueError(f"Alignment analysis failed: {e}")
    
    def _segment_analysis(self, features1: MusicFeatures, 
                         features2: MusicFeatures) -> ComprehensiveSimilarityResult:
        """Perform segment-based similarity analysis."""
        try:
            # Extract segments (with caching)
            segments1 = self._get_cached_segments(features1.file_path)
            segments2 = self._get_cached_segments(features2.file_path)
            
            if not segments1 or not segments2:
                raise ValueError("Could not extract segments for analysis")
            
            # Calculate segment similarity
            segment_similarity = self._calculate_segment_similarity(segments1, segments2)
            
            breakdown = {
                'segment_similarity': segment_similarity,
                'num_segments_1': len(segments1),
                'num_segments_2': len(segments2)
            }
            
            return ComprehensiveSimilarityResult(
                overall_similarity=segment_similarity,
                spatial_similarity=None,
                alignment_similarity=None,
                segment_similarity=segment_similarity,
                similarity_breakdown=breakdown,
                analysis_method="segment",
                confidence_score=0.7  # Medium confidence for segment analysis
            )
        
        except Exception as e:
            raise ValueError(f"Segment analysis failed: {e}")
    
    def _calculate_segment_similarity(self, segments1: List[MelodySegment], 
                                    segments2: List[MelodySegment]) -> float:
        """Calculate similarity between two sets of segments."""
        if not segments1 or not segments2:
            return 0.0
        
        # Calculate similarity between all pairs of segments
        similarities = []
        
        for seg1 in segments1:
            for seg2 in segments2:
                # Use spatial similarity for segments
                spatial_result = self.spatial_calculator.calculate_similarity(seg1, seg2)
                similarities.append(spatial_result.overall_similarity)
        
        # Return average similarity
        return sum(similarities) / len(similarities) if similarities else 0.0
    
    def _calculate_overall_similarity(self, 
                                    spatial_result: SpatialSimilarityResult,
                                    alignment_result: Optional[AlignmentResult],
                                    segment_similarity: Optional[float],
                                    structural_result: Optional[StructuralSimilarityResult] = None) -> float:
        """Calculate overall similarity from all components."""
        components = []
        weights = []
        
        # Spatial similarity (always available)
        components.append(spatial_result.overall_similarity)
        weights.append(0.3)
        
        # Alignment similarity (if available)
        if alignment_result:
            components.append(alignment_result.similarity_score)
            weights.append(0.3)
        
        # Segment similarity (if available)
        if segment_similarity is not None:
            components.append(segment_similarity)
            weights.append(0.2)
        
        # Structural similarity (if available)
        if structural_result:
            components.append(structural_result.overall_similarity)
            weights.append(0.2)
        
        # Normalize weights
        total_weight = sum(weights)
        if total_weight > 0:
            weights = [w / total_weight for w in weights]
        
        # Calculate weighted average
        overall_similarity = sum(c * w for c, w in zip(components, weights))
        
        # Ensure the result is a real number
        if isinstance(overall_similarity, complex):
            overall_similarity = overall_similarity.real
        
        return overall_similarity
    
    def _calculate_confidence_score(self, 
                                  spatial_result: SpatialSimilarityResult,
                                  alignment_result: Optional[AlignmentResult],
                                  segment_similarity: Optional[float]) -> float:
        """Calculate confidence score for the analysis."""
        confidence_factors = []
        
        # Spatial analysis confidence
        confidence_factors.append(0.8)
        
        # Alignment analysis confidence
        if alignment_result:
            confidence_factors.append(0.9)
        
        # Segment analysis confidence
        if segment_similarity is not None:
            confidence_factors.append(0.7)
        
        # Return average confidence
        return sum(confidence_factors) / len(confidence_factors) if confidence_factors else 0.5
    
    def _load_features_from_file(self, file_path: str) -> MusicFeatures:
        """Load features from a file path."""
        # This would typically load from a saved analysis result
        # For now, we'll need to re-analyze the file
        from .parser import KernParser
        
        parser = KernParser()
        return parser.parse_file(file_path)
    
    def find_most_similar(self, 
                         target: Union[MusicFeatures, str],
                         candidates: List[Union[MusicFeatures, str]],
                         analysis_type: str = "comprehensive",
                         top_k: int = 5) -> List[Tuple[Union[MusicFeatures, str], ComprehensiveSimilarityResult]]:
        """Find the most similar candidates to a target."""
        similarities = []
        
        for candidate in candidates:
            if candidate == target:
                continue
            
            try:
                similarity = self.analyze_similarity(target, candidate, analysis_type)
                # Ensure similarity values are real numbers
                if isinstance(similarity.overall_similarity, complex):
                    similarity.overall_similarity = similarity.overall_similarity.real
                if isinstance(similarity.confidence_score, complex):
                    similarity.confidence_score = similarity.confidence_score.real
                similarities.append((candidate, similarity))
            except Exception as e:
                print(f"Warning: Could not analyze similarity with {candidate}: {e}")
                continue
        
        # Sort by overall similarity (descending)
        similarities.sort(key=lambda x: x[1].overall_similarity, reverse=True)
        
        return similarities[:top_k]
    
    def compare_segments(self, 
                        file_path1: str, 
                        file_path2: str,
                        start_note1: int, 
                        end_note1: int,
                        start_note2: int, 
                        end_note2: int) -> ComprehensiveSimilarityResult:
        """Compare specific segments of two files."""
        try:
            # Extract segments
            segment1 = self.segment_extractor.extract_segment(file_path1, start_note1, end_note1)
            segment2 = self.segment_extractor.extract_segment(file_path2, start_note2, end_note2)
            
            # Calculate spatial similarity
            spatial_result = self.spatial_calculator.calculate_similarity(segment1, segment2)
            
            # Calculate alignment similarity
            alignment_result = self.alignment_similarity.calculate_segment_similarity(segment1, segment2)
            
            # Calculate overall similarity
            overall_similarity = (
                spatial_result.overall_similarity * 0.6 +
                alignment_result.similarity_score * 0.4
            )
            
            breakdown = {
                'spatial_similarity': spatial_result.overall_similarity,
                'alignment_similarity': alignment_result.similarity_score,
                'pitch_similarity': alignment_result.pitch_similarity,
                'rhythm_similarity': alignment_result.rhythm_similarity,
                'structural_similarity': alignment_result.structural_similarity
            }
            
            return ComprehensiveSimilarityResult(
                overall_similarity=overall_similarity,
                spatial_similarity=spatial_result,
                alignment_similarity=alignment_result,
                segment_similarity=None,
                similarity_breakdown=breakdown,
                analysis_method="segment_comparison",
                confidence_score=0.9
            )
        
        except Exception as e:
            raise ValueError(f"Segment comparison failed: {e}")
    
    def get_similarity_statistics(self, 
                                 features_list: List[MusicFeatures],
                                 analysis_type: str = "spatial") -> Dict[str, Any]:
        """Get statistics about similarities in a dataset."""
        if len(features_list) < 2:
            return {}
        
        similarities = []
        
        for i in range(len(features_list)):
            for j in range(i + 1, len(features_list)):
                try:
                    result = self.analyze_similarity(features_list[i], features_list[j], analysis_type)
                    similarities.append(result.overall_similarity)
                except Exception as e:
                    print(f"Warning: Could not analyze similarity: {e}")
                    continue
        
        if not similarities:
            return {}
        
        return {
            'mean_similarity': sum(similarities) / len(similarities),
            'max_similarity': max(similarities),
            'min_similarity': min(similarities),
            'similarity_variance': sum((s - sum(similarities) / len(similarities)) ** 2 for s in similarities) / len(similarities),
            'total_pairs': len(similarities),
            'analysis_type': analysis_type
        }
    
    def _structural_analysis(self, features1: MusicFeatures, 
                           features2: MusicFeatures) -> ComprehensiveSimilarityResult:
        """Perform structural similarity analysis only."""
        structural_result = self.structural_analyzer.analyze_similarity(features1, features2)
        
        breakdown = {
            'structural_similarity': structural_result.overall_similarity,
            'passage_similarity': structural_result.passage_similarity,
            'melodic_contour_similarity': structural_result.melodic_contour_similarity,
            'repetition_pattern_similarity': structural_result.repetition_pattern_similarity,
            'key_signature_match': 1.0 if structural_result.key_signature_match else 0.0,
            'time_signature_match': 1.0 if structural_result.time_signature_match else 0.0
        }
        
        return ComprehensiveSimilarityResult(
            overall_similarity=structural_result.overall_similarity,
            spatial_similarity=None,
            alignment_similarity=None,
            segment_similarity=None,
            structural_similarity=structural_result,
            similarity_breakdown=breakdown,
            analysis_method="structural",
            confidence_score=0.9  # High confidence for structural analysis
        )
