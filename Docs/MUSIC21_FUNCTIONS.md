# music21 Functions Implemented

This document lists all music21 functions and methods used in the codebase.

## Module: `converter`

### `converter.parse(file_path, format='humdrum')`
- **Location**: `src/core/music21_adapter.py:25`, `src/core/similarity_music21.py:48`
- **Purpose**: Parse Humdrum/**kern format files into music21 Score objects
- **Usage**: Primary file parsing method for all Kern notation files

### `converter.parseData(cleaned, format='humdrum')`
- **Location**: `src/core/similarity_music21.py:46`
- **Purpose**: Parse Humdrum data from a string (after cleaning unsupported directives)
- **Usage**: Used when pre-processing files to remove problematic directives like `*MX`

## Module: `repeat`

### `repeat.Expander(score).process()`
- **Location**: `src/core/music21_adapter.py:27`
- **Purpose**: Expand repeat signs in the score for consistent analysis
- **Usage**: Preprocessing step to normalize repeated sections before feature extraction

## Module: `meter`

### `meter.TimeSignature`
- **Location**: `src/core/music21_adapter.py:22, 41, 150, 197`
- **Purpose**: Access time signature objects from the score
- **Usage**: Extract time signature information (e.g., `4/4`, `3/4`)

### `score.recurse().getElementsByClass(meter.TimeSignature)`
- **Location**: `src/core/music21_adapter.py:41, 197`
- **Purpose**: Find TimeSignature objects in the score hierarchy
- **Usage**: Extract time signature from parsed score

## Stream Methods

### `score.analyze('key')`
- **Location**: `src/core/music21_adapter.py:33, 201`
- **Purpose**: Analyze and detect the key signature of the score
- **Usage**: Extract key signature (e.g., "C major", "A minor")
- **Returns**: Key object with `.name` attribute

### `score.parts[0]`
- **Location**: `src/core/music21_adapter.py:56, 122, 156`
- **Purpose**: Access the first part/voice in a multi-part score
- **Usage**: Extract monophonic line from polyphonic scores

### `score.flatten()` / `stream.flatten()`
- **Location**: `src/core/music21_adapter.py:56, 161, 183`, `src/core/similarity_music21.py:50`
- **Purpose**: Flatten nested hierarchical structure (measures, voices, etc.) into a single stream
- **Usage**: Convert hierarchical score structure to linear sequence of notes
- **Note**: Replaces deprecated `.flat` method

### `stream.notesAndRests.stream()`
- **Location**: `src/core/similarity_music21.py:50`
- **Purpose**: Filter stream to contain only notes and rests
- **Usage**: Remove other elements (clefs, key signatures, etc.) for note-only analysis

### `stream.stripTies(inPlace=True)`
- **Location**: `src/core/music21_adapter.py:61`
- **Purpose**: Remove tied notes, keeping only the first note with combined duration
- **Usage**: Normalize tied notes to avoid double-counting durations

### `part.getElementsByClass('Measure')`
- **Location**: `src/core/music21_adapter.py:122, 157`
- **Purpose**: Extract all Measure objects from a part
- **Usage**: Access measure-level structure for passage extraction

### `score.recurse()`
- **Location**: `src/core/music21_adapter.py:41, 197`
- **Purpose**: Recursively iterate through all elements in the score hierarchy
- **Usage**: Find elements at any nesting level (e.g., TimeSignature, Measure)

### `m.flatten().notes`
- **Location**: `src/core/music21_adapter.py:161, 183`
- **Purpose**: Get all notes from a measure after flattening
- **Usage**: Extract notes from individual measures for passage analysis

## Note/Pitch Methods

### `n.pitch.midi`
- **Location**: `src/core/music21_adapter.py:71, 166, 186, 187`, `src/core/similarity_music21.py:130`
- **Purpose**: Get MIDI note number (0-127) from a note
- **Usage**: Convert pitches to numerical values for interval calculations

### `n.pitch.name`
- **Location**: `src/core/music21_adapter.py:72`
- **Purpose**: Get pitch name as string (e.g., "C", "D#", "Bb")
- **Usage**: Extract pitch class labels

### `n.pitch.nameWithOctave`
- **Location**: `src/core/music21_adapter.py:164`
- **Purpose**: Get pitch name with octave (e.g., "C4", "D#5")
- **Usage**: Full pitch representation for passage notes

### `n.quarterLength`
- **Location**: `src/core/music21_adapter.py:86, 165`, `src/core/similarity_music21.py:129, 131`
- **Purpose**: Get note duration in quarter note units (e.g., 1.0 = quarter note, 0.5 = eighth note)
- **Usage**: Extract rhythmic information for duration analysis

### `analyzed_key.name`
- **Location**: `src/core/music21_adapter.py:34, 201`
- **Purpose**: Get key name as string from analyzed Key object
- **Usage**: Extract key signature name (e.g., "C major", "A minor")

### `ts.ratioString`
- **Location**: `src/core/music21_adapter.py:43, 198`
- **Purpose**: Get time signature as ratio string (e.g., "4/4", "3/4")
- **Usage**: Extract time signature representation

## Module: `music21.analysis.patel`

### `patel.nPVI(stream)`
- **Location**: `src/core/similarity_music21.py:55, 58, 73`
- **Purpose**: Compute normalized Pairwise Variability Index (Patel 2000) for rhythm
- **Usage**: Measure rhythmic variability in a stream
- **Note**: Referenced but currently using custom implementation for efficiency
- **Reference**: Patel, A. D. (2000). "The ratio of successive inter-onset intervals in music"

## Summary by File

### `src/core/music21_adapter.py`
- `converter.parse()` - Parse files
- `repeat.Expander().process()` - Expand repeats
- `score.analyze('key')` - Key detection
- `meter.TimeSignature` - Time signature extraction
- `score.parts[0]` - Part access
- `score.flatten()` / `stream.flatten()` - Flatten hierarchy
- `stream.stripTies()` - Normalize ties
- `part.getElementsByClass('Measure')` - Measure extraction
- `m.flatten().notes` - Note extraction from measures
- `n.pitch.midi` - MIDI conversion
- `n.pitch.name` - Pitch name
- `n.pitch.nameWithOctave` - Full pitch name
- `n.quarterLength` - Duration extraction
- `analyzed_key.name` - Key name
- `ts.ratioString` - Time signature string

### `src/core/similarity_music21.py`
- `converter.parse()` - Parse files
- `converter.parseData()` - Parse from string
- `score.parts[0]` - Part access
- `stream.flatten()` - Flatten hierarchy
- `stream.notesAndRests.stream()` - Filter notes/rests
- `n.pitch.midi` - MIDI conversion
- `n.quarterLength` - Duration extraction
- `patel.nPVI()` - Rhythm variability (referenced)

## Implementation Notes

1. **Preprocessing**: Files are preprocessed with `repeat.Expander()` and `stripTies()` for consistency
2. **Flattening**: All hierarchical structures are flattened before note extraction
3. **Monophonic Extraction**: Multi-part scores use the first part (`parts[0]`)
4. **Error Handling**: All music21 calls are wrapped in try-except blocks for robustness
5. **Deprecation**: Uses `.flatten()` instead of deprecated `.flat` method

## Functions NOT Yet Implemented (From Original Requirements)

The following music21 functions were mentioned but not yet implemented:

- `interval.Interval(note1, note2)` - For explicit interval objects
- `stream.analyze('ambitus')` - Melodic range analysis
- `keyObj.getScaleDegreeFromPitch(n.pitch)` - Scale degree analysis
- `n.pitch.getTonalPitchClass()` - Tonal pitch class
- `n.beatStrength` - Beat strength analysis
- `music21.ngram.NGram` - N-gram pattern matching
- `music21.search` - Pattern search
- `stream.transpose()` - Key normalization
- `stream.augmentOrDiminish()` - Rhythm normalization

These could be added in future enhancements for more sophisticated analysis.

