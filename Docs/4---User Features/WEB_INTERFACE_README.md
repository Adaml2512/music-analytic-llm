# ScoreSense Web Interface

A simple web-based user interface for uploading Kern notation files and finding similar musical pieces from a database of 9,788 analyzed compositions.

## 🎵 Features

- **File Upload**: Upload .thm (Kern notation) files via drag-and-drop or file picker
- **Similarity Analysis**: Find similar pieces using comprehensive musical metrics
- **Readable Results**: Beautiful, responsive interface displaying similarity scores and breakdowns
- **Large Database**: Compare against 9,788 pieces from 310 composers
- **Real-time Analysis**: Instant similarity comparison with detailed metrics

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Flask and Werkzeug installed (`pip install flask werkzeug`)

### Running the Web Interface

**Test Mode (with mock data):**
```bash
python test_web_interface.py
```

**Full Mode (with real analysis):**
```bash
python web_interface.py
```

Then open your browser to: **http://localhost:3000**

## 📊 Database Statistics

- **Total Files**: 9,788 musical pieces
- **Unique Composers**: 310 composers
- **File Format**: Kern notation (.thm files)
- **Analysis Features**: Tempo, loudness, rhythm, melody, structure

## 🎼 How It Works

1. **Upload**: Drag and drop or select a .thm file
2. **Analysis**: The system extracts musical features from your file
3. **Comparison**: Compares against all 9,788 pieces in the database
4. **Results**: Shows the most similar pieces with detailed breakdowns

## 📈 Similarity Metrics

The system uses multiple similarity metrics:

- **Tempo Similarity**: BPM comparison
- **Loudness Similarity**: Dynamic level comparison  
- **Rhythm Similarity**: Note density and complexity
- **Melodic Similarity**: Pitch classes and intervals
- **Structural Similarity**: Key and time signatures

## 🎯 Results Display

For each similar piece, you'll see:

- **Overall Similarity Score**: Percentage similarity (0-100%)
- **Confidence Level**: Reliability of the comparison
- **Musical Features**: Tempo, loudness, note density, melodic range
- **Detailed Breakdown**: Individual similarity scores for each metric
- **Composer & Title**: Full identification of similar pieces

## 🔧 Technical Details

### File Structure
```
web_interface.py          # Main web interface (full analysis)
test_web_interface.py     # Test interface (mock data)
templates/
  └── index.html          # Web interface template
uploads/                  # Temporary file storage
results/
  └── full_results.json   # Analyzed database (15MB)
```

### API Endpoints
- `GET /` - Main interface
- `GET /status` - Check analyzer status
- `POST /upload` - Upload and analyze file
- `GET /sample` - Get sample files for testing

### Supported File Types
- **Input**: .thm files (Kern notation)
- **Max Size**: 16MB per file
- **Encoding**: UTF-8, Latin-1, CP1252, ISO-8859-1

## 🎨 Interface Features

- **Responsive Design**: Works on desktop and mobile
- **Drag & Drop**: Easy file upload
- **Real-time Feedback**: Loading indicators and status messages
- **Sample Files**: Test with pre-loaded sample pieces
- **Detailed Results**: Comprehensive similarity breakdowns

## 📱 Usage Examples

### Finding Similar Classical Pieces
1. Upload a Bach fugue
2. Get results showing similar Baroque pieces
3. See detailed tempo and melodic similarities

### Comparing Composer Styles
1. Upload a Mozart piece
2. Find other Classical period compositions
3. Analyze structural similarities

### Exploring Musical Relationships
1. Upload any .thm file
2. Discover pieces with similar characteristics
3. Learn about musical connections

## 🔍 Sample Results

When you upload a file, you might see results like:

```
🎼 Similar Pieces

1. Bach, Johann Sebastian - Brandenburg Concerto No. 3
   Similarity: 95% | Confidence: 90%
   Tempo: 125 BPM | Loudness: 4.3 | Note Density: 5.1

2. Mozart, Wolfgang Amadeus - Symphony No. 40  
   Similarity: 87% | Confidence: 85%
   Tempo: 118 BPM | Loudness: 4.7 | Note Density: 4.8

3. Beethoven, Ludwig van - Symphony No. 5
   Similarity: 82% | Confidence: 80%
   Tempo: 130 BPM | Loudness: 5.1 | Note Density: 5.5
```

## 🛠️ Troubleshooting

### Common Issues

**Port Already in Use**
- Change port in the Python file (line 163)
- Try ports 3001, 3002, etc.

**Analyzer Not Loading**
- Ensure `results/full_results.json` exists
- Run `python main.py --themes-dir Themes/all --output results` first

**File Upload Errors**
- Check file is .thm format
- Ensure file size < 16MB
- Try sample files first

### Performance Notes

- **First Load**: May take 30-60 seconds to load 9,788 files
- **Analysis Speed**: ~2-5 seconds per uploaded file
- **Memory Usage**: ~200MB for full database
- **Browser Compatibility**: Modern browsers (Chrome, Firefox, Safari, Edge)

## 🎵 Musical Interpretation

### Similarity Scores
- **90-100%**: Very similar pieces, likely related themes
- **80-90%**: Similar pieces with shared characteristics  
- **70-80%**: Moderately similar, some common elements
- **60-70%**: Somewhat similar, limited commonality
- **<60%**: Different pieces with few similarities

### Feature Ranges
- **Tempo**: 60-200 BPM (typical classical range)
- **Loudness**: 1-8 scale (ppp to fff)
- **Note Density**: 1-15 notes per measure
- **Melodic Range**: 0-30 semitones
- **Rhythmic Complexity**: 0-2 (variation coefficient)

---

**ScoreSense Web Interface**: Making music similarity analysis accessible and beautiful! 🎵
