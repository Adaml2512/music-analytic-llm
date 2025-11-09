"""
Core modules for music analysis.
"""

from .parser import KernParser
from .feature_extractor import FeatureExtractor
from .analyzer import MusicAnalyzer
from .data_models import MusicFeatures, AnalysisConfig, FeatureType
from .similarity_music21 import compare_files as compare_files_music21

__all__ = ['KernParser', 'FeatureExtractor', 'MusicAnalyzer', 'MusicFeatures', 'AnalysisConfig', 'FeatureType', 'compare_files_music21']
