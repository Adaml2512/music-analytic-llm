"""
Feature extraction registry and extensible feature extraction system.
"""

import time
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from .data_models import MusicFeatures, FeatureType


@dataclass
class FeatureExtractor:
    """Base class for feature extractors."""
    name: str
    feature_type: FeatureType
    extractor_func: Callable[[List[str]], Any]
    enabled: bool = True
    
    def extract(self, music_lines: List[str]) -> Any:
        """Extract features from music lines."""
        if not self.enabled:
            return None
        return self.extractor_func(music_lines)


class FeatureRegistry:
    """Registry for managing feature extractors."""
    
    def __init__(self):
        self.extractors: Dict[str, FeatureExtractor] = {}
        self._register_default_extractors()
    
    def _register_default_extractors(self):
        """Register default feature extractors."""
        # Tempo extractors
        self.register('tempo_estimate', FeatureType.TEMPO, self._extract_tempo)
        self.register('tempo_variance', FeatureType.TEMPO, self._extract_tempo_variance)
        
        # Loudness extractors
        self.register('average_loudness', FeatureType.LOUDNESS, self._extract_average_loudness)
        self.register('loudness_variance', FeatureType.LOUDNESS, self._extract_loudness_variance)
        self.register('dynamic_markings', FeatureType.DYNAMICS, self._extract_dynamic_markings)
        
        # Rhythm extractors
        self.register('note_density', FeatureType.RHYTHM, self._extract_note_density)
        self.register('rhythmic_complexity', FeatureType.RHYTHM, self._extract_rhythmic_complexity)
        self.register('note_durations', FeatureType.RHYTHM, self._extract_note_durations)
        
        # Melody extractors
        self.register('melodic_range', FeatureType.MELODY, self._extract_melodic_range)
        self.register('pitch_classes', FeatureType.MELODY, self._extract_pitch_classes)
        self.register('intervals', FeatureType.MELODY, self._extract_intervals)
        self.register('melodic_contour', FeatureType.MELODY, self._extract_melodic_contour)
    
    def register(self, name: str, feature_type: FeatureType, extractor_func: Callable, enabled: bool = True):
        """Register a new feature extractor."""
        self.extractors[name] = FeatureExtractor(
            name=name,
            feature_type=feature_type,
            extractor_func=extractor_func,
            enabled=enabled
        )
    
    def get_extractors_by_type(self, feature_type: FeatureType) -> List[FeatureExtractor]:
        """Get all extractors of a specific type."""
        return [ext for ext in self.extractors.values() if ext.feature_type == feature_type]
    
    def get_enabled_extractors(self) -> List[FeatureExtractor]:
        """Get all enabled extractors."""
        return [ext for ext in self.extractors.values() if ext.enabled]
    
    def extract_all_features(self, music_lines: List[str]) -> Dict[str, Any]:
        """Extract all enabled features."""
        features = {}
        for name, extractor in self.extractors.items():
            if extractor.enabled:
                try:
                    features[name] = extractor.extract(music_lines)
                except Exception as e:
                    features[name] = None
                    print(f"Error extracting {name}: {e}")
        return features
    
    # Default extractor implementations
    def _extract_tempo(self, music_lines: List[str]) -> float:
        """Extract tempo estimate."""
        # Implementation would go here
        return 120.0
    
    def _extract_tempo_variance(self, music_lines: List[str]) -> float:
        """Extract tempo variance."""
        return 0.0
    
    def _extract_average_loudness(self, music_lines: List[str]) -> float:
        """Extract average loudness."""
        return 4.0
    
    def _extract_loudness_variance(self, music_lines: List[str]) -> float:
        """Extract loudness variance."""
        return 1.0
    
    def _extract_dynamic_markings(self, music_lines: List[str]) -> List[str]:
        """Extract dynamic markings."""
        return []
    
    def _extract_note_density(self, music_lines: List[str]) -> float:
        """Extract note density."""
        return 0.0
    
    def _extract_rhythmic_complexity(self, music_lines: List[str]) -> float:
        """Extract rhythmic complexity."""
        return 0.0
    
    def _extract_note_durations(self, music_lines: List[str]) -> List[str]:
        """Extract note durations."""
        return []
    
    def _extract_melodic_range(self, music_lines: List[str]) -> float:
        """Extract melodic range."""
        return 0.0
    
    def _extract_pitch_classes(self, music_lines: List[str]) -> List[str]:
        """Extract pitch classes."""
        return []
    
    def _extract_intervals(self, music_lines: List[str]) -> List[int]:
        """Extract intervals."""
        return []
    
    def _extract_melodic_contour(self, music_lines: List[str]) -> List[str]:
        """Extract melodic contour."""
        return []


class AdvancedFeatureExtractor:
    """Advanced feature extraction with caching and optimization."""
    
    def __init__(self, registry: Optional[FeatureRegistry] = None):
        self.registry = registry or FeatureRegistry()
        self.cache: Dict[str, Any] = {}
        self.extraction_times: Dict[str, float] = {}
    
    def extract_features(self, music_lines: List[str], cache_key: Optional[str] = None) -> Dict[str, Any]:
        """Extract features with caching."""
        if cache_key and cache_key in self.cache:
            return self.cache[cache_key]
        
        start_time = time.time()
        features = self.registry.extract_all_features(music_lines)
        extraction_time = time.time() - start_time
        
        self.extraction_times[cache_key or 'default'] = extraction_time
        
        if cache_key:
            self.cache[cache_key] = features
        
        return features
    
    def get_extraction_stats(self) -> Dict[str, Any]:
        """Get extraction statistics."""
        return {
            'cache_size': len(self.cache),
            'extraction_times': self.extraction_times,
            'average_extraction_time': sum(self.extraction_times.values()) / len(self.extraction_times) if self.extraction_times else 0
        }
    
    def clear_cache(self):
        """Clear the feature cache."""
        self.cache.clear()
        self.extraction_times.clear()
