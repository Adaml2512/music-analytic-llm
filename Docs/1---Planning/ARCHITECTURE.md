# ScoreSense Architecture Documentation

## 🏗️ System Overview

ScoreSense is a modular, extensible music analysis system designed for efficient processing of large-scale music datasets and LLM training. The architecture emphasizes scalability, maintainability, and extensibility.

## 📁 Project Structure

```
music-analytic-llm/
├── src/                          # Core source code
│   ├── core/                     # Core analysis modules
│   │   ├── __init__.py
│   │   ├── data_models.py        # Data structures and types
│   │   ├── parser.py            # Kern format parser
│   │   ├── feature_extractor.py # Feature extraction registry
│   │   ├── analyzer.py           # Main analyzer
│   │   ├── structural_analyzer.py # Structural pattern analysis
│   │   ├── segment_extractor.py   # Melody segment extraction
│   │   ├── comprehensive_similarity.py # Orchestrates all similarity methods
│   │   ├── alignment_similarity.py   # Sequence alignment similarity
│   │   ├── spatial_similarity.py    # Spatial/metric-based similarity
│   │   ├── structural_similarity.py  # Structural pattern similarity
│   │   ├── music21_adapter.py       # music21 library integration
│   │   ├── similarity_music21.py    # music21-based similarity (web interface)
│   │   └── ai_explanation.py        # AI-generated explanations
│   └── utils/                    # Utility modules
│       ├── __init__.py
│       ├── normalization.py     # Feature normalization
│       ├── similarity.py        # Basic similarity calculation
│       └── export.py            # Export utilities
├── Themes/                       # Music data directory
├── main.py                      # Main entry point
├── web_interface.py            # Web interface for similarity search
├── requirements.txt            # Dependencies
├── setup.py                    # Package setup
├── README.md                   # Documentation
└── ARCHITECTURE.md             # This file
```

## 🔧 Core Components

### 1. Data Models (`src/core/data_models.py`)

**Purpose**: Defines data structures and type definitions for the entire system.

**Key Classes**:
- `MusicFeatures`: Container for extracted musical features
- `AnalysisConfig`: Configuration management for analysis parameters
- `AnalysisResults`: Container for complete analysis results
- `FeatureType`: Enum for different types of musical features

**Features**:
- Type-safe data structures
- Serialization support (to_dict/from_dict)
- Feature vector extraction for ML training
- Comprehensive metadata tracking

### 2. Kern Parser (`src/core/parser.py`)

**Purpose**: Robust parsing of Kern format music files with efficient processing.

**Key Features**:
- Multiple encoding fallback support
- Compiled regex patterns for performance
- Configurable feature extraction
- Error handling and recovery
- Efficient batch processing

**Performance Optimizations**:
- Pre-compiled regex patterns
- Batch metadata extraction
- Streaming file processing
- Memory-efficient data structures

### 3. Feature Extractor (`src/core/feature_extractor.py`)

**Purpose**: Extensible feature extraction system with registry pattern.

**Key Components**:
- `FeatureExtractor`: Base class for feature extractors
- `FeatureRegistry`: Registry for managing extractors
- `AdvancedFeatureExtractor`: Caching and optimization

**Extracted Features**:
- **Tempo**: BPM estimation, tempo variance
- **Loudness**: Average loudness, variance, dynamic markings
- **Rhythm**: Note density, complexity, duration patterns
- **Melody**: Range, pitch classes, intervals, contour
- **Structure**: Key signatures, time signatures, form

### 4. Structural Analyzer (`src/core/structural_analyzer.py`)

**Purpose**: Analyzes musical structure, passages, and repetition patterns.

**Key Features**:
- Passage extraction and analysis
- Repetition pattern detection
- Melodic contour analysis
- Structural feature extraction

### 5. Segment Extractor (`src/core/segment_extractor.py`)

**Purpose**: Extracts and analyzes melody segments for detailed comparison.

**Key Features**:
- Segment extraction by length
- Overlapping segment generation
- Segment feature calculation
- Note sequence extraction

### 6. Main Analyzer (`src/core/analyzer.py`)

**Purpose**: Orchestrates the entire analysis pipeline with efficient batch processing.

**Key Features**:
- Parallel batch processing
- Configurable worker management
- Feature normalization
- Similarity analysis
- Comprehensive statistics
- Export management

**Performance Features**:
- Multi-threaded processing
- Memory-efficient streaming
- Progress tracking
- Error recovery
- Caching support

### 7. Comprehensive Similarity (`src/core/comprehensive_similarity.py`)

**Purpose**: Orchestrates all similarity analysis methods into a unified interface.

**Key Features**:
- Combines spatial, alignment, and structural similarity
- Configurable weights for different metrics
- Segment-based analysis
- Detailed similarity breakdowns

**Dependencies**:
- Uses `SpatialSimilarityCalculator`
- Uses `AlignmentSimilarity`
- Uses `StructuralSimilarityAnalyzer`
- Uses `SegmentExtractor`

### 8. Alignment Similarity (`src/core/alignment_similarity.py`)

**Purpose**: Calculates similarity using sequence alignment techniques.

**Key Features**:
- Pitch sequence alignment
- Rhythm similarity calculation
- Structural similarity from intervals
- Edit distance computation

### 9. Spatial Similarity (`src/core/spatial_similarity.py`)

**Purpose**: Calculates similarity using spatial/metric-based approaches.

**Key Features**:
- Feature vector comparison
- Histogram-based similarity
- Structural pattern matching
- Configurable feature weights

### 10. Structural Similarity (`src/core/structural_similarity.py`)

**Purpose**: Analyzes similarity based on structural patterns and form.

**Key Features**:
- Passage structure comparison
- Repetition pattern matching
- Contour similarity
- Form analysis

### 11. Music21 Adapter (`src/core/music21_adapter.py`)

**Purpose**: Provides music21 library integration for advanced analysis.

**Key Features**:
- Humdrum/**kern file parsing via music21
- Advanced feature extraction
- Structural analysis
- Repeat expansion

### 12. Similarity Music21 (`src/core/similarity_music21.py`)

**Purpose**: music21-based similarity implementation for web interface.

**Key Features**:
- Segment vector extraction
- nPVI (Normalized Pairwise Variability Index) calculation
- Sliding-window segment comparison
- Category-based distance calculation

**Used By**: Web interface for real-time similarity search

### 13. AI Explanation (`src/core/ai_explanation.py`)

**Purpose**: Generates AI-powered explanations for similarity results.

**Key Features**:
- OpenAI API integration
- Natural language explanations
- Similarity breakdown descriptions
- Safe error handling

## 🔗 Module Relationships

### Core Analysis Pipeline
```
KernParser → StructuralAnalyzer → MusicFeatures
     ↓
FeatureExtractor → AdvancedFeatureExtractor
     ↓
MusicAnalyzer → ComprehensiveSimilarityAnalyzer
```

### Similarity Analysis Architecture
```
ComprehensiveSimilarityAnalyzer (orchestrator)
    ├── SegmentExtractor (segment extraction)
    ├── SpatialSimilarityCalculator (metric-based)
    ├── AlignmentSimilarity (sequence alignment)
    └── StructuralSimilarityAnalyzer (pattern-based)
```

### Web Interface Dependencies
```
web_interface.py
    ├── MusicAnalyzer (main analysis)
    ├── ComprehensiveSimilarityAnalyzer (comprehensive similarity)
    ├── similarity_music21 (music21-based similarity)
    ├── Music21Adapter (music21 parsing)
    └── ai_explanation (AI explanations)
```

### Why All Files Are Necessary

All 14 Python files in `src/core/` serve distinct purposes:

1. **Core Infrastructure** (4 files):
   - `data_models.py`: Foundation data structures
   - `parser.py`: File parsing
   - `feature_extractor.py`: Feature extraction system
   - `analyzer.py`: Main orchestration

2. **Structural Analysis** (2 files):
   - `structural_analyzer.py`: Used by parser for structure analysis
   - `segment_extractor.py`: Used by similarity modules for segment extraction

3. **Similarity Methods** (4 files):
   - `comprehensive_similarity.py`: Orchestrates all methods
   - `alignment_similarity.py`: Sequence alignment approach
   - `spatial_similarity.py`: Metric-based approach
   - `structural_similarity.py`: Pattern-based approach

4. **Integration & Specialized** (4 files):
   - `music21_adapter.py`: music21 library integration (used by parser)
   - `similarity_music21.py`: music21-based similarity (used by web interface)
   - `ai_explanation.py`: AI explanations (used by web interface)

Each module has a clear, non-overlapping responsibility following the Single Responsibility Principle.

## 🛠️ Utility Modules

### 1. Normalization (`src/utils/normalization.py`)

**Purpose**: Advanced feature normalization with multiple methods.

**Supported Methods**:
- **Z-Score**: Standard normalization (mean=0, std=1)
- **Min-Max**: Scale to [0,1] range
- **Robust**: Median and IQR-based normalization
- **Unit Vector**: L2 normalization

**Features**:
- Automatic parameter fitting
- Inverse transformation support
- Statistics tracking
- Method comparison

### 2. Similarity (`src/utils/similarity.py`)

**Purpose**: Multiple similarity metrics for music comparison.

**Supported Metrics**:
- **Cosine Similarity**: Default, good for general similarity
- **Euclidean Distance**: Geometric distance-based
- **Manhattan Distance**: L1 norm distance
- **Pearson Correlation**: Linear correlation
- **Weighted Similarity**: Custom feature weights

**Features**:
- Efficient matrix calculations
- Statistics computation
- Top-K similarity search
- Custom metric support

### 3. Export (`src/utils/export.py`)

**Purpose**: Multiple export formats for different use cases.

**Supported Formats**:
- **JSON**: Full feature data with metadata
- **CSV**: Tabular format for analysis
- **Excel**: Spreadsheet format
- **Parquet**: Efficient binary format

**Specialized Exports**:
- **ML Training Data**: Preprocessed for machine learning
- **Summary Reports**: Statistical summaries
- **Similarity Matrices**: Pairwise similarity data

## 🚀 Performance Architecture

### Batch Processing
- **Configurable batch sizes**: Optimize for memory vs. speed
- **Parallel workers**: Multi-threaded processing
- **Progress tracking**: Real-time processing updates
- **Error isolation**: Failed files don't stop processing

### Memory Management
- **Streaming processing**: Handle large datasets
- **Efficient data structures**: Optimized for memory usage
- **Caching support**: Avoid redundant calculations
- **Garbage collection**: Automatic cleanup

### Scalability
- **Modular design**: Easy to extend and maintain
- **Plugin architecture**: Add new features without core changes
- **Configuration-driven**: Flexible without code changes
- **Error recovery**: Robust handling of edge cases

## 🔌 Extensibility

### Adding New Features
```python
# Register new feature extractor
registry.register('custom_feature', FeatureType.MELODY, custom_extractor_func)
```

### Adding Similarity Metrics
```python
# Add custom similarity calculation
similarity_calc = SimilarityCalculator(method="custom")
```

### Adding Export Formats
```python
# Extend exporter with new format
exporter.register_format('custom', custom_export_func)
```

### Configuration Extensions
```python
# Add new configuration options
config = AnalysisConfig(
    custom_option=True,
    new_parameter=42
)
```

## 📊 Data Flow

1. **Input**: Kern format music files
2. **Parsing**: Extract metadata and music data
3. **Feature Extraction**: Calculate musical features
4. **Normalization**: Scale features for consistency
5. **Analysis**: Calculate similarities and statistics
6. **Export**: Save results in multiple formats

## 🎯 LLM Training Integration

### Feature Vectors
Each piece is represented as a numerical feature vector:
```python
feature_vector = [tempo, loudness, variance, density, range, complexity]
```

### Training Data Export
- **CSV format**: Easy loading into ML frameworks
- **Normalized features**: Consistent scaling
- **Metadata preserved**: Composer, title, key information
- **Error handling**: Clean data for training

### Similarity Analysis
- **Music recommendation**: Find similar pieces
- **Pattern recognition**: Identify musical patterns
- **Classification**: Group pieces by similarity
- **Clustering**: Discover musical clusters

## 🔧 Configuration System

### AnalysisConfig
```python
config = AnalysisConfig(
    batch_size=100,           # Files per batch
    max_workers=4,           # Parallel workers
    extract_tempo=True,      # Feature extraction flags
    extract_loudness=True,
    extract_rhythm=True,
    extract_melody=True,
    normalize_features=True, # Normalization
    normalization_method="z_score"
)
```

### Runtime Configuration
- **Command line arguments**: Override defaults
- **Environment variables**: System-wide settings
- **Configuration files**: Persistent settings
- **API parameters**: Programmatic control

## 🧪 Testing and Validation

### Unit Tests
- **Parser tests**: File format handling
- **Feature extraction**: Accuracy validation
- **Normalization**: Mathematical correctness
- **Similarity**: Metric validation

### Integration Tests
- **End-to-end processing**: Complete pipeline
- **Performance benchmarks**: Speed and memory
- **Error handling**: Edge case coverage
- **Export validation**: Output format correctness

### Demo System
- **Interactive demos**: Show system capabilities
- **Performance metrics**: Real-world benchmarks
- **Feature showcases**: Highlight capabilities
- **Usage examples**: Best practices

## 📈 Performance Metrics

### Processing Speed
- **Files per second**: Batch processing throughput
- **Memory usage**: Peak and average consumption
- **CPU utilization**: Multi-core efficiency
- **I/O performance**: File reading speed

### Quality Metrics
- **Feature accuracy**: Validation against known values
- **Similarity precision**: Correctness of similarity scores
- **Export integrity**: Data preservation across formats
- **Error rates**: Processing success rates

## 🔮 Future Extensions

### Planned Features
- **Harmonic analysis**: Chord progression detection
- **Formal analysis**: Musical structure recognition
- **Texture analysis**: Polyphonic complexity
- **Style classification**: Genre and period detection

### Architecture Evolution
- **Microservices**: Distributed processing
- **Cloud integration**: Scalable deployment
- **Real-time processing**: Streaming analysis
- **API services**: Web-based access

## 📚 Usage Examples

### Basic Analysis
```python
from src.core import MusicAnalyzer, AnalysisConfig

config = AnalysisConfig(batch_size=100, max_workers=4)
analyzer = MusicAnalyzer("/path/to/themes", config)
features = analyzer.analyze_all_files()
```

### Advanced Processing
```python
from src.utils import FeatureNormalizer, SimilarityCalculator

# Normalize features
normalizer = FeatureNormalizer(method="z_score")
normalized = normalizer.transform(features)

# Find similar pieces
similarity_calc = SimilarityCalculator(method="cosine")
similar = similarity_calc.find_similar_pieces(target, candidates)
```

### Export Results
```python
from src.utils import ResultsExporter

exporter = ResultsExporter()
exporter.export_features(features, "results.json", "json")
exporter.export_for_ml_training(features, "training.csv")
```

---

This architecture provides a solid foundation for scalable music analysis and LLM training, with clear separation of concerns and extensive extensibility options.
