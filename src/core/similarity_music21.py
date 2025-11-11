"""
music21-based segment similarity using standardized measures (e.g., nPVI) and
Euclidean distance over sliding-window feature vectors of consecutive notes.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple, Dict, Any


@dataclass
class SegmentVector:
    """Container for a melody segment's feature vector and metadata."""
    file_path: str
    start_index: int
    end_index: int
    vector: List[float]
    intervals_len: int
    durations_len: int


def _stream_notes_and_rests(file_path: str):
    """Return a flattened music21 stream with only notes and rests.

    Cleans unsupported Humdrum directives (e.g., *MX) to avoid parser warnings.
    """
    from music21 import converter

    # Read and pre-clean problematic directives
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as fh:
            raw = fh.read()
    except Exception:
        raw = None

    if raw is not None:
        cleaned_lines = []
        for line in raw.splitlines():
            # Drop incorrect/unsupported meter directive "*MX" lines
            if line.startswith('*MX'):
                continue
            cleaned_lines.append(line)
        cleaned = "\n".join(cleaned_lines)
        score = converter.parseData(cleaned, format='humdrum')
    else:
        score = converter.parse(file_path, format='humdrum')
    s = score.parts[0] if getattr(score, 'parts', None) else score
    return s.flatten().notesAndRests.stream()


def _compute_nPVI(stream) -> float:
    """Compute normalized Pairwise Variability Index (Patel) for a stream."""
    from music21.analysis import patel

    try:
        return float(patel.nPVI(stream))
    except Exception:
        return 0.0


def _segment_feature_vector(pitches: List[int], q_lengths: List[float]) -> Tuple[List[float], int, int]:
    """Build a feature vector for a single segment.

    Includes:
    - Intervals (semitones) between consecutive pitches
    - Duration sequence (quarter lengths) normalized by mean
    - Pitch contour (+1/0/-1) counts
    - nPVI over durations
    """
    from math import sqrt
    from music21.analysis import patel

    if len(pitches) == 0:
        return [0.0], 0, 0

    # intervals
    intervals = [float(pitches[i] - pitches[i - 1]) for i in range(1, len(pitches))]

    # duration normalization
    if q_lengths:
        mean_d = sum(q_lengths) / len(q_lengths)
        norm_durations = [d / mean_d if mean_d > 0 else 0.0 for d in q_lengths]
    else:
        norm_durations = []

    # contour counts
    ups = downs = flats = 0
    for i in range(1, len(pitches)):
        delta = pitches[i] - pitches[i - 1]
        if delta > 0:
            ups += 1
        elif delta < 0:
            downs += 1
        else:
            flats += 1

    # nPVI over durations (requires a stream, so we approximate using formula)
    # Use music21's implementation by constructing a tiny stream when possible is expensive;
    # instead, implement directly on q_lengths for efficiency.
    def local_npvi(lengths: List[float]) -> float:
        if len(lengths) < 2:
            return 0.0
        diffs = [abs(lengths[i] - lengths[i - 1]) for i in range(1, len(lengths))]
        avgs = [(lengths[i] + lengths[i - 1]) / 2.0 for i in range(1, len(lengths))]
        terms = [d / a for d, a in zip(diffs, avgs) if a > 0]
        if not terms:
            return 0.0
        return 100.0 * (sum(terms) / len(terms))

    npvi = local_npvi(q_lengths)

    # Assemble vector: [intervals..., norm_durations..., ups, downs, flats, nPVI]
    vec: List[float] = []
    vec.extend(intervals)
    intervals_len = len(intervals)
    vec.extend(norm_durations)
    durations_len = len(norm_durations)
    vec.extend([float(ups), float(downs), float(flats), float(npvi)])
    return vec, intervals_len, durations_len


def _extract_segment_vectors(file_path: str, window: int, step: int) -> List[SegmentVector]:
    """Extract sliding-window segment vectors from a file."""
    s = _stream_notes_and_rests(file_path)

    # Collect pitches and quarter lengths for notes; skip zero-length
    notes = [n for n in s if hasattr(n, 'quarterLength') and float(getattr(n, 'quarterLength', 0) or 0) > 0]
    pitches = [int(n.pitch.midi) for n in notes if hasattr(n, 'pitch')]
    q_lengths = [float(n.quarterLength) for n in notes if hasattr(n, 'pitch')]

    segments: List[SegmentVector] = []
    if len(pitches) < window:
        return segments

    for start in range(0, len(pitches) - window + 1, step):
        end = start + window
        vec, ilen, dlen = _segment_feature_vector(pitches[start:end], q_lengths[start:end])
        segments.append(SegmentVector(
            file_path=file_path,
            start_index=start,
            end_index=end,
            vector=vec,
            intervals_len=ilen,
            durations_len=dlen,
        ))

    return segments


def _euclidean(a: List[float], b: List[float]) -> float:
    """Euclidean distance between two vectors of possibly different length.
    Pads the shorter with zeros to align dimensions.
    """
    from math import sqrt

    m = max(len(a), len(b))
    da = a + [0.0] * (m - len(a))
    db = b + [0.0] * (m - len(b))
    return sqrt(sum((x - y) ** 2 for x, y in zip(da, db)))


def compare_files(file_a: str, file_b: str, window: int = 8, step: int = 1, top_k: int = 10) -> List[Dict[str, Any]]:
    """Compare two files by sliding-window segment vectors using Euclidean distance.

    Returns top_k matches with distances and segment indices.
    """
    segs_a = _extract_segment_vectors(file_a, window=window, step=step)
    segs_b = _extract_segment_vectors(file_b, window=window, step=step)

    matches: List[Tuple[float, SegmentVector, SegmentVector]] = []
    for sa in segs_a:
        for sb in segs_b:
            d = _euclidean(sa.vector, sb.vector)
            matches.append((d, sa, sb))

    matches.sort(key=lambda x: x[0])
    results: List[Dict[str, Any]] = []
    for d, sa, sb in matches[:top_k]:
        results.append({
            'distance': d,
            'a': {'file': sa.file_path, 'start': sa.start_index, 'end': sa.end_index},
            'b': {'file': sb.file_path, 'start': sb.start_index, 'end': sb.end_index},
        })
    return results


# Public helpers for caching and reuse
def segment_vectors_for_file(file_path: str, window: int = 8, step: int = 1) -> List[SegmentVector]:
    """Compute sliding-window segment vectors for a file (for caching)."""
    return _extract_segment_vectors(file_path, window=window, step=step)


def best_distance_from_vectors(a: List[SegmentVector], b: List[SegmentVector], weights: Dict[str, float] = None) -> Tuple[float, Dict[str, Any]]:
    """Return the best (minimum) distance between two sets of segment vectors and the matching pair.
    
    Args:
        weights: Optional dict with 'melody', 'rhythm', 'structure' keys (0.0-1.0 range).
                 If provided, uses weighted category distances. If None, uses full vector distance.
    """
    best_d = float('inf')
    best_pair: Tuple[SegmentVector, SegmentVector] | None = None
    best_cats: Dict[str, float] | None = None
    
    for sa in a:
        for sb in b:
            if weights is not None:
                # Use weighted category distances
                cats = category_distances(sa, sb)
                # Compute weighted overall distance
                # If weight is 0, exclude that category; otherwise weight by priority
                total_weight = sum(w for k, w in weights.items() if w > 0)
                if total_weight == 0:
                    continue  # All weights are 0, skip
                weighted_d = sum(cats[k] * weights.get(k, 0) for k in ['melody', 'rhythm', 'structure'] if weights.get(k, 0) > 0) / total_weight
                d = weighted_d
            else:
                # Use full vector distance
                d = _euclidean(sa.vector, sb.vector)
                cats = None
            
            if d < best_d:
                best_d = d
                best_pair = (sa, sb)
                best_cats = cats
    
    if best_pair is None:
        return float('inf'), {}
    sa, sb = best_pair
    result = {
        'a': {'file': sa.file_path, 'start': sa.start_index, 'end': sa.end_index},
        'b': {'file': sb.file_path, 'start': sb.start_index, 'end': sb.end_index},
        'sa': sa,
        'sb': sb,
    }
    if best_cats is not None:
        result['cats'] = best_cats
    return best_d, result


def category_distances(sa: SegmentVector, sb: SegmentVector) -> Dict[str, float]:
    """Compute per-category distances using vector partitions.

    - melody: intervals + contour counts (last 4 elements include contour counts and nPVI; use first 3 of those)
    - rhythm: normalized durations + nPVI (the last element)
    - structure: currently approximated by contour counts distance (ups/downs/flats)
    
    Note: Length penalties are added to each category to differentiate segments with different
    numbers of notes, preventing false matches when segments have identical patterns but different lengths.
    """
    va = sa.vector
    vb = sb.vector
    # indices
    i_len_a = sa.intervals_len
    d_len_a = sa.durations_len
    i_len_b = sb.intervals_len
    d_len_b = sb.durations_len

    # slice vectors
    va_intervals = va[0:i_len_a]
    vb_intervals = vb[0:i_len_b]
    va_durations = va[i_len_a:i_len_a + d_len_a]
    vb_durations = vb[i_len_b:i_len_b + d_len_b]
    # tail [ups, downs, flats, nPVI]
    va_tail = va[i_len_a + d_len_a:]
    vb_tail = vb[i_len_b + d_len_b:]
    va_contour = va_tail[0:3] if len(va_tail) >= 3 else [0.0, 0.0, 0.0]
    vb_contour = vb_tail[0:3] if len(vb_tail) >= 3 else [0.0, 0.0, 0.0]
    va_npvi = [va_tail[3]] if len(va_tail) >= 4 else [0.0]
    vb_npvi = [vb_tail[3]] if len(vb_tail) >= 4 else [0.0]

    # Compute distances with length normalization to avoid false matches
    # For melody: compare intervals and contour, accounting for different lengths
    melody_base_d = _euclidean(va_intervals + va_contour, vb_intervals + vb_contour)
    # Add small penalty for interval length mismatch to differentiate segments
    interval_length_penalty = abs(i_len_a - i_len_b) * 0.01
    melody_d = melody_base_d + interval_length_penalty
    
    # For rhythm: compare durations and nPVI, but add a penalty for length mismatch
    # This prevents segments with different numbers of notes from appearing identical
    rhythm_base_d = _euclidean(va_durations + va_npvi, vb_durations + vb_npvi)
    # Add penalty for duration length mismatch to differentiate segments
    # Use a larger penalty since rhythm is more sensitive to length differences
    duration_length_penalty = abs(d_len_a - d_len_b) * 0.05
    rhythm_d = rhythm_base_d + duration_length_penalty
    
    # Enhanced structure distance: use contour ratios + interval statistics for more nuanced comparison
    # Convert absolute counts to ratios to make comparison more meaningful
    def contour_ratios(contour_counts: List[float]) -> List[float]:
        """Convert absolute counts to ratios."""
        total = sum(contour_counts) if sum(contour_counts) > 0 else 1.0
        return [c / total for c in contour_counts]
    
    va_contour_ratios = contour_ratios(va_contour)
    vb_contour_ratios = contour_ratios(vb_contour)
    
    # Add interval statistics for structure (range, mean absolute value)
    def interval_stats(intervals: List[float]) -> List[float]:
        """Compute interval statistics: range and mean absolute value."""
        if not intervals:
            return [0.0, 0.0]
        abs_intervals = [abs(i) for i in intervals]
        return [
            max(abs_intervals) - min(abs_intervals) if abs_intervals else 0.0,  # range
            sum(abs_intervals) / len(abs_intervals) if abs_intervals else 0.0  # mean absolute
        ]
    
    va_interval_stats = interval_stats(va_intervals)
    vb_interval_stats = interval_stats(vb_intervals)
    
    # Structure: contour ratios + interval statistics (captures shape and interval characteristics)
    structure_base_d = _euclidean(va_contour_ratios + va_interval_stats, vb_contour_ratios + vb_interval_stats)
    # Add small penalty for overall segment length differences to further differentiate
    total_length_penalty = abs((i_len_a + d_len_a) - (i_len_b + d_len_b)) * 0.005
    structure_d = structure_base_d + total_length_penalty
    
    return {
        'melody': melody_d,
        'rhythm': rhythm_d,
        'structure': structure_d,
    }


