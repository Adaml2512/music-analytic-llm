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

## Similarity Score Percentage Calculation

All similarity scores displayed in the web interface are calculated as percentages (0-100%) from distance values using the following formula:

### Distance to Similarity Conversion

```
similarity_percentage = (1 / (1 + distance)) × 100
```

**Step-by-step process:**

1. **Calculate Category Distances**: For each category (melody, rhythm, structure), compute the Euclidean distance between feature vectors
2. **Apply Length Penalties**: Add small penalties to differentiate segments with different numbers of notes:
   - **Melody**: `melody_distance = base_distance + (interval_length_difference × 0.01)`
   - **Rhythm**: `rhythm_distance = base_distance + (duration_length_difference × 0.05)`
   - **Structure**: `structure_distance = base_distance + (total_length_difference × 0.005)`
3. **Convert to Similarity**: Apply the conversion formula: `similarity = 1 / (1 + distance)`
4. **Convert to Percentage**: Multiply by 100: `similarity_percentage = similarity × 100`

### Example Calculation

If the melody distance is `1.414214`:
- Similarity = `1 / (1 + 1.414214)` = `1 / 2.414214` = `0.4142`
- Percentage = `0.4142 × 100` = **41.4%**

If the rhythm distance is `0.0`:
- Similarity = `1 / (1 + 0.0)` = `1.0`
- Percentage = `1.0 × 100` = **100.0%**

### Overall Similarity Score

The overall similarity score is calculated from the **weighted distance**:

```
weighted_distance = (melody_distance × melody_weight + rhythm_distance × rhythm_weight + structure_distance × structure_weight) / total_weight
overall_similarity = 1 / (1 + weighted_distance)
overall_percentage = overall_similarity × 100
```

Where weights are normalized (0.0-1.0) values from the user's metric priority sliders.

## Musical Feature Categories (10 Displayed Categories)

The web interface displays 10 categories for each piece. Here's how each is extracted and calculated:

### 1. Key Signature

**Extraction Method:**
- Uses music21's key analysis: `score.analyze('key')`
- Extracts the tonal center from the musical content
- Falls back to 'C' if analysis fails

**What it Represents:**
- The tonal center of the piece (e.g., C major, A minor)
- Determined by analyzing pitch class distribution and cadences

**Example Values:**
- `"C"` (C major)
- `"a"` (A minor)
- `"F#"` (F# major)

### 2. Time Signature

**Extraction Method:**
- Searches for `meter.TimeSignature` objects in the score
- Extracts the ratio string (e.g., "4/4", "3/4", "6/8")
- Falls back to "4/4" if not found

**What it Represents:**
- The meter of the piece (beats per measure and beat unit)
- Determines the rhythmic structure

**Example Values:**
- `"4/4"` (common time)
- `"3/4"` (waltz time)
- `"6/8"` (compound duple)

### 3. Note Density

**Calculation:**
```
note_density = total_notes / total_measures
```

**Extraction Method:**
1. Count all notes with valid pitches in the flattened score
2. Count the number of measures (barlines)
3. Divide total notes by total measures

**What it Represents:**
- Average number of notes per measure
- Higher values indicate denser, more active textures
- Lower values indicate sparser, more spacious textures

**Example Values:**
- `2.5` (sparse, ~2-3 notes per measure)
- `7.0` (dense, ~7 notes per measure)
- `12.0` (very dense, ~12 notes per measure)

### 4. Melodic Range

**Calculation:**
```
melodic_range = max(pitch_midi) - min(pitch_midi)
```

**Extraction Method:**
1. Extract all MIDI pitch values from notes in the score
2. Find the maximum and minimum MIDI values
3. Calculate the difference in semitones

**What it Represents:**
- The span of the melody in semitones
- Higher values indicate wider melodic ranges
- Lower values indicate narrower, more constrained melodies

**Example Values:**
- `10.0` semitones (moderate range, ~1 octave)
- `24.0` semitones (wide range, ~2 octaves)
- `36.0` semitones (very wide range, ~3 octaves)

### 5. Rhythmic Complexity

**Calculation:**
```
rhythmic_complexity = standard_deviation(durations) / mean(duration)
```

**Extraction Method:**
1. Extract all note durations (quarterLength values)
2. Map to numerical values: whole=4.0, half=2.0, quarter=1.0, eighth=0.5, etc.
3. Calculate population standard deviation
4. Divide by mean duration (coefficient of variation)

**What it Represents:**
- The variability of note durations
- Higher values indicate more varied, complex rhythms
- Lower values indicate more uniform, simple rhythms
- Also known as the coefficient of variation

**Example Values:**
- `0.2` (very uniform rhythm)
- `0.5` (moderate variation)
- `1.2` (highly varied, complex rhythm)

### 6. Passages (Passage Count)

**Calculation:**
```
passage_count = number_of_measures_with_notes
```

**Extraction Method:**
1. Divide the piece into measures
2. For each measure, extract all notes with valid pitches
3. Create a `MusicalPassage` object for each non-empty measure
4. Count the total number of passages

**What it Represents:**
- The number of musical passages (typically one per measure)
- Each passage contains notes, durations, pitches, and intervals for that measure
- Provides structural segmentation of the piece

**Example Values:**
- `16` (16-measure piece)
- `32` (32-measure piece)
- `64` (64-measure piece)

### 7. Melodic Contour (Melodic Contour Length)

**Calculation:**
```
melodic_contour_length = number_of_contour_steps
```

**Extraction Method:**
1. Flatten the score to a single sequence of notes
2. For each consecutive note pair, calculate the direction:
   - `+1` if pitch increases (ascending)
   - `-1` if pitch decreases (descending)
   - `0` if pitch stays the same (static)
3. Store the sequence of direction values
4. Count the total number of contour steps

**What it Represents:**
- The length of the melodic contour sequence
- Each step represents the direction of melodic movement
- Longer contours indicate more notes and more detailed melodic shapes
- The contour itself shows the overall melodic shape (up/down/flat patterns)

**Example Values:**
- `50` steps (50-note melody)
- `100` steps (100-note melody)
- `200` steps (200-note melody)

### 8. Repetition Patterns

**Calculation:**
```
repetition_patterns = count_of_unique_interval_signatures
```

**Extraction Method:**
1. For each passage (measure), generate an "interval signature"
2. The signature is a string representation of the interval pattern
3. Count how many times each unique signature appears
4. Return the count of unique patterns

**What it Represents:**
- The number of unique melodic/rhythmic patterns in the piece
- Lower counts indicate more repetition (fewer unique patterns)
- Higher counts indicate more variation (more unique patterns)
- Each pattern is identified by its interval sequence signature

**Example Values:**
- `3` (only 3 unique patterns, high repetition)
- `12` (12 unique patterns, moderate variation)
- `30` (30 unique patterns, high variation)

### 9. Best Segment (Uploaded File)

**Extraction Method:**
1. Extract all overlapping segments from the uploaded file using sliding window (default: 8 notes, step: 1)
2. For each segment, create a feature vector (intervals, durations, contour, nPVI)
3. Compare all segments from uploaded file against all segments from candidate file
4. Find the segment pair with minimum weighted distance
5. Return the start and end indices of the best-matching segment from the uploaded file

**What it Represents:**
- The note indices (start-end) of the segment from your uploaded file that best matches the candidate piece
- Shows which part of your file is most similar to the candidate
- Indices are 0-based note positions in the flattened note sequence

**Example Values:**
- `"0-8"` (first 8 notes)
- `"15-23"` (notes 15-23)
- `"42-50"` (notes 42-50)

### 10. Best Segment (Candidate File)

**Extraction Method:**
- Same process as above, but returns the segment from the candidate file that best matches the uploaded file

**What it Represents:**
- The note indices (start-end) of the segment from the candidate piece that best matches your uploaded file
- Shows which part of the candidate piece is most similar to your file
- Indices are 0-based note positions in the flattened note sequence

**Example Values:**
- `"1-9"` (notes 1-9 of candidate)
- `"20-28"` (notes 20-28 of candidate)
- `"100-108"` (notes 100-108 of candidate)

## Detailed Similarity Breakdown

The web interface also displays a similarity breakdown showing three category-specific similarity percentages:

### Melody Similarity Percentage

**Calculation:**
1. Extract melodic intervals (semitones between consecutive notes) from both segments
2. Extract contour counts (ups, downs, flats) from both segments
3. Combine: `melody_vector = [intervals..., contour_counts...]`
4. Calculate Euclidean distance: `melody_distance = sqrt(sum((vector_a[i] - vector_b[i])²))`
5. Add length penalty: `melody_distance += abs(interval_length_diff) × 0.01`
6. Convert to similarity: `melody_similarity = 1 / (1 + melody_distance)`
7. Convert to percentage: `melody_percentage = melody_similarity × 100`

**What it Measures:**
- Similarity of melodic interval patterns (stepwise vs. leaps)
- Similarity of overall melodic direction (ascending, descending, static)
- Higher percentages indicate more similar melodic characteristics

### Rhythm Similarity Percentage

**Calculation:**
1. Extract normalized durations from both segments (divided by segment mean)
2. Extract nPVI (Normalized Pairwise Variability Index) from both segments
3. Combine: `rhythm_vector = [normalized_durations..., nPVI]`
4. Calculate Euclidean distance: `rhythm_distance = sqrt(sum((vector_a[i] - vector_b[i])²))`
5. Add length penalty: `rhythm_distance += abs(duration_length_diff) × 0.05`
6. Convert to similarity: `rhythm_similarity = 1 / (1 + rhythm_distance)`
7. Convert to percentage: `rhythm_percentage = rhythm_similarity × 100`

**What it Measures:**
- Similarity of rhythmic patterns (note duration sequences)
- Similarity of rhythm variability (nPVI from Patel 2000)
- Higher percentages indicate more similar rhythmic characteristics

### Structure Similarity Percentage

**Calculation:**
1. Extract contour counts (ups, downs, flats) from both segments
2. Convert to ratios: `contour_ratios = [ups/total, downs/total, flats/total]`
3. Calculate interval statistics: range and mean absolute value
4. Combine: `structure_vector = [contour_ratios..., interval_stats...]`
5. Calculate Euclidean distance: `structure_distance = sqrt(sum((vector_a[i] - vector_b[i])²))`
6. Add length penalty: `structure_distance += abs(total_length_diff) × 0.005`
7. Convert to similarity: `structure_similarity = 1 / (1 + structure_distance)`
8. Convert to percentage: `structure_percentage = structure_similarity × 100`

**What it Measures:**
- Similarity of high-level melodic shape (contour ratios)
- Similarity of interval characteristics (range and mean)
- Higher percentages indicate more similar structural characteristics

## For LLM Training

When generating user-friendly analysis, consider:

1. **Overall similarity**: How similar are the pieces overall? What does the best-matching segment indicate?

2. **Melody similarity**: Do they share similar melodic patterns? Are intervals similar (stepwise, leaps, etc.)?

3. **Rhythm similarity**: Do they share rhythmic patterns? Is the rhythm variability similar?

4. **Structure similarity**: Do they have similar melodic shapes? Similar proportions of ascending/descending movements?

5. **Context**: Consider the genre, period, and composer context when interpreting scores.

6. **Limitations**: Best-match approach finds local similarities; overall pieces may still differ in other ways.

