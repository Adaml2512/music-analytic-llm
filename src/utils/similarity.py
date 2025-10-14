"""
Similarity calculation utilities with multiple similarity metrics.
"""

import math
from typing import List, Tuple, Dict, Any
from ..core.data_models import MusicFeatures


class SimilarityCalculator:
    """Advanced similarity calculation with multiple metrics."""
    
    def __init__(self, method: str = "cosine"):
        self.method = method
    
    def calculate_similarity(self, features1: MusicFeatures, features2: MusicFeatures) -> float:
        """Calculate similarity between two music features."""
        if features1.processing_errors or features2.processing_errors:
            return 0.0
        
        vec1 = features1.get_feature_vector()
        vec2 = features2.get_feature_vector()
        
        if len(vec1) != len(vec2):
            return 0.0
        
        if self.method == "cosine":
            return self._cosine_similarity(vec1, vec2)
        elif self.method == "euclidean":
            return self._euclidean_similarity(vec1, vec2)
        elif self.method == "manhattan":
            return self._manhattan_similarity(vec1, vec2)
        elif self.method == "pearson":
            return self._pearson_similarity(vec1, vec2)
        elif self.method == "weighted":
            return self._weighted_similarity(vec1, vec2)
        else:
            return self._cosine_similarity(vec1, vec2)
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity."""
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _euclidean_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate Euclidean distance similarity (1 - normalized distance)."""
        distance = math.sqrt(sum((a - b) ** 2 for a, b in zip(vec1, vec2)))
        max_distance = math.sqrt(len(vec1))  # Maximum possible distance
        return 1.0 - (distance / max_distance)
    
    def _manhattan_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate Manhattan distance similarity."""
        distance = sum(abs(a - b) for a, b in zip(vec1, vec2))
        max_distance = sum(abs(a) + abs(b) for a, b in zip(vec1, vec2))
        return 1.0 - (distance / max_distance) if max_distance > 0 else 0.0
    
    def _pearson_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate Pearson correlation coefficient."""
        if len(vec1) < 2:
            return 0.0
        
        mean1 = sum(vec1) / len(vec1)
        mean2 = sum(vec2) / len(vec2)
        
        numerator = sum((a - mean1) * (b - mean2) for a, b in zip(vec1, vec2))
        denominator1 = sum((a - mean1) ** 2 for a in vec1)
        denominator2 = sum((b - mean2) ** 2 for b in vec2)
        
        if denominator1 == 0 or denominator2 == 0:
            return 0.0
        
        return numerator / math.sqrt(denominator1 * denominator2)
    
    def _weighted_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate weighted similarity with different weights for different features."""
        # Define weights for different features (tempo, loudness, etc.)
        weights = [0.3, 0.3, 0.1, 0.1, 0.1, 0.1]  # Adjust based on importance
        
        if len(vec1) != len(weights):
            weights = [1.0] * len(vec1)
        
        weighted_similarities = []
        for i, (a, b) in enumerate(zip(vec1, vec2)):
            if a == 0 and b == 0:
                similarity = 1.0
            elif a == 0 or b == 0:
                similarity = 0.0
            else:
                similarity = 1.0 - abs(a - b) / max(abs(a), abs(b))
            
            weighted_similarities.append(similarity * weights[i])
        
        return sum(weighted_similarities) / sum(weights)
    
    def find_similar_pieces(self, target_features: MusicFeatures, 
                          candidate_features: List[MusicFeatures], 
                          top_k: int = 5) -> List[Tuple[MusicFeatures, float]]:
        """Find the most similar pieces to a target."""
        similarities = []
        
        for features in candidate_features:
            if features.file_path == target_features.file_path:
                continue
            
            similarity = self.calculate_similarity(target_features, features)
            similarities.append((features, similarity))
        
        # Sort by similarity (descending)
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def calculate_similarity_matrix(self, features_list: List[MusicFeatures]) -> List[List[float]]:
        """Calculate similarity matrix for all pairs of features."""
        n = len(features_list)
        matrix = [[0.0 for _ in range(n)] for _ in range(n)]
        
        for i in range(n):
            for j in range(i, n):
                if i == j:
                    matrix[i][j] = 1.0
                else:
                    similarity = self.calculate_similarity(features_list[i], features_list[j])
                    matrix[i][j] = similarity
                    matrix[j][i] = similarity
        
        return matrix
    
    def get_similarity_statistics(self, features_list: List[MusicFeatures]) -> Dict[str, Any]:
        """Get statistics about similarities in the dataset."""
        if len(features_list) < 2:
            return {}
        
        similarities = []
        for i in range(len(features_list)):
            for j in range(i + 1, len(features_list)):
                similarity = self.calculate_similarity(features_list[i], features_list[j])
                similarities.append(similarity)
        
        if not similarities:
            return {}
        
        return {
            'mean_similarity': sum(similarities) / len(similarities),
            'max_similarity': max(similarities),
            'min_similarity': min(similarities),
            'similarity_variance': sum((s - sum(similarities) / len(similarities)) ** 2 for s in similarities) / len(similarities),
            'total_pairs': len(similarities)
        }
