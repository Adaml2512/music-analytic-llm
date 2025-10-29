"""
Structural similarity analyzer for comparing musical passages and progressions.
"""

from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
from .data_models import MusicFeatures, MusicalPassage, StructuralFeatures


@dataclass
class StructuralSimilarityResult:
    """Result of structural similarity analysis."""
    overall_similarity: float
    passage_similarity: float
    melodic_contour_similarity: float
    repetition_pattern_similarity: float
    key_signature_match: bool
    time_signature_match: bool
    common_passages: List[Tuple[MusicalPassage, MusicalPassage, float]]
    analysis_details: Dict[str, Any]


class StructuralSimilarityAnalyzer:
    """Analyzes structural similarity between musical pieces."""
    
    def __init__(self):
        pass
    
    def analyze_similarity(self, features1: MusicFeatures, features2: MusicFeatures) -> StructuralSimilarityResult:
        """Analyze structural similarity between two pieces."""
        if not features1.structural_features or not features2.structural_features:
            return StructuralSimilarityResult(
                overall_similarity=0.0,
                passage_similarity=0.0,
                melodic_contour_similarity=0.0,
                repetition_pattern_similarity=0.0,
                key_signature_match=False,
                time_signature_match=False,
                common_passages=[],
                analysis_details={}
            )
        
        struct1 = features1.structural_features
        struct2 = features2.structural_features
        
        # Compare passages
        passage_similarity, common_passages = self._compare_passages(struct1.passages, struct2.passages)
        
        # Compare melodic contours
        melodic_contour_similarity = self._compare_melodic_contours(
            struct1.melodic_contour, struct2.melodic_contour
        )
        
        # Compare repetition patterns
        repetition_similarity = self._compare_repetition_patterns(
            struct1.repetition_patterns, struct2.repetition_patterns
        )
        
        # Check key and time signature matches
        key_match = struct1.key_signature == struct2.key_signature
        time_match = struct1.time_signature == struct2.time_signature
        
        # Calculate overall similarity
        overall_similarity = (
            0.4 * passage_similarity +
            0.3 * melodic_contour_similarity +
            0.2 * repetition_similarity +
            0.05 * (1.0 if key_match else 0.0) +
            0.05 * (1.0 if time_match else 0.0)
        )
        
        return StructuralSimilarityResult(
            overall_similarity=overall_similarity,
            passage_similarity=passage_similarity,
            melodic_contour_similarity=melodic_contour_similarity,
            repetition_pattern_similarity=repetition_similarity,
            key_signature_match=key_match,
            time_signature_match=time_match,
            common_passages=common_passages,
            analysis_details={
                'passage_count_1': len(struct1.passages),
                'passage_count_2': len(struct2.passages),
                'common_passage_count': len(common_passages),
                'melodic_contour_length_1': len(struct1.melodic_contour),
                'melodic_contour_length_2': len(struct2.melodic_contour)
            }
        )
    
    def _compare_passages(self, passages1: List[MusicalPassage], passages2: List[MusicalPassage]) -> Tuple[float, List[Tuple[MusicalPassage, MusicalPassage, float]]]:
        """Compare passages between two pieces."""
        if not passages1 or not passages2:
            return 0.0, []
        
        common_passages = []
        total_similarity = 0.0
        comparisons = 0
        
        # Compare each passage from piece 1 with each passage from piece 2
        for passage1 in passages1:
            best_match = None
            best_similarity = 0.0
            
            for passage2 in passages2:
                similarity = self._compare_single_passage(passage1, passage2)
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match = passage2
            
            if best_match and best_similarity > 0.3:  # Threshold for meaningful similarity
                common_passages.append((passage1, best_match, best_similarity))
                total_similarity += best_similarity
                comparisons += 1
        
        # Calculate average similarity
        avg_similarity = total_similarity / max(comparisons, 1)
        
        return avg_similarity, common_passages
    
    def _compare_single_passage(self, passage1: MusicalPassage, passage2: MusicalPassage) -> float:
        """Compare two individual passages."""
        # Compare interval patterns
        intervals1 = passage1.get_interval_pattern()
        intervals2 = passage2.get_interval_pattern()
        interval_similarity = self._compare_interval_patterns(intervals1, intervals2)
        
        # Compare rhythm patterns
        rhythm1 = passage1.get_rhythm_pattern()
        rhythm2 = passage2.get_rhythm_pattern()
        rhythm_similarity = self._compare_rhythm_patterns(rhythm1, rhythm2)
        
        # Weighted combination
        return 0.6 * interval_similarity + 0.4 * rhythm_similarity
    
    def _compare_interval_patterns(self, intervals1: List[int], intervals2: List[int]) -> float:
        """Compare two interval patterns using longest common subsequence."""
        if not intervals1 or not intervals2:
            return 0.0
        
        lcs_length = self._longest_common_subsequence(intervals1, intervals2)
        max_length = max(len(intervals1), len(intervals2))
        
        return lcs_length / max_length if max_length > 0 else 0.0
    
    def _compare_rhythm_patterns(self, rhythm1: List[float], rhythm2: List[float]) -> float:
        """Compare two rhythm patterns."""
        if not rhythm1 or not rhythm2:
            return 0.0
        
        # Normalize durations for comparison
        norm1 = [d / max(rhythm1) for d in rhythm1] if max(rhythm1) > 0 else rhythm1
        norm2 = [d / max(rhythm2) for d in rhythm2] if max(rhythm2) > 0 else rhythm2
        
        # Use longest common subsequence
        lcs_length = self._longest_common_subsequence(norm1, norm2)
        max_length = max(len(rhythm1), len(rhythm2))
        
        return lcs_length / max_length if max_length > 0 else 0.0
    
    def _compare_melodic_contours(self, contour1: List[int], contour2: List[int]) -> float:
        """Compare melodic contours."""
        if not contour1 or not contour2:
            return 0.0
        
        # Use longest common subsequence for contour comparison
        lcs_length = self._longest_common_subsequence(contour1, contour2)
        max_length = max(len(contour1), len(contour2))
        
        return lcs_length / max_length if max_length > 0 else 0.0
    
    def _compare_repetition_patterns(self, patterns1: Dict[str, int], patterns2: Dict[str, int]) -> float:
        """Compare repetition patterns."""
        if not patterns1 or not patterns2:
            return 0.0
        
        # Find common patterns
        common_patterns = set(patterns1.keys()) & set(patterns2.keys())
        
        if not common_patterns:
            return 0.0
        
        # Calculate similarity based on common patterns
        total_weight = 0
        similarity_sum = 0
        
        for pattern in common_patterns:
            count1 = patterns1[pattern]
            count2 = patterns2[pattern]
            
            # Weight by frequency
            weight = min(count1, count2)
            similarity = min(count1, count2) / max(count1, count2)
            
            total_weight += weight
            similarity_sum += similarity * weight
        
        return similarity_sum / max(total_weight, 1)
    
    def _longest_common_subsequence(self, seq1: List, seq2: List) -> int:
        """Calculate the length of the longest common subsequence."""
        m, n = len(seq1), len(seq2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if seq1[i-1] == seq2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
        
        return dp[m][n]
