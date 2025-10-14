"""
Feature normalization utilities with multiple normalization methods.
"""

import statistics
from typing import List, Dict, Any, Optional
from ..core.data_models import MusicFeatures


class FeatureNormalizer:
    """Advanced feature normalization with multiple methods."""
    
    def __init__(self, method: str = "z_score"):
        self.method = method
        self.normalization_params: Dict[str, Dict[str, float]] = {}
    
    def fit(self, features_list: List[MusicFeatures]) -> Dict[str, Dict[str, float]]:
        """Fit normalization parameters to the data."""
        if not features_list:
            return {}
        
        # Extract valid features
        valid_features = [f for f in features_list if not f.processing_errors]
        if not valid_features:
            return {}
        
        # Get feature vectors and names
        feature_vectors = [f.get_feature_vector() for f in valid_features]
        feature_names = valid_features[0].get_feature_names()
        
        # Calculate normalization parameters for each feature
        for i, feature_name in enumerate(feature_names):
            values = [vec[i] for vec in feature_vectors]
            
            self.normalization_params[feature_name] = {
                'mean': statistics.mean(values),
                'std': statistics.stdev(values) if len(values) > 1 else 0.0,
                'min': min(values),
                'max': max(values),
                'median': statistics.median(values),
                'q25': statistics.quantiles(values, n=4)[0] if len(values) > 1 else values[0],
                'q75': statistics.quantiles(values, n=4)[2] if len(values) > 1 else values[0]
            }
        
        return self.normalization_params
    
    def transform(self, features_list: List[MusicFeatures]) -> List[MusicFeatures]:
        """Apply normalization to features."""
        if not self.normalization_params:
            return features_list
        
        normalized_features = []
        
        for features in features_list:
            if features.processing_errors:
                normalized_features.append(features)
                continue
            
            # Create a copy to avoid modifying original
            normalized = MusicFeatures(
                file_path=features.file_path,
                file_id=features.file_id,
                composer=features.composer,
                title=features.title,
                key_signature=features.key_signature,
                time_signature=features.time_signature,
                extraction_time=features.extraction_time,
                feature_count=features.feature_count,
                processing_errors=features.processing_errors.copy()
            )
            
            # Normalize each feature
            feature_vector = features.get_feature_vector()
            feature_names = features.get_feature_names()
            
            for i, name in enumerate(feature_names):
                if name in self.normalization_params:
                    normalized_value = self._normalize_value(
                        feature_vector[i], 
                        self.normalization_params[name]
                    )
                    setattr(normalized, name, normalized_value)
                else:
                    setattr(normalized, name, feature_vector[i])
            
            # Copy other attributes
            normalized.dynamic_markings = features.dynamic_markings.copy()
            normalized.note_durations = features.note_durations.copy()
            normalized.pitch_classes = features.pitch_classes.copy()
            normalized.intervals = features.intervals.copy()
            normalized.harmonic_features = features.harmonic_features.copy()
            normalized.formal_features = features.formal_features.copy()
            normalized.texture_features = features.texture_features.copy()
            
            normalized_features.append(normalized)
        
        return normalized_features
    
    def _normalize_value(self, value: float, params: Dict[str, float]) -> float:
        """Normalize a single value using the specified method."""
        if self.method == "z_score":
            return (value - params['mean']) / max(params['std'], 0.001)
        
        elif self.method == "min_max":
            return (value - params['min']) / max(params['max'] - params['min'], 0.001)
        
        elif self.method == "robust":
            # Robust scaling using median and IQR
            iqr = params['q75'] - params['q25']
            return (value - params['median']) / max(iqr, 0.001)
        
        elif self.method == "unit_vector":
            # L2 normalization (would need all values at once)
            return value  # Placeholder
        
        else:
            return value
    
    def inverse_transform(self, normalized_features: List[MusicFeatures]) -> List[MusicFeatures]:
        """Inverse transform normalized features back to original scale."""
        if not self.normalization_params:
            return normalized_features
        
        original_features = []
        
        for features in normalized_features:
            if features.processing_errors:
                original_features.append(features)
                continue
            
            # Create a copy
            original = MusicFeatures(
                file_path=features.file_path,
                file_id=features.file_id,
                composer=features.composer,
                title=features.title,
                key_signature=features.key_signature,
                time_signature=features.time_signature,
                extraction_time=features.extraction_time,
                feature_count=features.feature_count,
                processing_errors=features.processing_errors.copy()
            )
            
            # Inverse normalize each feature
            feature_vector = features.get_feature_vector()
            feature_names = features.get_feature_names()
            
            for i, name in enumerate(feature_names):
                if name in self.normalization_params:
                    original_value = self._inverse_normalize_value(
                        feature_vector[i], 
                        self.normalization_params[name]
                    )
                    setattr(original, name, original_value)
                else:
                    setattr(original, name, feature_vector[i])
            
            # Copy other attributes
            original.dynamic_markings = features.dynamic_markings.copy()
            original.note_durations = features.note_durations.copy()
            original.pitch_classes = features.pitch_classes.copy()
            original.intervals = features.intervals.copy()
            original.harmonic_features = features.harmonic_features.copy()
            original.formal_features = features.formal_features.copy()
            original.texture_features = features.texture_features.copy()
            
            original_features.append(original)
        
        return original_features
    
    def _inverse_normalize_value(self, normalized_value: float, params: Dict[str, float]) -> float:
        """Inverse normalize a single value."""
        if self.method == "z_score":
            return normalized_value * params['std'] + params['mean']
        
        elif self.method == "min_max":
            return normalized_value * (params['max'] - params['min']) + params['min']
        
        elif self.method == "robust":
            iqr = params['q75'] - params['q25']
            return normalized_value * iqr + params['median']
        
        else:
            return normalized_value
    
    def get_normalization_info(self) -> Dict[str, Any]:
        """Get information about the normalization parameters."""
        return {
            'method': self.method,
            'parameters': self.normalization_params,
            'feature_count': len(self.normalization_params)
        }
