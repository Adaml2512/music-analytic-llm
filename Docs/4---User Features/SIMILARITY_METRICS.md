# Music Similarity Metrics Documentation

This document describes how similarity scores are calculated between musical pieces using music21-based analysis.

## Overview

The similarity system uses **sliding-window segment comparison** with **Euclidean distance** over standardized feature vectors extracted from consecutive note sequences. Each comparison finds the best-matching segment pair between two pieces and converts the distance to a similarity score.

## Feature Vector Components

Each segment (window of consecutive notes, default: 8 notes) is represented by a feature vector containing:

1. **Melodic Intervals** (semitones): `[i1, i2, ..., in-1]`
   - Semitone differences between consecutive notes
   - Example: If notes are C4, E4, G4, intervals are [4, 4]

2. **Normalized Durations**: `[d1, d2, ..., dn]`
   - QuarterLength values divided by the segment's mean duration
   - Normalization: `normalized_d = duration / mean_duration`
   - Example: Durations [1.0, 0.5, 1.0] with mean 0.83 → [1.2, 0.6, 1.2]

3. **Contour Counts**: `[ups, downs, flats]`
   - Count of upward movements (pitch increases)
   - Count of downward movements (pitch decreases)
   - Count of flat movements (same pitch)
   - Example: If melody goes up-up-down-up-flat → [3, 1, 1]

4. **nPVI (Normalized Pairwise Variability Index)**: `[npvi_value]`
   - Rhythm variability measure from Patel (2000)
   - Formula: `nPVI = 100 * mean(|d_i - d_i-1| / ((d_i + d_i-1) / 2))`
   - Higher values indicate more rhythmic variability

## Overall Similarity Calculation

### Process

1. **Segment Extraction**
   - Extract all overlapping segments of length W (default: 8 notes) from both files
   - Step size: 1 note (segments shift by one note)
   - Each segment gets a feature vector as described above

2. **Distance Computation**
   - Compare all segment pairs between the two files using Euclidean distance:
     ```
     distance = sqrt(sum((vector_a[i] - vector_b[j])²))
     ```
   - If vectors have different lengths, the shorter vector is padded with zeros

3. **Best Match Selection**
   - Find the minimum distance across all segment pairs
   - This represents the best-matching melodic/rhythmic segment

4. **Similarity Score Conversion**
   - Convert distance to similarity score:
     ```
     similarity = 1 / (1 + distance)
     ```
   - Result: Score in [0, 1] range where higher = more similar

### Result

- **Overall similarity score**: 0-1 range (higher = more similar)
- **Best segment indices**: Start and end positions of the best-matching segments in both files

## Category-Specific Similarities

Each category uses a subset of the full feature vector:

### Melody Similarity

**Features Used:**
- All melodic intervals (semitones)
- Contour counts (ups, downs, flats)

**Distance Calculation:**
```
melody_distance = sqrt(
    sum((interval_a[i] - interval_b[j])²) + 
    sum((contour_a[k] - contour_b[k])²)
)
```

**Similarity Score:**
```
melody_similarity = 1 / (1 + melody_distance)
```

**What it Measures:**
- Similarity of melodic interval patterns (e.g., stepwise vs. leaps)
- Overall melodic direction trends (ascending, descending, static)

### Rhythm Similarity

**Features Used:**
- All normalized durations
- nPVI value

**Distance Calculation:**
```
rhythm_distance = sqrt(
    sum((duration_a[i] - duration_b[j])²) + 
    (npvi_a - npvi_b)²
)
```

**Similarity Score:**
```
rhythm_similarity = 1 / (1 + rhythm_distance)
```

**What it Measures:**
- Similarity of rhythmic patterns (note duration sequences)
- Rhythm variability (nPVI from Patel 2000)
- How consistent vs. variable the rhythm is

### Structure Similarity

**Features Used:**
- Contour counts only (ups, downs, flats)

**Distance Calculation:**
```
structure_distance = sqrt(
    sum((contour_a[k] - contour_b[k])²)
)
```

**Similarity Score:**
```
structure_similarity = 1 / (1 + structure_distance)
```

**What it Measures:**
- High-level melodic shape similarity
- Overall direction patterns (more ascending vs. descending vs. static)
- Structural contour characteristics

## Key Parameters

### Window Size
- **Default**: 8 notes
- **Meaning**: Number of consecutive notes per segment
- **Impact**: Smaller windows = more local comparisons, larger windows = more phrase-level comparisons

### Step Size
- **Default**: 1 note
- **Meaning**: How many notes to shift between segments
- **Impact**: Step=1 creates overlapping segments, Step=window creates non-overlapping segments

### nPVI (Normalized Pairwise Variability Index)
- **Source**: Patel (2000) - "The ratio of successive inter-onset intervals in music"
- **Purpose**: Measures rhythm variability independent of tempo
- **Range**: 0 (no variability) to ~100+ (high variability)
- **Interpretation**: Higher nPVI = more varied rhythm, lower nPVI = more regular rhythm

## Distance to Similarity Conversion

All distances are converted to similarity scores using the formula:

```
similarity = 1 / (1 + distance)
```

**Properties:**
- Distance = 0 → Similarity = 1.0 (perfect match)
- Distance → ∞ → Similarity → 0 (no similarity)
- Distance = 1 → Similarity = 0.5 (moderate similarity)
- Ensures scores are always in [0, 1] range

**Rationale:**
- Provides a bounded, interpretable similarity scale
- Non-linear: small distance differences matter more at low distances
- Prevents division by zero issues

## Example Interpretation

### Example Scores

**Overall Similarity: 0.85**
- Interpretation: Very similar pieces
- Best-matching segments are highly aligned

**Melody Similarity: 0.90**
- Interpretation: Melodic intervals and direction are very similar
- Pieces likely have similar melodic contours

**Rhythm Similarity: 0.75**
- Interpretation: Rhythmic patterns are moderately similar
- May have similar note durations but different variability

**Structure Similarity: 0.80**
- Interpretation: High-level melodic shapes are similar
- Similar proportions of ascending/descending/static movements

### Comparison Guidelines

- **0.9-1.0**: Extremely similar (nearly identical segments)
- **0.7-0.9**: Very similar (strong musical relationship)
- **0.5-0.7**: Moderately similar (some shared characteristics)
- **0.3-0.5**: Somewhat similar (loose relationship)
- **0.0-0.3**: Not similar (different musical characteristics)

## Technical Notes

### Vector Padding
When comparing segments of different lengths:
- Shorter vector is padded with zeros to match longer vector length
- This allows comparison but may slightly favor shorter segments

### Best Match Selection
The system finds the **minimum distance** across all segment pairs:
- This is the most similar segment pair
- Other segments may be less similar
- The overall similarity reflects the best local match

### Preprocessing
Before analysis, files undergo:
1. **Repeat expansion**: Expands repeat signs for consistent comparison
2. **Tie normalization**: Strips ties to avoid double-counting durations
3. **Cleaning**: Removes unsupported Humdrum directives (e.g., *MX)

## References

- **nPVI**: Patel, A. D. (2000). The ratio of successive inter-onset intervals in music. *Music Perception*, 18(2), 135-146.
- **music21**: Cuthbert, M. S., & Ariza, C. (2010). music21: A toolkit for computer-aided musicology and symbolic music data. *ISMIR*.

## For LLM Training

When generating user-friendly analysis, consider:

1. **Overall similarity**: How similar are the pieces overall? What does the best-matching segment indicate?

2. **Melody similarity**: Do they share similar melodic patterns? Are intervals similar (stepwise, leaps, etc.)?

3. **Rhythm similarity**: Do they share rhythmic patterns? Is the rhythm variability similar?

4. **Structure similarity**: Do they have similar melodic shapes? Similar proportions of ascending/descending movements?

5. **Context**: Consider the genre, period, and composer context when interpreting scores.

6. **Limitations**: Best-match approach finds local similarities; overall pieces may still differ in other ways.

