"""
Alignment-based similarity metrics for melodic comparison.
"""

import math
from typing import List, Tuple, Dict, Optional, Any
from dataclasses import dataclass
from .segment_extractor import MelodySegment
from .data_models import MusicFeatures


@dataclass
class AlignmentResult:
    """Result of melodic alignment comparison."""
    similarity_score: float
    alignment_path: List[Tuple[int, int]]
    edit_distance: int
    pitch_similarity: float
    rhythm_similarity: float
    structural_similarity: float


class AlignmentSimilarity:
    """Calculate similarity using sequence alignment techniques."""
    
    def __init__(self, match_score: float = 2.0, mismatch_penalty: float = -1.0, 
                 gap_penalty: float = -0.5):
        self.match_score = match_score
        self.mismatch_penalty = mismatch_penalty
        self.gap_penalty = gap_penalty
    
    def calculate_segment_similarity(self, segment1: MelodySegment, 
                                   segment2: MelodySegment) -> AlignmentResult:
        """Calculate similarity between two melody segments using alignment."""
        
        # Extract pitch sequences
        pitches1 = segment1.pitches
        pitches2 = segment2.pitches
        
        # Filter out invalid pitches (0 values)
        valid_pitches1 = [p for p in pitches1 if p > 0]
        valid_pitches2 = [p for p in pitches2 if p > 0]
        
        if not valid_pitches1 or not valid_pitches2:
            return AlignmentResult(
                similarity_score=0.0,
                alignment_path=[],
                edit_distance=0,
                pitch_similarity=0.0,
                rhythm_similarity=0.0,
                structural_similarity=0.0
            )
        
        # Calculate pitch alignment
        pitch_alignment = self._align_pitch_sequences(valid_pitches1, valid_pitches2)
        
        # Calculate rhythm similarity
        rhythm_similarity = self._calculate_rhythm_similarity(
            segment1.durations, segment2.durations
        )
        
        # Calculate structural similarity
        structural_similarity = self._calculate_structural_similarity(
            segment1.intervals, segment2.intervals
        )
        
        # Combine similarities
        overall_similarity = (
            pitch_alignment.similarity_score * 0.4 +
            rhythm_similarity * 0.3 +
            structural_similarity * 0.3
        )
        
        return AlignmentResult(
            similarity_score=overall_similarity,
            alignment_path=pitch_alignment.alignment_path,
            edit_distance=pitch_alignment.edit_distance,
            pitch_similarity=pitch_alignment.similarity_score,
            rhythm_similarity=rhythm_similarity,
            structural_similarity=structural_similarity
        )
    
    def _align_pitch_sequences(self, seq1: List[int], seq2: List[int]) -> AlignmentResult:
        """Align two pitch sequences using dynamic programming."""
        m, n = len(seq1), len(seq2)
        
        # Initialize scoring matrix
        score_matrix = [[0.0 for _ in range(n + 1)] for _ in range(m + 1)]
        path_matrix = [[None for _ in range(n + 1)] for _ in range(m + 1)]
        
        # Initialize first row and column
        for i in range(m + 1):
            score_matrix[i][0] = i * self.gap_penalty
        for j in range(n + 1):
            score_matrix[0][j] = j * self.gap_penalty
        
        # Fill scoring matrix
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                # Calculate scores for different operations
                match_score = score_matrix[i-1][j-1] + self._calculate_pitch_similarity(seq1[i-1], seq2[j-1])
                delete_score = score_matrix[i-1][j] + self.gap_penalty
                insert_score = score_matrix[i][j-1] + self.gap_penalty
                
                # Choose best score
                if match_score >= delete_score and match_score >= insert_score:
                    score_matrix[i][j] = match_score
                    path_matrix[i][j] = 'match'
                elif delete_score >= insert_score:
                    score_matrix[i][j] = delete_score
                    path_matrix[i][j] = 'delete'
                else:
                    score_matrix[i][j] = insert_score
                    path_matrix[i][j] = 'insert'
        
        # Trace back to find alignment path
        alignment_path = self._trace_alignment_path(path_matrix, m, n)
        
        # Calculate edit distance
        edit_distance = self._calculate_edit_distance(alignment_path)
        
        # Normalize similarity score
        max_possible_score = min(m, n) * self.match_score
        similarity_score = max(0.0, score_matrix[m][n] / max_possible_score) if max_possible_score > 0 else 0.0
        
        return AlignmentResult(
            similarity_score=similarity_score,
            alignment_path=alignment_path,
            edit_distance=edit_distance,
            pitch_similarity=similarity_score,
            rhythm_similarity=0.0,  # Will be calculated separately
            structural_similarity=0.0  # Will be calculated separately
        )
    
    def _calculate_pitch_similarity(self, pitch1: int, pitch2: int) -> float:
        """Calculate similarity between two pitches."""
        if pitch1 == pitch2:
            return self.match_score
        
        # Calculate pitch class similarity
        pitch_class1 = pitch1 % 12
        pitch_class2 = pitch2 % 12
        
        if pitch_class1 == pitch_class2:
            return self.match_score * 0.8  # Same pitch class, different octave
        
        # Calculate interval similarity
        interval = abs(pitch1 - pitch2)
        if interval <= 2:  # Very close pitches
            return self.match_score * 0.6
        elif interval <= 5:  # Close pitches
            return self.match_score * 0.3
        else:
            return self.mismatch_penalty
    
    def _trace_alignment_path(self, path_matrix: List[List[Optional[str]]], 
                            m: int, n: int) -> List[Tuple[int, int]]:
        """Trace back the alignment path."""
        path = []
        i, j = m, n
        
        while i > 0 or j > 0:
            if path_matrix[i][j] == 'match':
                path.append((i-1, j-1))
                i -= 1
                j -= 1
            elif path_matrix[i][j] == 'delete':
                i -= 1
            else:  # insert
                j -= 1
        
        return list(reversed(path))
    
    def _calculate_edit_distance(self, alignment_path: List[Tuple[int, int]]) -> int:
        """Calculate edit distance from alignment path."""
        if not alignment_path:
            return 0
        
        # Count matches and mismatches
        matches = 0
        for i, j in alignment_path:
            matches += 1
        
        # Edit distance is total length minus matches
        return len(alignment_path) - matches
    
    def _calculate_rhythm_similarity(self, durations1: List[float], 
                                  durations2: List[float]) -> float:
        """Calculate rhythm similarity between two duration sequences."""
        if not durations1 or not durations2:
            return 0.0
        
        # Normalize durations
        norm_durations1 = self._normalize_durations(durations1)
        norm_durations2 = self._normalize_durations(durations2)
        
        # Use dynamic time warping for rhythm alignment
        dtw_distance = self._dynamic_time_warping(norm_durations1, norm_durations2)
        
        # Convert distance to similarity (0-1 scale)
        max_distance = len(norm_durations1) + len(norm_durations2)
        similarity = max(0.0, 1.0 - (dtw_distance / max_distance))
        
        return similarity
    
    def _normalize_durations(self, durations: List[float]) -> List[float]:
        """Normalize duration sequence."""
        if not durations:
            return []
        
        total_duration = sum(durations)
        if total_duration == 0:
            return durations
        
        return [d / total_duration for d in durations]
    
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
    
    def _calculate_structural_similarity(self, intervals1: List[int], 
                                       intervals2: List[int]) -> float:
        """Calculate structural similarity based on interval patterns."""
        if not intervals1 or not intervals2:
            return 0.0
        
        # Calculate interval histograms
        hist1 = self._calculate_interval_histogram(intervals1)
        hist2 = self._calculate_interval_histogram(intervals2)
        
        # Calculate histogram similarity using cosine similarity
        return self._cosine_similarity(hist1, hist2)
    
    def _calculate_interval_histogram(self, intervals: List[int]) -> List[float]:
        """Calculate histogram of intervals."""
        # Create histogram for intervals -12 to +12
        histogram = [0.0] * 25  # -12 to +12
        
        for interval in intervals:
            if -12 <= interval <= 12:
                histogram[interval + 12] += 1.0
        
        # Normalize histogram
        total = sum(histogram)
        if total > 0:
            histogram = [h / total for h in histogram]
        
        return histogram
    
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
    
    def find_best_alignment(self, segment1: MelodySegment, 
                          segment2: MelodySegment) -> Tuple[AlignmentResult, int, int]:
        """Find the best alignment between two segments by trying different offsets."""
        best_result = None
        best_offset1 = 0
        best_offset2 = 0
        best_score = -1.0
        
        # Try different starting positions
        max_offset = min(len(segment1.notes), len(segment2.notes)) // 2
        
        for offset1 in range(max_offset + 1):
            for offset2 in range(max_offset + 1):
                # Create subsegments
                sub_segment1 = self._create_subsegment(segment1, offset1)
                sub_segment2 = self._create_subsegment(segment2, offset2)
                
                if not sub_segment1 or not sub_segment2:
                    continue
                
                # Calculate similarity
                result = self.calculate_segment_similarity(sub_segment1, sub_segment2)
                
                if result.similarity_score > best_score:
                    best_score = result.similarity_score
                    best_result = result
                    best_offset1 = offset1
                    best_offset2 = offset2
        
        return best_result or AlignmentResult(0.0, [], 0, 0.0, 0.0, 0.0), best_offset1, best_offset2
    
    def _create_subsegment(self, segment: MelodySegment, offset: int) -> Optional[MelodySegment]:
        """Create a subsegment starting from the given offset."""
        if offset >= len(segment.notes):
            return None
        
        end_idx = min(offset + 8, len(segment.notes))  # Limit to 8 notes
        if end_idx <= offset:
            return None
        
        return MelodySegment(
            start_note=segment.start_note + offset,
            end_note=segment.start_note + end_idx,
            notes=segment.notes[offset:end_idx],
            durations=segment.durations[offset:end_idx],
            pitches=segment.pitches[offset:end_idx],
            intervals=segment.intervals[offset:end_idx-1] if end_idx > offset + 1 else [],
            segment_features=segment.segment_features,
            segment_id=f"{segment.segment_id}_sub_{offset}"
        )
