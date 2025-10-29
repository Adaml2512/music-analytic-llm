"""
Structural analyzer for extracting passages and melodic progressions from Kern notation.
"""

import re
from typing import List, Dict, Tuple, Optional, Set
from dataclasses import dataclass
from collections import defaultdict, Counter
from .data_models import MusicalPassage, StructuralFeatures


class StructuralAnalyzer:
    """Analyzes structural components of music from Kern notation."""
    
    def __init__(self):
        # Pitch class to MIDI note number mapping (C4 = 60)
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
    
    def analyze_structure(self, music_lines: List[str], key_signature: str, time_signature: str) -> StructuralFeatures:
        """Analyze the structural components of a piece."""
        # Extract all notes and their positions
        all_notes = self._extract_all_notes_with_positions(music_lines)
        
        # Extract passages based on time signature
        passages = self._extract_passages(all_notes, time_signature)
        
        # Extract note sequences of different lengths
        note_sequences = self._extract_note_sequences(all_notes)
        
        # Extract duration patterns
        duration_patterns = self._extract_duration_patterns(all_notes)
        
        # Calculate melodic contour
        melodic_contour = self._calculate_melodic_contour(all_notes)
        
        # Detect phrase boundaries
        phrase_boundaries = self._detect_phrase_boundaries(all_notes, time_signature)
        
        # Find repetition patterns
        repetition_patterns = self._find_repetition_patterns(passages)
        
        return StructuralFeatures(
            key_signature=key_signature,
            time_signature=time_signature,
            passages=passages,
            note_sequences=note_sequences,
            duration_patterns=duration_patterns,
            melodic_contour=melodic_contour,
            harmonic_progression=[],  # TODO: Implement harmonic analysis
            phrase_boundaries=phrase_boundaries,
            repetition_patterns=repetition_patterns
        )
    
    def _extract_all_notes_with_positions(self, music_lines: List[str]) -> List[Dict]:
        """Extract all notes with their positions and durations."""
        notes = []
        measure_count = 0
        
        for line_idx, line in enumerate(music_lines):
            if line.strip() == '=':
                measure_count += 1
                continue
            
            if line.strip() and not line.startswith('='):
                note_parts = line.split()
                for note_part in note_parts:
                    if note_part and not note_part.startswith('r'):
                        note_info = self._parse_note(note_part)
                        if note_info:
                            note_info['measure'] = measure_count
                            note_info['line'] = line_idx
                            notes.append(note_info)
        
        return notes
    
    def _parse_note(self, note_str: str) -> Optional[Dict]:
        """Parse a single note string into components."""
        # Extract duration
        duration_match = self.duration_pattern.search(note_str)
        duration = 1.0  # Default quarter note
        if duration_match:
            duration_str = duration_match.group(1)
            if duration_str in self.duration_map:
                duration = self.duration_map[duration_str]
            else:
                try:
                    duration = float(duration_str)
                except ValueError:
                    duration = 1.0
        
        # Extract pitch
        pitch_match = self.pitch_pattern.search(note_str.lower())
        if pitch_match:
            pitch_class = pitch_match.group(1)
            octave = int(pitch_match.group(2)) if pitch_match.group(2) else 4
            
            if pitch_class in self.pitch_map:
                pitch_num = self.pitch_map[pitch_class]
                midi_note = pitch_num + (octave * 12)
                return {
                    'note': note_str,
                    'pitch_class': pitch_class,
                    'octave': octave,
                    'midi_note': midi_note,
                    'duration': duration
                }
        
        return None
    
    def _extract_passages(self, all_notes: List[Dict], time_signature: str) -> List[MusicalPassage]:
        """Extract musical passages optimized for melody analysis."""
        passages = []
        
        if len(all_notes) < 4:  # Need at least 4 notes for meaningful passages
            return passages
        
        # For melodies, extract key passages: start-to-middle, middle-to-end, start-to-end
        total_notes = len(all_notes)
        middle_point = total_notes // 2
        
        # Passage 1: Start to middle
        start_to_middle = all_notes[:middle_point]
        if len(start_to_middle) >= 2:
            passages.append(self._create_passage(start_to_middle, "start_to_middle", 0))
        
        # Passage 2: Middle to end
        middle_to_end = all_notes[middle_point:]
        if len(middle_to_end) >= 2:
            passages.append(self._create_passage(middle_to_end, "middle_to_end", middle_point))
        
        # Passage 3: Start to end (entire melody)
        if len(all_notes) >= 4:
            passages.append(self._create_passage(all_notes, "start_to_end", 0))
        
        # Passage 4: First quarter
        quarter_point = total_notes // 4
        if quarter_point >= 2:
            first_quarter = all_notes[:quarter_point]
            passages.append(self._create_passage(first_quarter, "first_quarter", 0))
        
        # Passage 5: Last quarter
        last_quarter_start = total_notes - quarter_point
        if last_quarter_start < total_notes:
            last_quarter = all_notes[last_quarter_start:]
            passages.append(self._create_passage(last_quarter, "last_quarter", last_quarter_start))
        
        return passages
    
    def _create_passage(self, notes: List[Dict], passage_type: str, start_position: int) -> MusicalPassage:
        """Create a MusicalPassage from a list of notes."""
        passage_notes = [note['note'] for note in notes]
        passage_durations = [note['duration'] for note in notes]
        passage_pitches = [note['midi_note'] for note in notes]
        
        # Calculate intervals
        intervals = []
        for i in range(1, len(passage_pitches)):
            intervals.append(passage_pitches[i] - passage_pitches[i-1])
        
        return MusicalPassage(
            notes=passage_notes,
            durations=passage_durations,
            pitches=passage_pitches,
            intervals=intervals,
            total_duration=sum(passage_durations),
            passage_id=f"{passage_type}_{start_position}",
            measure_position=start_position
        )
    
    def _extract_note_sequences(self, all_notes: List[Dict]) -> List[List[str]]:
        """Extract note sequences of different lengths."""
        sequences = []
        
        # Extract sequences of length 2, 3, 4, 5, 6, 7, 8
        for length in range(2, 9):
            for i in range(len(all_notes) - length + 1):
                sequence = [note['note'] for note in all_notes[i:i+length]]
                sequences.append(sequence)
        
        return sequences
    
    def _extract_duration_patterns(self, all_notes: List[Dict]) -> List[List[float]]:
        """Extract duration patterns corresponding to note sequences."""
        patterns = []
        
        # Extract patterns of length 2, 3, 4, 5, 6, 7, 8
        for length in range(2, 9):
            for i in range(len(all_notes) - length + 1):
                pattern = [note['duration'] for note in all_notes[i:i+length]]
                patterns.append(pattern)
        
        return patterns
    
    def _calculate_melodic_contour(self, all_notes: List[Dict]) -> List[int]:
        """Calculate the melodic contour (direction of melodic movement)."""
        contour = []
        
        for i in range(1, len(all_notes)):
            current_pitch = all_notes[i]['midi_note']
            previous_pitch = all_notes[i-1]['midi_note']
            
            if current_pitch > previous_pitch:
                contour.append(1)  # Ascending
            elif current_pitch < previous_pitch:
                contour.append(-1)  # Descending
            else:
                contour.append(0)  # Same pitch
        
        return contour
    
    def _detect_phrase_boundaries(self, all_notes: List[Dict], time_signature: str) -> List[int]:
        """Detect phrase boundaries based on musical patterns."""
        boundaries = []
        
        # Simple heuristic: phrase boundaries often occur at measure boundaries
        # and after longer notes or rests
        try:
            numerator, denominator = map(int, time_signature.split('/'))
            measure_duration = numerator * (4.0 / denominator)
        except:
            measure_duration = 4.0
        
        # Look for longer notes that might indicate phrase endings
        for i, note in enumerate(all_notes):
            if note['duration'] >= measure_duration:  # Note spans a full measure or more
                boundaries.append(i)
        
        return boundaries
    
    def _find_repetition_patterns(self, passages: List[MusicalPassage]) -> Dict[str, int]:
        """Find repeated passages and their frequency."""
        signatures = [passage.get_signature() for passage in passages]
        return dict(Counter(signatures))
    
    def compare_passages(self, passage1: MusicalPassage, passage2: MusicalPassage) -> float:
        """Compare two passages and return similarity score."""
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
        """Compare two interval patterns."""
        if not intervals1 or not intervals2:
            return 0.0
        
        # Use longest common subsequence for interval comparison
        lcs_length = self._longest_common_subsequence(intervals1, intervals2)
        max_length = max(len(intervals1), len(intervals2))
        
        return lcs_length / max_length if max_length > 0 else 0.0
    
    def _compare_rhythm_patterns(self, rhythm1: List[float], rhythm2: List[float]) -> float:
        """Compare two rhythm patterns."""
        if not rhythm1 or not rhythm2:
            return 0.0
        
        # Normalize durations to compare patterns
        norm1 = [d / max(rhythm1) for d in rhythm1]
        norm2 = [d / max(rhythm2) for d in rhythm2]
        
        # Use longest common subsequence for rhythm comparison
        lcs_length = self._longest_common_subsequence(norm1, norm2)
        max_length = max(len(rhythm1), len(rhythm2))
        
        return lcs_length / max_length if max_length > 0 else 0.0
    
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
