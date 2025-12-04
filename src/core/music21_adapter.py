"""
music21-based adapter to parse Humdrum/**kern files and extract features.
"""

from pathlib import Path
from typing import List, Dict
import time

from .data_models import MusicFeatures, MusicalPassage, StructuralFeatures


class Music21Adapter:
    """Adapter that uses music21 to parse and analyze Humdrum/**kern content."""

    def parse_file(self, file_path: str) -> MusicFeatures:
        """Parse a file via music21 and return populated MusicFeatures."""
        start_time = time.time()
        file_id = Path(file_path).stem

        try:
            # Extract metadata from file first (composer, title)
            metadata = self._extract_metadata(file_path)
            composer = metadata.get('COM', 'Unknown')
            title = metadata.get('OTL', 'Unknown')

            # Extract key signature from *k[...] markers in the file
            key_signature = self._extract_key_signature_from_file(file_path)

            # Import inside to avoid hard dependency when disabled
            from music21 import converter, meter, repeat, interval

            # Read and pre-clean problematic directives (e.g., *MX) to avoid parser warnings
            # This matches the approach in similarity_music21.py
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as fh:
                    raw = fh.read()
            except Exception:
                raw = None

            # Clean unsupported directives before parsing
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
                # Fallback to direct parsing if file read fails
                score = converter.parse(file_path, format='humdrum')

            # Parse and expand repeats for consistency
            try:
                score = repeat.Expander(score).process()
            except Exception:
                pass

            # Time signature
            time_signature = '4/4'
            try:
                ts = next(score.recurse().getElementsByClass(meter.TimeSignature), None)
                if ts is not None:
                    time_signature = ts.ratioString
            except Exception:
                pass

            features = MusicFeatures(
                file_path=file_path,
                file_id=file_id,
                composer=composer,
                title=title,
                key_signature=key_signature,
                time_signature=time_signature,
            )

            # Flatten to a monophonic line heuristic: take highest notes per offset
            notes_stream = (
                score.parts[0].flatten().notes if getattr(score, 'parts', None) else score.flatten().notes
            )

            # Normalize ties in-place for stable durations
            try:
                notes_stream.stream().stripTies(inPlace=True)
            except Exception:
                pass

            # Pitch classes and intervals
            pitches: List[int] = []
            pc_labels: List[str] = []
            for n in notes_stream:
                if not hasattr(n, 'pitch'):
                    continue
                pitches.append(n.pitch.midi)
                pc_labels.append(n.pitch.name.lower())

            features.pitch_classes = pc_labels

            # Intervals in semitones
            intervals: List[int] = []
            for i in range(1, len(pitches)):
                intervals.append(pitches[i] - pitches[i - 1])
            features.intervals = intervals

            # Note durations (quarterLength -> simple labels)
            durations: List[str] = []
            for n in notes_stream:
                try:
                    ql = float(n.quarterLength)
                except Exception:
                    continue
                if ql >= 4.0:
                    durations.append('1')  # whole
                elif ql >= 2.0:
                    durations.append('2')  # half
                elif ql >= 1.0:
                    durations.append('4')  # quarter
                elif ql >= 0.5:
                    durations.append('8')  # eighth
                elif ql >= 0.25:
                    durations.append('16')  # sixteenth
                else:
                    durations.append('32')
            features.note_durations = durations

            # Rhythmic metrics
            if len(durations) > 0:
                import statistics
                # map back to numerical duration lengths in quarters for complexity
                q_lengths = [
                    4.0 if d == '1' else 2.0 if d == '2' else 1.0 if d == '4' else 0.5 if d == '8' else 0.25 if d == '16' else 0.125
                    for d in durations
                ]
                mean_d = statistics.mean(q_lengths)
                std_d = statistics.pstdev(q_lengths)
                features.rhythmic_complexity = 0.0 if mean_d == 0 else std_d / mean_d
            else:
                features.rhythmic_complexity = 0.0

            # Melodic range
            features.melodic_range = float(max(pitches) - min(pitches)) if len(pitches) >= 2 else 0.0

            # Note density per measure (approx via number of barlines)
            try:
                measures = max(1, len(list(score.parts[0].getElementsByClass('Measure')))) if getattr(score, 'parts', None) else max(1, len(list(score.getElementsByClass('Measure'))))
            except Exception:
                measures = 1
            features.note_density = len(pitches) / measures if measures > 0 else float(len(pitches))

            features.average_loudness = 0.0
            features.loudness_variance = 0.0
            features.tempo_estimate = 0.0
            features.dynamic_markings = []

            # Structural features: passages by measure, melodic contour, repetition patterns
            structural = self._compute_structural_features(score)
            features.structural_features = structural

            features.extraction_time = time.time() - start_time
            features.feature_count = len(features.get_feature_vector())
            return features

        except Exception as e:
            # Even if parsing fails, try to extract key signature from file
            key_signature = self._extract_key_signature_from_file(file_path)
            return MusicFeatures(
                file_path=file_path,
                file_id=file_id,
                key_signature=key_signature,
                processing_errors=[str(e)],
                extraction_time=time.time() - start_time,
            )

    def _extract_metadata(self, file_path: str) -> Dict[str, str]:
        """Extract metadata (composer, title) from Humdrum file."""
        metadata = {}
        fields = ['COM', 'OTL', 'CDT', 'CNT', 'ACO', 'title1', 'title2']
        
        # Try multiple encodings
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        content = None
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                    break
            except (UnicodeDecodeError, IOError):
                continue
        
        if content is None:
            return metadata
        
        # Extract metadata from lines starting with !!!
        for line in content.split('\n'):
            line = line.strip()
            if line.startswith('!!!'):
                for field in fields:
                    if line.startswith(f'!!!{field}:'):
                        # Extract value after the colon
                        value = line.split(':', 1)[1].strip() if ':' in line else ''
                        if value:
                            metadata[field] = value
                        break
        
        # If OTL is missing, try to construct title from title1 and title2
        if 'OTL' not in metadata or not metadata['OTL']:
            title_parts = []
            if 'title1' in metadata and metadata['title1']:
                title_parts.append(metadata['title1'])
            if 'title2' in metadata and metadata['title2']:
                title_parts.append(metadata['title2'])
            if title_parts:
                metadata['OTL'] = ': '.join(title_parts)
        
        return metadata

    def _extract_key_signature_from_file(self, file_path: str) -> str:
        """Extract key signature from Kern file.
        
        The *k[...] marker contains sharps/flats list, but the actual key is specified
        in a following line as *[key]: (e.g., *B-:, *C:, *E-:, *a:, *d:).
        The key marker comes 1-2 lines after the *k[...] line.
        
        Returns the key signature name (e.g., 'B-', 'C', 'E-', 'a', 'd').
        """
        # Try multiple encodings
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        lines = None
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    lines = f.readlines()
                    break
            except (UnicodeDecodeError, IOError):
                continue
        
        if lines is None:
            return 'C'  # Default to C major if file can't be read
        
        # Find *k[...] marker and look for key signature in following lines
        for i, line in enumerate(lines):
            stripped_line = line.strip()
            # Look for *k[...] pattern (but not *kern)
            if stripped_line.startswith('*k[') or (stripped_line.startswith('*k') and not stripped_line.startswith('*kern')):
                # Check the next 2 lines (1-2 lines after *k[...]) for the key signature marker
                for j in range(i + 1, min(i + 3, len(lines))):
                    next_line = lines[j].strip()
                    # Look for key signature marker like *B-:, *C:, *E-:, *a:, *d:
                    # Format: *[key]: where key can be like "B-", "C", "E-", "a", "d"
                    if next_line.startswith('*') and next_line.endswith(':'):
                        # Extract key name (everything between * and :)
                        key_name = next_line[1:-1]
                        # Skip time signatures like *M4/4, *M3/4, etc. and other non-key markers
                        if key_name and not key_name.startswith('M') and not key_name.startswith('clef'):
                            # Return the key signature name
                            return key_name
        
        # Default to C major if no key signature found
        return 'C'

    def _compute_structural_features(self, score) -> StructuralFeatures:
        """Compute passages, melodic contour, and repetition patterns using music21."""
        from music21 import meter
        passages: List[MusicalPassage] = []
        note_sequences: List[List[str]] = []
        duration_patterns: List[List[float]] = []

        # Use first part if available
        part = score.parts[0] if getattr(score, 'parts', None) else score
        measures = list(part.getElementsByClass('Measure'))

        # Build passages per measure
        for idx, m in enumerate(measures):
            m_notes = [n for n in m.flatten().notes if hasattr(n, 'pitch')]
            if not m_notes:
                continue
            notes_labels: List[str] = [n.pitch.nameWithOctave for n in m_notes]
            durations_q: List[float] = [float(n.quarterLength) for n in m_notes]
            pitches_midi: List[int] = [int(n.pitch.midi) for n in m_notes]
            intervals_semi: List[int] = [pitches_midi[i] - pitches_midi[i-1] for i in range(1, len(pitches_midi))]
            total_dur = sum(durations_q)
            passage = MusicalPassage(
                notes=notes_labels,
                durations=durations_q,
                pitches=pitches_midi,
                intervals=intervals_semi,
                total_duration=total_dur,
                passage_id=f"m{idx+1}",
                measure_position=idx + 1,
            )
            passages.append(passage)
            note_sequences.append(notes_labels)
            duration_patterns.append(durations_q)

        # Melodic contour over entire part: +1, 0, -1
        flat_notes = [n for n in part.flatten().notes if hasattr(n, 'pitch')]
        contour: List[int] = []
        for i in range(1, len(flat_notes)):
            a = flat_notes[i-1].pitch.midi
            b = flat_notes[i].pitch.midi
            contour.append(1 if b > a else (-1 if b < a else 0))

        # Repetition patterns: count identical measure-level interval signatures
        rep_counts: Dict[str, int] = {}
        for p in passages:
            sig = p.get_signature()
            rep_counts[sig] = rep_counts.get(sig, 0) + 1

        # Time signature if present
        ts = next(score.recurse().getElementsByClass(meter.TimeSignature), None)
        ts_str = ts.ratioString if ts is not None else '4/4'

        return StructuralFeatures(
            key_signature=str(score.analyze('key').name) if hasattr(score, 'analyze') else 'C',
            time_signature=ts_str,
            passages=passages,
            note_sequences=note_sequences,
            duration_patterns=duration_patterns,
            melodic_contour=contour,
            harmonic_progression=[],
            phrase_boundaries=[p.measure_position for p in passages],
            repetition_patterns=rep_counts,
        )


