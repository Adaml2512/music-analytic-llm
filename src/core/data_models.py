"""
Data models and type definitions for the music analysis system.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union
from enum import Enum
import json


class FeatureType(Enum):
    """Types of musical features that can be extracted."""
    TEMPO = "tempo"
    LOUDNESS = "loudness"
    RHYTHM = "rhythm"
    MELODY = "melody"
    HARMONY = "harmony"
    FORM = "form"
    TEXTURE = "texture"
    DYNAMICS = "dynamics"


@dataclass
class AnalysisConfig:
    """Configuration for music analysis."""
    # Processing options
    batch_size: int = 100
    max_workers: int = 4
    encoding_fallback: List[str] = field(default_factory=lambda: ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1'])
    # Integrations
    use_music21: bool = False
    
    # Feature extraction options
    extract_tempo: bool = True
    extract_loudness: bool = True
    extract_rhythm: bool = True
    extract_melody: bool = True
    extract_harmony: bool = False
    extract_form: bool = False
    extract_texture: bool = False
    
    # Normalization options
    normalize_features: bool = True
    normalization_method: str = "z_score"  # z_score, min_max, robust
    
    # Output options
    save_intermediate: bool = False
    output_format: str = "json"  # json, csv, parquet
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return {
            'batch_size': self.batch_size,
            'max_workers': self.max_workers,
            'encoding_fallback': self.encoding_fallback,
            'use_music21': self.use_music21,
            'extract_tempo': self.extract_tempo,
            'extract_loudness': self.extract_loudness,
            'extract_rhythm': self.extract_rhythm,
            'extract_melody': self.extract_melody,
            'extract_harmony': self.extract_harmony,
            'extract_form': self.extract_form,
            'extract_texture': self.extract_texture,
            'normalize_features': self.normalize_features,
            'normalization_method': self.normalization_method,
            'save_intermediate': self.save_intermediate,
            'output_format': self.output_format
        }
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'AnalysisConfig':
        """Create config from dictionary."""
        return cls(**config_dict)


@dataclass
class MusicalPassage:
    """Represents a musical passage (sequence of notes)."""
    notes: List[str]  # Note names (e.g., ['c4', 'd4', 'e4'])
    durations: List[float]  # Corresponding durations
    pitches: List[int]  # MIDI pitch numbers
    intervals: List[int]  # Melodic intervals between consecutive notes
    total_duration: float  # Total duration of the passage
    passage_id: str  # Unique identifier
    measure_position: int  # Which measure this passage starts in
    
    def get_signature(self) -> str:
        """Get a signature for this passage for comparison."""
        # Create a signature based on note sequence and rhythm pattern
        note_pattern = "".join([note.split()[0] for note in self.notes])
        rhythm_pattern = "".join([str(int(d * 4)) for d in self.durations])  # Convert to quarter note units
        return f"{note_pattern}|{rhythm_pattern}"
    
    def get_interval_pattern(self) -> List[int]:
        """Get the interval pattern of this passage."""
        return self.intervals.copy()
    
    def get_rhythm_pattern(self) -> List[float]:
        """Get the rhythm pattern of this passage."""
        return self.durations.copy()


@dataclass
class StructuralFeatures:
    """Container for structural analysis features."""
    key_signature: str
    time_signature: str
    passages: List[MusicalPassage]  # Extracted passages
    note_sequences: List[List[str]]  # All note sequences of different lengths
    duration_patterns: List[List[float]]  # Corresponding duration patterns
    melodic_contour: List[int]  # Overall melodic contour
    harmonic_progression: List[str]  # Chord progressions (if detectable)
    phrase_boundaries: List[int]  # Positions where phrases end
    repetition_patterns: Dict[str, int]  # Repeated passages and their frequency


@dataclass
class MusicFeatures:
    """Container for extracted music features."""
    # File identification
    file_path: str
    file_id: str
    
    # Metadata
    composer: str = "Unknown"
    title: str = "Unknown"
    key_signature: str = "C"
    time_signature: str = "4/4"
    
    # Basic features
    tempo_estimate: float = 120.0
    average_loudness: float = 4.0
    loudness_variance: float = 0.0
    
    # Structural features
    note_density: float = 0.0
    melodic_range: float = 0.0
    rhythmic_complexity: float = 0.0
    
    # Detailed features
    dynamic_markings: List[str] = field(default_factory=list)
    note_durations: List[str] = field(default_factory=list)
    pitch_classes: List[str] = field(default_factory=list)
    intervals: List[int] = field(default_factory=list)
    
    # Structural features
    structural_features: Optional[StructuralFeatures] = None
    
    # Extended features (for future use)
    harmonic_features: Dict[str, Any] = field(default_factory=dict)
    formal_features: Dict[str, Any] = field(default_factory=dict)
    texture_features: Dict[str, Any] = field(default_factory=dict)
    
    # Analysis metadata
    extraction_time: float = 0.0
    feature_count: int = 0
    processing_errors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'file_path': self.file_path,
            'file_id': self.file_id,
            'composer': self.composer,
            'title': self.title,
            'key_signature': self.key_signature,
            'time_signature': self.time_signature,
            'tempo_estimate': self.tempo_estimate,
            'average_loudness': self.average_loudness,
            'loudness_variance': self.loudness_variance,
            'note_density': self.note_density,
            'melodic_range': self.melodic_range,
            'rhythmic_complexity': self.rhythmic_complexity,
            'dynamic_markings': self.dynamic_markings,
            'note_durations': self.note_durations,
            'pitch_classes': self.pitch_classes,
            'intervals': self.intervals,
            'harmonic_features': self.harmonic_features,
            'formal_features': self.formal_features,
            'texture_features': self.texture_features,
            'extraction_time': self.extraction_time,
            'feature_count': self.feature_count,
            'processing_errors': self.processing_errors
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MusicFeatures':
        """Create from dictionary."""
        return cls(**data)
    
    def get_feature_vector(self) -> List[float]:
        """Get numerical feature vector for ML training."""
        vector = [
            self.note_density,
            self.melodic_range,
            self.rhythmic_complexity
        ]
        
        # Add structural features if available
        if self.structural_features:
            # Add passage count
            vector.append(len(self.structural_features.passages))
            
            # Add melodic contour complexity
            if self.structural_features.melodic_contour:
                contour_variance = self._calculate_variance(self.structural_features.melodic_contour)
                vector.append(contour_variance)
            else:
                vector.append(0.0)
            
            # Add repetition ratio
            total_passages = len(self.structural_features.passages)
            unique_passages = len(self.structural_features.repetition_patterns)
            repetition_ratio = unique_passages / max(total_passages, 1)
            vector.append(repetition_ratio)
        else:
            vector.extend([0.0, 0.0, 0.0])  # Default values
        
        return vector
    
    def _calculate_variance(self, values: List[int]) -> float:
        """Calculate variance of a list of values."""
        if len(values) < 2:
            return 0.0
        
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance
    
    def get_feature_names(self) -> List[str]:
        """Get feature names corresponding to feature vector."""
        return [
            'note_density',
            'melodic_range',
            'rhythmic_complexity',
            'passage_count',
            'melodic_contour_variance',
            'repetition_ratio'
        ]


@dataclass
class AnalysisResults:
    """Container for analysis results."""
    features: List[MusicFeatures]
    normalization_stats: Dict[str, Any]
    processing_stats: Dict[str, Any]
    config: AnalysisConfig
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'features': [f.to_dict() for f in self.features],
            'normalization_stats': self.normalization_stats,
            'processing_stats': self.processing_stats,
            'config': self.config.to_dict()
        }
    
    def save(self, filepath: str) -> None:
        """Save results to file."""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load(cls, filepath: str) -> 'AnalysisResults':
        """Load results from file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        features = [MusicFeatures.from_dict(f) for f in data['features']]
        config = AnalysisConfig.from_dict(data['config'])
        
        return cls(
            features=features,
            normalization_stats=data['normalization_stats'],
            processing_stats=data['processing_stats'],
            config=config
        )
