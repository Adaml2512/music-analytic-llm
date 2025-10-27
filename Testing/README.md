# ScoreSense - Similarity Analysis Demos

This folder contains demonstration scripts for the comprehensive similarity analysis system.

## 🎵 Available Demos

### Core Demos
- **`simple_similarity_demo.py`** - Basic similarity analysis demonstration
- **`working_segment_demo.py`** - Segment extraction and comparison demo
- **`final_similarity_demo.py`** - Complete workflow demonstration

### Advanced Demos
- **`demo_similarity.py`** - Basic similarity features demo
- **`demo_comprehensive_similarity.py`** - Comprehensive similarity analysis
- **`example_similarity_usage.py`** - Detailed usage examples

### Legacy Demos
- **`demo_advanced.py`** - Original advanced analysis demo
- **`demo_analysis.py`** - Original analysis demo

## 🚀 Running Demos

### From Root Directory
```bash
# Run all demos
python run_demos.py

# Run specific demo
cd Testing
python simple_similarity_demo.py
```

### Individual Demo Execution
```bash
cd Testing
python final_similarity_demo.py
```

## 📊 Demo Outputs

All demo outputs are saved to the `demo_output/` directory:
- **`similarity_matrix_demo.json`** - Similarity matrix export
- **`similarity_matrix.json`** - Comprehensive similarity matrix
- **Feature analysis results** - Various analysis outputs

## 🎯 Demo Features

### Simple Similarity Demo
- Basic music analysis workflow
- Direct similarity comparison
- Similarity statistics calculation
- Export capabilities

### Working Segment Demo
- Segment extraction with proper bounds
- Segment comparison
- Specific segment comparison
- Segment feature calculation

### Final Comprehensive Demo
- Complete music analysis workflow
- Spatial similarity comparison
- Segment extraction and analysis
- Similarity statistics calculation
- Finding similar pieces
- Export capabilities

## 🔧 Usage Tips

1. **Start with Simple Demo** - Best introduction to the system
2. **Use Working Segment Demo** - For segment-based analysis
3. **Run Final Demo** - For complete workflow demonstration
4. **Check Output Directory** - All results saved to `demo_output/`

## 📈 Expected Results

### Similarity Scores
- **High Similarity**: 0.8-1.0 (very similar pieces)
- **Moderate Similarity**: 0.6-0.8 (some shared characteristics)
- **Low Similarity**: 0.4-0.6 (different pieces)

### Dataset Statistics
- **Mean Similarity**: ~0.8 (high similarity dataset)
- **Max Similarity**: ~0.98 (very similar pairs)
- **Min Similarity**: ~0.55 (diverse pieces)

## 🎵 Musical Interpretation

The demos showcase:
- **Tempo Similarity** - BPM comparison
- **Loudness Similarity** - Dynamic level comparison
- **Rhythm Similarity** - Note density and complexity
- **Melodic Similarity** - Pitch class and interval analysis
- **Structural Similarity** - Key and time signature comparison

## 🔍 Troubleshooting

### Common Issues
1. **File Not Found** - Ensure you're in the correct directory
2. **Import Errors** - Check that src/ directory is accessible
3. **Output Directory** - Ensure demo_output/ exists
4. **Memory Issues** - Use smaller batch sizes for large datasets

### Solutions
- Run demos from the root directory
- Use `python run_demos.py` for automated execution
- Check file paths in demo scripts
- Monitor memory usage for large datasets

---

**ScoreSense Similarity Demos**: Demonstrating comprehensive music similarity analysis capabilities.
