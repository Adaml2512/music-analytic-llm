# ScoreSense - Comprehensive Similarity Analysis

## 🎵 Overview

The ScoreSense music analysis system now includes comprehensive similarity analysis capabilities that can compare melodies using multiple metrics and extract specific segments for detailed comparison. This system is designed to find similar melodies based on thematic elements, tempo, loudness, and structural features.

## 🏗️ Architecture

The similarity system is built with modular components:

```
src/core/
├── segment_extractor.py          # Extract and analyze melody segments
├── alignment_similarity.py        # Sequence alignment-based similarity
├── spatial_similarity.py          # Spatial distance calculations
├── comprehensive_similarity.py     # Combined similarity analyzer
└── analyzer.py                    # Enhanced main analyzer
```

## 🚀 Key Features

### 1. Segment Extraction
- **Partial Melody Analysis**: Extract specific segments (e.g., notes 5-20)
- **Theme Segmentation**: Automatic extraction of thematic segments
- **Overlapping Segments**: Extract overlapping segments for comprehensive analysis
- **Segment Features**: Calculate features for individual segments

### 2. Alignment-Based Similarity
- **Sequence Alignment**: Use dynamic programming for melodic alignment
- **Pitch Similarity**: Compare pitch sequences with gap penalties
- **Rhythm Alignment**: Dynamic time warping for rhythm comparison
- **Structural Similarity**: Interval pattern analysis
- **Edit Distance**: Calculate alignment edit distance

### 3. Spatial Distance Calculations
- **Multi-Metric Similarity**: Combine tempo, loudness, rhythm, melody, structure
- **Weighted Analysis**: Customizable weights for different features
- **Distance Metrics**: Euclidean, Manhattan, and cosine similarity
- **Normalized Comparisons**: Consistent scaling across features

### 4. Comprehensive Analysis
- **Multiple Analysis Types**: Spatial, alignment, segment, comprehensive
- **Confidence Scoring**: Reliability assessment for results
- **Detailed Breakdowns**: Granular similarity metrics
- **Flexible Configuration**: Customizable analysis parameters

## 📊 Similarity Metrics

### Tempo Similarity
- **Relative Tempo**: Compare tempo ratios between pieces
- **Tempo Estimation**: Multi-factor tempo analysis
- **Range Validation**: Ensure realistic tempo ranges (60-200 BPM)

### Loudness Similarity
- **Dynamic Markings**: Italian terms (pp, p, mp, mf, f, ff, fff)
- **Pitch-Based Loudness**: Higher pitches suggest louder dynamics
- **Variance Analysis**: Loudness variability comparison

### Rhythm Similarity
- **Note Density**: Notes per measure comparison
- **Rhythmic Complexity**: Duration variance analysis
- **Pattern Alignment**: Dynamic time warping for rhythm patterns
- **Duration Normalization**: Consistent rhythm comparison

### Melodic Similarity
- **Pitch Class Analysis**: Chromatic pitch class comparison
- **Interval Analysis**: Melodic interval pattern comparison
- **Range Comparison**: Melodic span analysis
- **Contour Analysis**: Melodic shape comparison

### Structural Similarity
- **Key Signature**: Tonality comparison
- **Time Signature**: Meter comparison
- **Form Analysis**: Basic structural pattern recognition

## 🔧 Usage Examples

### Basic Similarity Analysis

```python
from src.core.comprehensive_similarity import ComprehensiveSimilarityAnalyzer

# Initialize analyzer
analyzer = ComprehensiveSimilarityAnalyzer()

# Analyze similarity between two files
result = analyzer.analyze_similarity("file1.thm", "file2.thm", "comprehensive")

print(f"Overall Similarity: {result.overall_similarity:.3f}")
print(f"Confidence: {result.confidence_score:.3f}")
```

### Segment Extraction

```python
from src.core.segment_extractor import SegmentExtractor

# Initialize extractor
extractor = SegmentExtractor()

# Extract specific segment (notes 5-20)
segment = extractor.extract_segment("file.thm", 5, 20)

# Extract theme segments
segments = extractor.extract_theme_segments("file.thm", segment_length=8)
```

### Enhanced Analyzer

```python
from src.core.analyzer import MusicAnalyzer

# Initialize analyzer
analyzer = MusicAnalyzer("Themes/a")

# Analyze files
features = analyzer.analyze_all_files()

# Find similar pieces
similar_pieces = analyzer.find_similar_pieces("a1.thm", top_k=5)

# Compare two pieces
comparison = analyzer.compare_pieces("a1.thm", "a2.thm")

# Compare segments
segment_comparison = analyzer.compare_segments(
    "a1.thm", "a2.thm", 5, 20, 5, 20
)
```

## 📈 Analysis Types

### 1. Spatial Analysis
- **Focus**: Feature-based similarity using spatial distance
- **Metrics**: Tempo, loudness, rhythm, melody, structure
- **Use Case**: General similarity assessment
- **Speed**: Fast, suitable for large datasets

### 2. Alignment Analysis
- **Focus**: Sequence alignment-based similarity
- **Metrics**: Pitch sequences, rhythm patterns, intervals
- **Use Case**: Detailed melodic comparison
- **Speed**: Moderate, more computationally intensive

### 3. Segment Analysis
- **Focus**: Segment-based similarity comparison
- **Metrics**: Segment features, overlapping analysis
- **Use Case**: Thematic similarity, partial matches
- **Speed**: Moderate, depends on segment count

### 4. Comprehensive Analysis
- **Focus**: Combined approach
- **Metrics**: Combines spatial, alignment, and segment analysis
- **Use Case**: Most accurate similarity assessment
- **Speed**: Slower, most computationally intensive

## 🎯 Similarity Results

### ComprehensiveSimilarityResult
```python
@dataclass
class ComprehensiveSimilarityResult:
    overall_similarity: float           # Overall similarity score (0-1)
    spatial_similarity: SpatialSimilarityResult
    alignment_similarity: Optional[AlignmentResult]
    segment_similarity: Optional[float]
    similarity_breakdown: Dict[str, float]  # Detailed metrics
    analysis_method: str               # Analysis type used
    confidence_score: float            # Reliability score (0-1)
```

### Key Metrics
- **overall_similarity**: Combined similarity score
- **spatial_similarity**: Feature-based similarity
- **alignment_similarity**: Sequence alignment results
- **segment_similarity**: Segment-based similarity
- **confidence_score**: Analysis reliability

## 🔍 Advanced Features

### Custom Weights
```python
# Tempo-focused analysis
tempo_analyzer = ComprehensiveSimilarityAnalyzer(
    spatial_weights={
        'tempo': 0.5,      # Emphasize tempo
        'loudness': 0.1,
        'rhythm': 0.2,
        'melody': 0.1,
        'structure': 0.1
    }
)

# Melody-focused analysis
melody_analyzer = ComprehensiveSimilarityAnalyzer(
    spatial_weights={
        'tempo': 0.1,
        'loudness': 0.1,
        'rhythm': 0.2,
        'melody': 0.5,     # Emphasize melody
        'structure': 0.1
    }
)
```

### Segment Comparison
```python
# Compare specific segments
result = analyzer.compare_segments(
    "file1.thm", "file2.thm",
    start_note1=5, end_note1=20,
    start_note2=5, end_note2=20
)
```

### Similarity Matrix Export
```python
# Export similarity matrix for all pairs
analyzer.export_similarity_matrix("similarity_matrix.json", "spatial")
```

## 📊 Performance Considerations

### Computational Complexity
- **Spatial Analysis**: O(n) - Fast for large datasets
- **Alignment Analysis**: O(m×n) - Moderate for sequence length
- **Segment Analysis**: O(s×m×n) - Depends on segment count
- **Comprehensive Analysis**: O(m×n + s×m×n) - Most intensive

### Optimization Strategies
- **Batch Processing**: Process multiple files efficiently
- **Parallel Processing**: Use multiple workers for large datasets
- **Caching**: Cache feature extraction results
- **Selective Analysis**: Choose appropriate analysis type

## 🎵 Musical Interpretation

### Similarity Score Ranges
- **0.9-1.0**: Very similar (nearly identical)
- **0.7-0.9**: Similar (clear thematic relationship)
- **0.5-0.7**: Moderately similar (some shared elements)
- **0.3-0.5**: Somewhat similar (loose connection)
- **0.0-0.3**: Not similar (different characteristics)

### Confidence Scores
- **0.9-1.0**: High confidence (reliable analysis)
- **0.7-0.9**: Good confidence (generally reliable)
- **0.5-0.7**: Moderate confidence (some uncertainty)
- **0.3-0.5**: Low confidence (significant uncertainty)
- **0.0-0.3**: Very low confidence (unreliable analysis)

## 🔮 Future Extensions

### Planned Features
- **Harmonic Similarity**: Chord progression analysis
- **Formal Similarity**: Large-scale structure comparison
- **Texture Similarity**: Polyphonic texture analysis
- **Style Similarity**: Composer/style classification
- **Temporal Similarity**: Time-based pattern analysis

### Integration Opportunities
- **Machine Learning**: Use similarity features for ML training
- **Recommendation Systems**: Music recommendation based on similarity
- **Music Information Retrieval**: Query by similarity
- **Musicological Research**: Automated similarity analysis

## 📝 Example Output

### Similarity Analysis Result
```json
{
  "overall_similarity": 0.756,
  "confidence_score": 0.892,
  "analysis_method": "comprehensive",
  "similarity_breakdown": {
    "spatial_similarity": 0.723,
    "tempo_similarity": 0.845,
    "loudness_similarity": 0.678,
    "rhythm_similarity": 0.689,
    "melodic_similarity": 0.812,
    "structural_similarity": 0.634,
    "alignment_similarity": 0.789,
    "segment_similarity": 0.723
  }
}
```

### Similar Pieces Ranking
```json
[
  {
    "rank": 1,
    "file_id": "a2.thm",
    "composer": "Bach, J.S.",
    "title": "Brandenburg Concerto",
    "overall_similarity": 0.856,
    "confidence": 0.923
  },
  {
    "rank": 2,
    "file_id": "a3.thm", 
    "composer": "Mozart, W.A.",
    "title": "Symphony No. 40",
    "overall_similarity": 0.734,
    "confidence": 0.867
  }
]
```

## 🎉 Conclusion

The ScoreSense comprehensive similarity analysis system provides powerful tools for comparing melodies using multiple metrics and approaches. The modular architecture allows for flexible analysis types, from fast spatial comparisons to detailed alignment analysis. The system is designed to scale efficiently and support future extensions for advanced music analysis and machine learning applications.

---

**ScoreSense**: Making music similarity analysis more accurate, efficient, and comprehensive for research and applications.
