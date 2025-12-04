"""
Kern format parser with robust encoding handling and efficient processing.
"""

import re
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from .data_models import MusicFeatures, AnalysisConfig
from .structural_analyzer import StructuralAnalyzer
from .music21_adapter import Music21Adapter


class KernParser:
    """Robust parser for Kern format music files with efficient processing."""
    
    def __init__(self, config: Optional[AnalysisConfig] = None):
        self.config = config or AnalysisConfig()
        self.structural_analyzer = StructuralAnalyzer()
        
        # Dynamic markings to loudness mapping
        self.dynamic_markings = {
            'ppp': 1, 'pp': 2, 'p': 3, 'mp': 4, 'mf': 5, 'f': 6, 'ff': 7, 'fff': 8
        }
        
        # Note duration to relative duration mapping (Kern specification)
        self.duration_map = {
            '0': 8.0,    # breve
            '1': 4.0,    # whole note
            '2': 2.0,    # half note
            '3': 1.33,   # half-note triplet
            '4': 1.0,    # quarter note
            '6': 0.67,   # quarter-note triplet
            '8': 0.5,    # eighth note
            '12': 0.33,  # eighth-note triplet
            '16': 0.25,  # sixteenth note
            '24': 0.17,  # sixteenth-note triplet
            '32': 0.125, # thirty-second note
            '64': 0.0625, # sixty-fourth note
            '128': 0.03125 # one-hundred and twenty-eighth note
        }
        
        # Pitch class to MIDI note number mapping (C4 = 60)
        self.pitch_map = {
            'c': 0, 'c#': 1, 'd-': 1, 'd': 2, 'd#': 3, 'e-': 3, 'e': 4, 'e#': 5,
            'f-': 4, 'f': 5, 'f#': 6, 'g-': 6, 'g': 7, 'g#': 8, 'a-': 8, 'a': 9,
            'a#': 10, 'b-': 10, 'b': 11, 'b#': 0
        }
        
        # Compiled regex patterns for efficiency
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile regex patterns for efficient processing."""
        self.duration_pattern = re.compile(r'(\d+(?:\.\d+)?)')
        self.pitch_pattern = re.compile(r'([a-g][#-]?)(\d*)')
        self.dynamic_pattern = re.compile(r'\b(ppp|pp|p|mp|mf|f|ff|fff)\b', re.IGNORECASE)
    
    def parse_file(self, file_path: str) -> MusicFeatures:
        """Parse a single Kern file and extract features efficiently."""
        start_time = time.time()
        file_id = Path(file_path).stem
        
        # Delegate to music21 if enabled
        if getattr(self.config, 'use_music21', False):
            adapter = Music21Adapter()
            return adapter.parse_file(file_path)

        try:
            content = self._read_file_with_encoding_fallback(file_path)
            lines = content.split('\n')
            
            # Extract metadata efficiently
            metadata = self._extract_metadata_batch(lines)
            
            # Find music data start
            music_start = self._find_music_start(lines)
            if music_start == -1:
                raise ValueError(f"No **kern marker found in {file_path}")
            
            # Extract music data
            music_lines = self._extract_music_lines(lines, music_start)
            
            # Calculate features based on config
            features = self._calculate_features(music_lines, metadata, file_path, file_id)
            features.extraction_time = time.time() - start_time
            
            return features
            
        except Exception as e:
            # Return error features
            return MusicFeatures(
                file_path=file_path,
                file_id=file_id,
                processing_errors=[str(e)],
                extraction_time=time.time() - start_time
            )
    
    def _read_file_with_encoding_fallback(self, file_path: str) -> str:
        """Read file with encoding fallback."""
        for encoding in self.config.encoding_fallback:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        
        raise ValueError(f"Could not decode file {file_path} with any supported encoding")
    
    def _extract_metadata_batch(self, lines: List[str]) -> Dict[str, str]:
        """Extract all metadata in one pass."""
        metadata = {}
        fields = ['COM', 'OTL', 'CDT', 'CNT', 'ACO', 'title1', 'title2']
        
        for line in lines:
            if line.startswith('!!!'):
                for field in fields:
                    if line.startswith(f'!!!{field}:'):
                        value = line.split(':', 1)[1].strip() if ':' in line else ''
                        if value:
                            metadata[field] = value
                        break
        
        # If OTL is missing, try to construct title from title1 and title2
        if 'OTL' not in metadata or not metadata.get('OTL'):
            title_parts = []
            if 'title1' in metadata and metadata.get('title1'):
                title_parts.append(metadata['title1'])
            if 'title2' in metadata and metadata.get('title2'):
                title_parts.append(metadata['title2'])
            if title_parts:
                metadata['OTL'] = ': '.join(title_parts)
        
        return metadata
    
    def _find_music_start(self, lines: List[str]) -> int:
        """Find the start of music data."""
        for i, line in enumerate(lines):
            if line.startswith('**kern'):
                return i
        return -1
    
    def _extract_music_lines(self, lines: List[str], start_idx: int) -> List[str]:
        """Extract music lines efficiently."""
        music_lines = []
        for line in lines[start_idx + 1:]:
            if line.strip() and not line.startswith('!'):
                # Include all lines except comments, including metadata lines
                music_lines.append(line)
        return music_lines
    
    def _calculate_features(self, music_lines: List[str], metadata: Dict[str, str], 
                          file_path: str, file_id: str) -> MusicFeatures:
        """Calculate features based on configuration."""
        features = MusicFeatures(
            file_path=file_path,
            file_id=file_id,
            composer=metadata.get('COM', 'Unknown'),
            title=metadata.get('OTL', 'Unknown'),
            key_signature=self._extract_key_signature(music_lines),
            time_signature=self._extract_time_signature(music_lines)
        )
        
        # Skip tempo estimation since it's not factual Kern data
        features.tempo_estimate = 0.0  # Not applicable
        
        # Skip loudness features since Kern files don't contain dynamic markings
        features.average_loudness = 0.0  # Not applicable
        features.loudness_variance = 0.0  # Not applicable
        
        if self.config.extract_rhythm:
            features.note_density = self._calculate_note_density(music_lines)
            features.rhythmic_complexity = self._calculate_rhythmic_complexity(music_lines)
            features.note_durations = self._extract_note_durations(music_lines)
        
        if self.config.extract_melody:
            features.melodic_range = self._calculate_melodic_range(music_lines)
            features.pitch_classes = self._extract_pitch_classes(music_lines)
            features.intervals = self._calculate_intervals(music_lines)
        
        # Skip dynamic markings since Kern files don't contain them
        features.dynamic_markings = []
        
        # Perform structural analysis
        features.structural_features = self.structural_analyzer.analyze_structure(
            music_lines, features.key_signature, features.time_signature
        )
        
        # Count total features
        features.feature_count = len(features.get_feature_vector())
        
        return features
    
    def _extract_key_signature(self, music_lines: List[str]) -> str:
        """Extract key signature from Kern file.
        
        The *k[...] marker contains sharps/flats list, but the actual key is specified
        in a following line as *[key]: (e.g., *B-:, *C:, *E-:, *a:, *d:).
        The key marker comes 1-2 lines after the *k[...] line.
        """
        # Find *k[...] marker and look for key signature in following lines
        for i, line in enumerate(music_lines):
            stripped_line = line.strip()
            # Look for *k[...] pattern (but not *kern)
            if stripped_line.startswith('*k[') or (stripped_line.startswith('*k') and not stripped_line.startswith('*kern')):
                # Check the next 2 lines (1-2 lines after *k[...]) for the key signature marker
                for j in range(i + 1, min(i + 3, len(music_lines))):
                    next_line = music_lines[j].strip()
                    # Look for key signature marker like *B-:, *C:, *E-:, *a:, *d:
                    # Format: *[key]: where key can be like "B-", "C", "E-", "a", "d"
                    if next_line.startswith('*') and next_line.endswith(':'):
                        # Extract key name (everything between * and :)
                        key_name = next_line[1:-1]
                        # Skip time signatures like *M4/4, *M3/4, etc. and other non-key markers
                        if key_name and not key_name.startswith('M') and not key_name.startswith('clef'):
                            # Return the key signature name
                            return key_name
        return 'C'  # Default to C major
    
    def _extract_time_signature(self, music_lines: List[str]) -> str:
        """Extract time signature from *M markers."""
        for line in music_lines:
            if line.startswith('*M') and '/' in line:
                # Extract time signature like *M4/4 or *M6/8
                time_sig = line[2:]
                return time_sig
        return "4/4"  # Default to 4/4
    
    def _estimate_tempo(self, time_signature: str, music_lines: List[str]) -> float:
        """Estimate tempo based on note density, rhythm patterns, and time signature."""
        try:
            numerator, denominator = map(int, time_signature.split('/'))
        except:
            numerator, denominator = 4, 4
        
        # First, try to find explicit tempo markings
        explicit_tempo = self._find_explicit_tempo(music_lines)
        if explicit_tempo > 0:
            return explicit_tempo
        
        # Calculate note density and rhythm characteristics
        total_duration = 0
        note_count = 0
        short_notes = 0  # Count of eighth notes and shorter
        long_notes = 0   # Count of half notes and longer
        
        for line in music_lines:
            if line.strip() and not line.startswith('='):
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r') and not note.startswith('='):
                        duration = self._extract_note_duration(note)
                        if duration > 0:
                            total_duration += duration
                            note_count += 1
                            
                            # Categorize by duration
                            if duration <= 0.5:  # Eighth note or shorter
                                short_notes += 1
                            elif duration >= 2.0:  # Half note or longer
                                long_notes += 1
        
        if note_count == 0:
            return 120.0  # Default tempo
        
        # Calculate tempo based on note density and rhythm patterns
        measures = sum(1 for line in music_lines if line.strip() == '=')
        
        if measures > 0:
            notes_per_measure = note_count / measures
            avg_duration = total_duration / note_count
            
            # Estimate tempo based on note density and average duration
            # More notes per measure typically indicates faster tempo
            # Shorter average duration also indicates faster tempo
            
            if notes_per_measure > 8:  # Very dense - likely fast
                if avg_duration < 0.5:  # Very short notes
                    estimated_tempo = 160.0
                elif avg_duration < 1.0:  # Short notes
                    estimated_tempo = 140.0
                else:
                    estimated_tempo = 120.0
            elif notes_per_measure > 6:  # Dense
                if avg_duration < 0.5:
                    estimated_tempo = 140.0
                elif avg_duration < 1.0:
                    estimated_tempo = 120.0
                else:
                    estimated_tempo = 100.0
            elif notes_per_measure > 4:  # Moderate
                if avg_duration < 0.5:
                    estimated_tempo = 120.0
                elif avg_duration < 1.0:
                    estimated_tempo = 100.0
                else:
                    estimated_tempo = 80.0
            elif notes_per_measure > 2:  # Sparse
                if avg_duration < 1.0:
                    estimated_tempo = 100.0
                else:
                    estimated_tempo = 80.0
            else:  # Very sparse - likely slow
                estimated_tempo = 60.0
        else:
            # Fallback based on average duration
            avg_duration = total_duration / note_count
            if avg_duration < 0.5:
                estimated_tempo = 120.0
            elif avg_duration < 1.0:
                estimated_tempo = 100.0
            else:
                estimated_tempo = 80.0
        
        # Adjust for time signature
        if denominator == 2:  # Cut time - typically faster
            estimated_tempo *= 1.1
        elif denominator == 8:  # Compound time - typically moderate
            estimated_tempo *= 0.95
        
        # Clamp to reasonable tempo range
        return max(60.0, min(180.0, estimated_tempo))
    
    def _find_explicit_tempo(self, music_lines: List[str]) -> float:
        """Look for explicit tempo markings in the music data."""
        # Look for MM (metronome mark) patterns
        for line in music_lines:
            if 'MM' in line:
                # Extract number after MM
                import re
                mm_match = re.search(r'MM(\d+)', line)
                if mm_match:
                    return float(mm_match.group(1))
        
        # Look for tempo words
        tempo_words = {
            'largo': 60, 'adagio': 70, 'andante': 90, 'moderato': 110,
            'allegro': 130, 'presto': 160, 'prestissimo': 180
        }
        
        for line in music_lines:
            line_lower = line.lower()
            for word, tempo in tempo_words.items():
                if word in line_lower:
                    return tempo
        
        return 0.0  # No explicit tempo found
    
    def _extract_note_duration(self, note: str) -> float:
        """Extract duration from a note string efficiently."""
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
    
    def _extract_loudness_features(self, music_lines: List[str]) -> Dict[str, float]:
        """Extract loudness features efficiently."""
        loudness_values = []
        
        for line in music_lines:
            if line.strip():
                # Check for dynamic markings
                dynamic_matches = self.dynamic_pattern.findall(line.lower())
                for dynamic in dynamic_matches:
                    if dynamic in self.dynamic_markings:
                        loudness_values.append(self.dynamic_markings[dynamic])
                
                # Extract from note characteristics
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r') and not note.startswith('='):
                        pitch_height = self._get_pitch_height(note)
                        if pitch_height > 0:
                            loudness = min(1.0, pitch_height / 100.0)
                            loudness_values.append(loudness * 8)
        
        if not loudness_values:
            return {'average': 4.0, 'variance': 1.0}
        
        import statistics
        return {
            'average': statistics.mean(loudness_values),
            'variance': statistics.variance(loudness_values) if len(loudness_values) > 1 else 0.0
        }
    
    def _get_pitch_height(self, note: str) -> int:
        """Get pitch height efficiently."""
        pitch_match = self.pitch_pattern.search(note.lower())
        if pitch_match:
            pitch_class = pitch_match.group(1)
            octave = int(pitch_match.group(2)) if pitch_match.group(2) else 4
            
            if pitch_class in self.pitch_map:
                pitch_num = self.pitch_map[pitch_class]
                return pitch_num + (octave * 12)
        
        return 0
    
    def _calculate_note_density(self, music_lines: List[str]) -> float:
        """Calculate notes per measure efficiently."""
        total_notes = 0
        measures = 0
        
        for line in music_lines:
            if line.strip() == '=':
                measures += 1
            elif line.strip() and not line.startswith('='):
                notes = [n for n in line.split() if n and not n.startswith('r')]
                total_notes += len(notes)
        
        return total_notes / max(measures, 1)
    
    def _calculate_melodic_range(self, music_lines: List[str]) -> float:
        """Calculate melodic range efficiently."""
        pitches = []
        
        for line in music_lines:
            if line.strip() and not line.startswith('='):
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r'):
                        pitch_height = self._get_pitch_height(note)
                        if pitch_height > 0:
                            pitches.append(pitch_height)
        
        if len(pitches) < 2:
            return 0.0
        
        # Ensure we have valid pitches
        valid_pitches = [p for p in pitches if p > 0]
        if len(valid_pitches) < 2:
            return 0.0
        
        melodic_range = max(valid_pitches) - min(valid_pitches)
        # Ensure melodic range is never negative (shouldn't happen, but safety check)
        return max(0.0, melodic_range)
    
    def _calculate_rhythmic_complexity(self, music_lines: List[str]) -> float:
        """Calculate rhythmic complexity efficiently."""
        durations = []
        
        for line in music_lines:
            if line.strip() and not line.startswith('='):
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r'):
                        duration = self._extract_note_duration(note)
                        if duration > 0:
                            durations.append(duration)
        
        if not durations:
            return 0.0
        
        import statistics
        mean_duration = statistics.mean(durations)
        if mean_duration == 0:
            return 0.0
        
        std_duration = statistics.stdev(durations) if len(durations) > 1 else 0.0
        return std_duration / mean_duration
    
    def _extract_dynamic_markings(self, music_lines: List[str]) -> List[str]:
        """Extract dynamic markings efficiently."""
        markings = []
        for line in music_lines:
            matches = self.dynamic_pattern.findall(line.lower())
            markings.extend(matches)
        return markings
    
    def _extract_note_durations(self, music_lines: List[str]) -> List[str]:
        """Extract note durations efficiently."""
        durations = []
        for line in music_lines:
            if line.strip() and not line.startswith('='):
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r'):
                        duration_match = self.duration_pattern.match(note)
                        if duration_match:
                            durations.append(duration_match.group(1))
        return durations
    
    def _extract_pitch_classes(self, music_lines: List[str]) -> List[str]:
        """Extract pitch classes efficiently."""
        pitch_classes = []
        for line in music_lines:
            if line.strip() and not line.startswith('='):
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r'):
                        pitch_match = self.pitch_pattern.search(note.lower())
                        if pitch_match:
                            pitch_classes.append(pitch_match.group(1))
        return pitch_classes
    
    def _calculate_intervals(self, music_lines: List[str]) -> List[int]:
        """Calculate melodic intervals efficiently."""
        pitches = []
        
        for line in music_lines:
            if line.strip() and not line.startswith('='):
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r'):
                        pitch_height = self._get_pitch_height(note)
                        if pitch_height > 0:
                            pitches.append(pitch_height)
        
        intervals = []
        for i in range(1, len(pitches)):
            intervals.append(pitches[i] - pitches[i-1])
        
        return intervals
