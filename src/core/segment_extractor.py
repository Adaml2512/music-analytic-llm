"""
Segment extractor for partial melody analysis and comparison.
"""

import re
from typing import List, Dict, Tuple, Optional, Any
from dataclasses import dataclass
from .data_models import MusicFeatures
from .parser import KernParser


@dataclass
class MelodySegment:
    """Represents a segment of a melody with extracted features."""
    start_note: int
    end_note: int
    notes: List[str]
    durations: List[float]
    pitches: List[int]
    intervals: List[int]
    segment_features: Dict[str, float]
    segment_id: str
    
    def get_feature_vector(self) -> List[float]:
        """Get numerical feature vector for this segment."""
        return [
            self.segment_features.get('tempo', 120.0),
            self.segment_features.get('average_loudness', 4.0),
            self.segment_features.get('loudness_variance', 0.0),
            self.segment_features.get('note_density', 0.0),
            self.segment_features.get('melodic_range', 0.0),
            self.segment_features.get('rhythmic_complexity', 0.0)
        ]


class SegmentExtractor:
    """Extract and analyze segments of melodies for detailed comparison."""
    
    def __init__(self, parser: Optional[KernParser] = None):
        self.parser = parser or KernParser()
        
        # Pitch class to MIDI note number mapping
        self.pitch_map = {
            'c': 0, 'c#': 1, 'd-': 1, 'd': 2, 'd#': 3, 'e-': 3, 'e': 4, 'e#': 5,
            'f-': 4, 'f': 5, 'f#': 6, 'g-': 6, 'g': 7, 'g#': 8, 'a-': 8, 'a': 9,
            'a#': 10, 'b-': 10, 'b': 11, 'b#': 0
        }
        
        # Duration mapping
        self.duration_map = {
            '1': 4.0, '2': 2.0, '4': 1.0, '8': 0.5, '16': 0.25, '32': 0.125, '64': 0.0625
        }
        
        # Compiled patterns for efficiency
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile regex patterns for efficient processing."""
        self.duration_pattern = re.compile(r'(\d+(?:\.\d+)?)')
        self.pitch_pattern = re.compile(r'([a-g][#-]?)(\d*)')
    
    def extract_segment(self, file_path: str, start_note: int, end_note: int) -> MelodySegment:
        """Extract a specific segment from a music file."""
        try:
            content = self.parser._read_file_with_encoding_fallback(file_path)
            lines = content.split('\n')
            
            # Find music data start
            music_start = self.parser._find_music_start(lines)
            if music_start == -1:
                raise ValueError(f"No **kern marker found in {file_path}")
            
            # Extract music lines
            music_lines = self.parser._extract_music_lines(lines, music_start)
            
            # Extract all notes from music lines
            all_notes = self._extract_all_notes(music_lines)
            
            # Validate segment bounds
            # Note: end_note is exclusive (like Python slicing), so end_note == len(all_notes) is valid
            if start_note < 0 or end_note > len(all_notes) or start_note >= end_note:
                raise ValueError(f"Invalid segment bounds: {start_note}-{end_note} (total notes: {len(all_notes)})")
            
            # Extract segment
            segment_notes = all_notes[start_note:end_note]
            
            # Calculate segment features
            segment_features = self._calculate_segment_features(segment_notes, music_lines)
            
            # Create segment ID
            segment_id = f"{file_path.split('/')[-1]}_{start_note}_{end_note}"
            
            return MelodySegment(
                start_note=start_note,
                end_note=end_note,
                notes=segment_notes,
                durations=[self._extract_note_duration(note) for note in segment_notes],
                pitches=[self._get_pitch_height(note) for note in segment_notes],
                intervals=self._calculate_intervals(segment_notes),
                segment_features=segment_features,
                segment_id=segment_id
            )
            
        except Exception as e:
            raise ValueError(f"Error extracting segment from {file_path}: {str(e)}")
    
    def extract_segments_by_length(self, file_path: str, segment_length: int, 
                                 overlap: int = 0) -> List[MelodySegment]:
        """Extract overlapping segments of specified length."""
        try:
            content = self.parser._read_file_with_encoding_fallback(file_path)
            lines = content.split('\n')
            
            # Find music data start
            music_start = self.parser._find_music_start(lines)
            if music_start == -1:
                raise ValueError(f"No **kern marker found in {file_path}")
            
            # Extract music lines
            music_lines = self.parser._extract_music_lines(lines, music_start)
            
            # Extract all notes
            all_notes = self._extract_all_notes(music_lines)
            
            segments = []
            step = segment_length - overlap
            
            # Handle files with fewer notes than segment_length
            if len(all_notes) < segment_length:
                # Use all available notes as a single segment
                if len(all_notes) > 0:
                    segment = self.extract_segment(file_path, 0, len(all_notes))
                    segments.append(segment)
                return segments
            
            # Extract segments - ensure end doesn't exceed total notes
            for start in range(0, len(all_notes) - segment_length + 1, step):
                end = min(start + segment_length, len(all_notes))
                if start < end:  # Only extract if valid
                    segment = self.extract_segment(file_path, start, end)
                    segments.append(segment)
            
            return segments
            
        except Exception as e:
            raise ValueError(f"Error extracting segments from {file_path}: {str(e)}")
    
    def extract_theme_segments(self, file_path: str, theme_length: int = 8) -> List[MelodySegment]:
        """Extract thematic segments (typically 8-16 notes) for comparison."""
        return self.extract_segments_by_length(file_path, theme_length, overlap=theme_length//2)
    
    def _extract_all_notes(self, music_lines: List[str]) -> List[str]:
        """Extract all notes from music lines."""
        all_notes = []
        
        for line in music_lines:
            if line.strip() and not line.startswith('='):
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r') and not note.startswith('='):
                        all_notes.append(note)
        
        return all_notes
    
    def _extract_note_duration(self, note: str) -> float:
        """Extract duration from a note string."""
        clean_note = re.sub(r'[\\/LJk]', '', note)
        duration_match = self.duration_pattern.match(clean_note)
        
        if duration_match:
            duration_str = duration_match.group(1)
            if '.' in duration_str:
                base_duration = float(duration_str.split('.')[0])
                dotted = duration_str.count('.')
                return base_duration * (1.5 ** dotted)
            else:
                return float(duration_str)
        
        return 0.0
    
    def _get_pitch_height(self, note: str) -> int:
        """Get pitch height from note string."""
        pitch_match = self.pitch_pattern.search(note.lower())
        if pitch_match:
            pitch_class = pitch_match.group(1)
            octave = int(pitch_match.group(2)) if pitch_match.group(2) else 4
            
            if pitch_class in self.pitch_map:
                pitch_num = self.pitch_map[pitch_class]
                return pitch_num + (octave * 12)
        
        return 0
    
    def _calculate_intervals(self, notes: List[str]) -> List[int]:
        """Calculate melodic intervals between consecutive notes."""
        pitches = [self._get_pitch_height(note) for note in notes]
        intervals = []
        
        for i in range(1, len(pitches)):
            if pitches[i] > 0 and pitches[i-1] > 0:
                intervals.append(pitches[i] - pitches[i-1])
        
        return intervals
    
    def _calculate_segment_features(self, notes: List[str], music_lines: List[str]) -> Dict[str, float]:
        """Calculate features for a specific segment."""
        if not notes:
            return {
                'tempo': 120.0,
                'average_loudness': 4.0,
                'loudness_variance': 0.0,
                'note_density': 0.0,
                'melodic_range': 0.0,
                'rhythmic_complexity': 0.0
            }
        
        # Calculate durations and pitches
        durations = [self._extract_note_duration(note) for note in notes]
        pitches = [self._get_pitch_height(note) for note in notes]
        
        # Filter out invalid pitches
        valid_pitches = [p for p in pitches if p > 0]
        
        # Calculate features
        features = {}
        
        # Tempo estimation (simplified for segments)
        avg_duration = sum(durations) / len(durations) if durations else 1.0
        # Avoid division by zero
        if avg_duration > 0:
            features['tempo'] = max(60.0, min(200.0, 120.0 / avg_duration))
        else:
            features['tempo'] = 120.0  # Default tempo
        
        # Skip loudness features since Kern files don't contain dynamic markings
        features['average_loudness'] = 4.0  # Default middle value
        features['loudness_variance'] = 0.0  # No variance without dynamics
        
        # Note density (notes per unit time)
        total_duration = sum(durations)
        features['note_density'] = len(notes) / max(total_duration, 1.0)
        
        # Melodic range
        if valid_pitches:
            melodic_range = max(valid_pitches) - min(valid_pitches)
            features['melodic_range'] = max(0.0, melodic_range)  # Ensure never negative
        else:
            features['melodic_range'] = 0.0
        
        # Rhythmic complexity
        if durations:
            mean_duration = sum(durations) / len(durations)
            if mean_duration > 0:
                variance = self._calculate_variance(durations)
                features['rhythmic_complexity'] = variance / mean_duration
            else:
                features['rhythmic_complexity'] = 0.0
        else:
            features['rhythmic_complexity'] = 0.0
        
        return features
    
    def _calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of a list of values."""
        if len(values) < 2:
            return 0.0
        
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance
