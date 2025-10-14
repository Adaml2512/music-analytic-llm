#!/usr/bin/env python3
"""
ScoreSense Music Analysis System
Extracts tempo, loudness, and structural features from Kern format music files.
"""

import os
import re
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
import statistics
from collections import Counter, defaultdict


@dataclass
class MusicFeatures:
    """Container for extracted music features"""
    file_path: str
    composer: str
    title: str
    key_signature: str
    time_signature: str
    tempo_estimate: float
    average_loudness: float
    loudness_variance: float
    note_density: float
    melodic_range: float
    rhythmic_complexity: float
    dynamic_markings: List[str]
    note_durations: List[str]
    pitch_classes: List[str]
    intervals: List[int]


class KernParser:
    """Parser for Kern format music files"""
    
    def __init__(self):
        self.dynamic_markings = {
            'ppp': 1, 'pp': 2, 'p': 3, 'mp': 4, 'mf': 5, 'f': 6, 'ff': 7, 'fff': 8
        }
        
        # Note duration to relative duration mapping
        self.duration_map = {
            '1': 4.0,    # whole note
            '2': 2.0,    # half note
            '4': 1.0,    # quarter note
            '8': 0.5,    # eighth note
            '16': 0.25,  # sixteenth note
            '32': 0.125, # thirty-second note
            '64': 0.0625 # sixty-fourth note
        }
        
        # Pitch class to MIDI note number mapping (C4 = 60)
        self.pitch_map = {
            'c': 0, 'c#': 1, 'd-': 1, 'd': 2, 'd#': 3, 'e-': 3, 'e': 4, 'e#': 5,
            'f-': 4, 'f': 5, 'f#': 6, 'g-': 6, 'g': 7, 'g#': 8, 'a-': 8, 'a': 9,
            'a#': 10, 'b-': 10, 'b': 11, 'b#': 0
        }

    def parse_file(self, file_path: str) -> MusicFeatures:
        """Parse a single Kern file and extract features"""
        # Try different encodings to handle various file formats
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        content = None
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                break
            except UnicodeDecodeError:
                continue
        
        if content is None:
            raise ValueError(f"Could not decode file {file_path} with any supported encoding")
        
        lines = content.split('\n')
        
        # Extract metadata
        composer = self._extract_metadata(lines, 'COM')
        title = self._extract_metadata(lines, 'OTL')
        key_signature = self._extract_key_signature(lines)
        time_signature = self._extract_time_signature(lines)
        
        # Extract musical content
        kern_lines = [line for line in lines if line.startswith('**kern') or 
                     (line and not line.startswith('!') and not line.startswith('*') and line.strip())]
        
        # Find the start of actual music data
        music_start = -1
        for i, line in enumerate(lines):
            if line.startswith('**kern'):
                music_start = i
                break
        
        if music_start == -1:
            raise ValueError(f"No **kern marker found in {file_path}")
        
        # Extract music data after **kern marker
        music_lines = []
        for line in lines[music_start + 1:]:
            if line.strip() and not line.startswith('!') and not line.startswith('*'):
                music_lines.append(line)
        
        # Calculate features
        tempo_estimate = self._estimate_tempo(time_signature, music_lines)
        loudness_data = self._extract_loudness_features(music_lines)
        note_density = self._calculate_note_density(music_lines)
        melodic_range = self._calculate_melodic_range(music_lines)
        rhythmic_complexity = self._calculate_rhythmic_complexity(music_lines)
        dynamic_markings = self._extract_dynamic_markings(music_lines)
        note_durations = self._extract_note_durations(music_lines)
        pitch_classes = self._extract_pitch_classes(music_lines)
        intervals = self._calculate_intervals(music_lines)
        
        return MusicFeatures(
            file_path=file_path,
            composer=composer,
            title=title,
            key_signature=key_signature,
            time_signature=time_signature,
            tempo_estimate=tempo_estimate,
            average_loudness=loudness_data['average'],
            loudness_variance=loudness_data['variance'],
            note_density=note_density,
            melodic_range=melodic_range,
            rhythmic_complexity=rhythmic_complexity,
            dynamic_markings=dynamic_markings,
            note_durations=note_durations,
            pitch_classes=pitch_classes,
            intervals=intervals
        )

    def _extract_metadata(self, lines: List[str], field: str) -> str:
        """Extract metadata field from file header"""
        for line in lines:
            if line.startswith(f'!!!{field}:'):
                return line.split(':', 1)[1].strip()
        return "Unknown"

    def _extract_key_signature(self, lines: List[str]) -> str:
        """Extract key signature from *k[] markers"""
        for line in lines:
            if line.startswith('*k[') and line.endswith(']'):
                return line[3:-1]
        return "C"

    def _extract_time_signature(self, lines: List[str]) -> str:
        """Extract time signature from *M markers"""
        for line in lines:
            if line.startswith('*M') and '/' in line:
                return line[2:]
        return "4/4"

    def _estimate_tempo(self, time_signature: str, music_lines: List[str]) -> float:
        """Estimate tempo based on note density and time signature"""
        try:
            numerator, denominator = map(int, time_signature.split('/'))
        except:
            numerator, denominator = 4, 4
        
        # Count total note durations
        total_duration = 0
        note_count = 0
        
        for line in music_lines:
            if line.strip() and not line.startswith('='):
                # Split by spaces to get individual notes
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r') and not note.startswith('='):
                        # Extract duration from note
                        duration = self._extract_note_duration(note)
                        if duration > 0:
                            total_duration += duration
                            note_count += 1
        
        if note_count == 0:
            return 120.0  # Default tempo
        
        # Estimate tempo based on note density
        # Higher note density suggests faster tempo
        density_factor = note_count / max(total_duration, 1)
        base_tempo = 120.0
        
        # Adjust tempo based on density and time signature
        if density_factor > 2.0:
            tempo_multiplier = 1.5
        elif density_factor > 1.0:
            tempo_multiplier = 1.2
        else:
            tempo_multiplier = 0.8
        
        return base_tempo * tempo_multiplier

    def _extract_note_duration(self, note: str) -> float:
        """Extract duration from a note string"""
        # Remove ties, slurs, and other markings
        clean_note = re.sub(r'[\\/LJk]', '', note)
        
        # Extract duration (number at the beginning)
        duration_match = re.match(r'(\d+(?:\.\d+)?)', clean_note)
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
        """Extract loudness features from dynamic markings and note characteristics"""
        loudness_values = []
        dynamic_markings = []
        
        for line in music_lines:
            if line.strip():
                # Look for dynamic markings
                for dynamic in self.dynamic_markings:
                    if dynamic in line.lower():
                        loudness_values.append(self.dynamic_markings[dynamic])
                        dynamic_markings.append(dynamic)
                
                # Extract loudness from note characteristics
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r') and not note.startswith('='):
                        # Higher notes might suggest louder dynamics
                        pitch_height = self._get_pitch_height(note)
                        if pitch_height > 0:
                            # Map pitch height to loudness (0-1 scale)
                            loudness = min(1.0, pitch_height / 100.0)
                            loudness_values.append(loudness * 8)  # Scale to 1-8 range
        
        if not loudness_values:
            return {'average': 4.0, 'variance': 1.0}
        
        return {
            'average': statistics.mean(loudness_values),
            'variance': statistics.variance(loudness_values) if len(loudness_values) > 1 else 0.0
        }

    def _get_pitch_height(self, note: str) -> int:
        """Get approximate pitch height from note string"""
        # Extract pitch class and octave
        pitch_match = re.search(r'([a-g][#-]?)(\d*)', note.lower())
        if pitch_match:
            pitch_class = pitch_match.group(1)
            octave = int(pitch_match.group(2)) if pitch_match.group(2) else 4
            
            # Get pitch class number
            if pitch_class in self.pitch_map:
                pitch_num = self.pitch_map[pitch_class]
                return pitch_num + (octave * 12)
        
        return 0

    def _calculate_note_density(self, music_lines: List[str]) -> float:
        """Calculate notes per measure"""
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
        """Calculate melodic range in semitones"""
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
        
        return max(pitches) - min(pitches)

    def _calculate_rhythmic_complexity(self, music_lines: List[str]) -> float:
        """Calculate rhythmic complexity based on note duration variety"""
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
        
        # Calculate coefficient of variation (standard deviation / mean)
        mean_duration = statistics.mean(durations)
        if mean_duration == 0:
            return 0.0
        
        std_duration = statistics.stdev(durations) if len(durations) > 1 else 0.0
        return std_duration / mean_duration

    def _extract_dynamic_markings(self, music_lines: List[str]) -> List[str]:
        """Extract all dynamic markings from the music"""
        markings = []
        
        for line in music_lines:
            for dynamic in self.dynamic_markings:
                if dynamic in line.lower():
                    markings.append(dynamic)
        
        return markings

    def _extract_note_durations(self, music_lines: List[str]) -> List[str]:
        """Extract all note durations from the music"""
        durations = []
        
        for line in music_lines:
            if line.strip() and not line.startswith('='):
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r'):
                        duration_match = re.match(r'(\d+(?:\.\d+)?)', note)
                        if duration_match:
                            durations.append(duration_match.group(1))
        
        return durations

    def _extract_pitch_classes(self, music_lines: List[str]) -> List[str]:
        """Extract pitch classes from the music"""
        pitch_classes = []
        
        for line in music_lines:
            if line.strip() and not line.startswith('='):
                notes = line.split()
                for note in notes:
                    if note and not note.startswith('r'):
                        pitch_match = re.search(r'([a-g][#-]?)', note.lower())
                        if pitch_match:
                            pitch_classes.append(pitch_match.group(1))
        
        return pitch_classes

    def _calculate_intervals(self, music_lines: List[str]) -> List[int]:
        """Calculate melodic intervals between consecutive notes"""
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
            interval = pitches[i] - pitches[i-1]
            intervals.append(interval)
        
        return intervals


class MusicAnalyzer:
    """Main analyzer class for processing multiple music files"""
    
    def __init__(self, themes_dir: str):
        self.themes_dir = Path(themes_dir)
        self.parser = KernParser()
        self.features_list: List[MusicFeatures] = []
    
    def analyze_all_files(self) -> List[MusicFeatures]:
        """Analyze all .thm files in the themes directory"""
        print(f"Analyzing music files in {self.themes_dir}")
        
        # Find all .thm files
        thm_files = list(self.themes_dir.rglob("*.thm"))
        print(f"Found {len(thm_files)} music files")
        
        for i, file_path in enumerate(thm_files):
            try:
                print(f"Processing {i+1}/{len(thm_files)}: {file_path.name}")
                features = self.parser.parse_file(str(file_path))
                self.features_list.append(features)
            except Exception as e:
                print(f"Error processing {file_path}: {e}")
                continue
        
        print(f"Successfully analyzed {len(self.features_list)} files")
        return self.features_list
    
    def normalize_features(self) -> Dict[str, Any]:
        """Normalize tempo and loudness features across all examples"""
        if not self.features_list:
            return {}
        
        # Extract raw values
        tempos = [f.tempo_estimate for f in self.features_list]
        loudnesses = [f.average_loudness for f in self.features_list]
        note_densities = [f.note_density for f in self.features_list]
        melodic_ranges = [f.melodic_range for f in self.features_list]
        rhythmic_complexities = [f.rhythmic_complexity for f in self.features_list]
        
        # Calculate normalization parameters
        tempo_stats = {
            'mean': statistics.mean(tempos),
            'std': statistics.stdev(tempos) if len(tempos) > 1 else 0.0,
            'min': min(tempos),
            'max': max(tempos)
        }
        
        loudness_stats = {
            'mean': statistics.mean(loudnesses),
            'std': statistics.stdev(loudnesses) if len(loudnesses) > 1 else 0.0,
            'min': min(loudnesses),
            'max': max(loudnesses)
        }
        
        # Normalize features
        for features in self.features_list:
            # Z-score normalization
            features.tempo_estimate = (features.tempo_estimate - tempo_stats['mean']) / max(tempo_stats['std'], 0.001)
            features.average_loudness = (features.average_loudness - loudness_stats['mean']) / max(loudness_stats['std'], 0.001)
        
        return {
            'tempo_stats': tempo_stats,
            'loudness_stats': loudness_stats,
            'total_files': len(self.features_list)
        }
    
    def save_results(self, output_file: str = "music_analysis_results.json"):
        """Save analysis results to JSON file"""
        results = {
            'features': [asdict(f) for f in self.features_list],
            'summary': {
                'total_files': len(self.features_list),
                'composers': list(set(f.composer for f in self.features_list)),
                'time_signatures': list(set(f.time_signature for f in self.features_list)),
                'key_signatures': list(set(f.key_signature for f in self.features_list))
            }
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"Results saved to {output_file}")
    
    def get_similar_pieces(self, target_features: MusicFeatures, top_k: int = 5) -> List[Tuple[MusicFeatures, float]]:
        """Find similar pieces based on extracted features"""
        if not self.features_list:
            return []
        
        similarities = []
        
        for features in self.features_list:
            if features.file_path == target_features.file_path:
                continue
            
            # Calculate similarity based on multiple features
            tempo_sim = 1.0 - abs(features.tempo_estimate - target_features.tempo_estimate) / 10.0
            loudness_sim = 1.0 - abs(features.average_loudness - target_features.average_loudness) / 8.0
            density_sim = 1.0 - abs(features.note_density - target_features.note_density) / 10.0
            range_sim = 1.0 - abs(features.melodic_range - target_features.melodic_range) / 100.0
            
            # Weighted similarity score
            similarity = (tempo_sim * 0.3 + loudness_sim * 0.3 + density_sim * 0.2 + range_sim * 0.2)
            similarities.append((features, similarity))
        
        # Sort by similarity and return top k
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]


def main():
    """Main function to run the music analysis"""
    themes_dir = "/Users/adaml2512/music-analytic-llm/Themes"
    
    # Initialize analyzer
    analyzer = MusicAnalyzer(themes_dir)
    
    # Analyze all files
    features = analyzer.analyze_all_files()
    
    if not features:
        print("No features extracted. Exiting.")
        return
    
    # Normalize features
    normalization_stats = analyzer.normalize_features()
    print(f"Normalization completed for {normalization_stats['total_files']} files")
    
    # Save results
    analyzer.save_results()
    
    # Print summary statistics
    print("\n=== ANALYSIS SUMMARY ===")
    print(f"Total files analyzed: {len(features)}")
    print(f"Unique composers: {len(set(f.composer for f in features))}")
    print(f"Time signatures: {set(f.time_signature for f in features)}")
    print(f"Key signatures: {set(f.key_signature for f in features)}")
    
    # Show tempo and loudness statistics
    tempos = [f.tempo_estimate for f in features]
    loudnesses = [f.average_loudness for f in features]
    
    print(f"\nTempo range: {min(tempos):.1f} - {max(tempos):.1f} BPM")
    print(f"Loudness range: {min(loudnesses):.1f} - {max(loudnesses):.1f}")
    
    # Example similarity search
    if len(features) > 1:
        print(f"\n=== SIMILARITY EXAMPLE ===")
        target = features[0]
        similar = analyzer.get_similar_pieces(target, top_k=3)
        
        print(f"Target: {target.composer} - {target.title}")
        print("Similar pieces:")
        for piece, similarity in similar:
            print(f"  {piece.composer} - {piece.title} (similarity: {similarity:.3f})")


if __name__ == "__main__":
    main()
