#!/usr/bin/env python3
"""
ScoreSense Web Interface
A simple web interface for uploading Kern notation files and finding similar songs.
"""

import os
import sys
import json
import tempfile
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.core import MusicAnalyzer, AnalysisConfig
from src.core.comprehensive_similarity import ComprehensiveSimilarityAnalyzer

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global analyzer instance
analyzer = None
similarity_analyzer = ComprehensiveSimilarityAnalyzer()

def load_analyzer():
    """Load the music analyzer with all analyzed files."""
    global analyzer
    if analyzer is None:
        print("🔄 Loading music analyzer...")
        # Try to load from results directory first
        results_file = Path("results/full_results.json")
        if results_file.exists():
            print(f"📁 Loading pre-analyzed results from {results_file}")
            try:
                analyzer = MusicAnalyzer("results", AnalysisConfig())
                results = analyzer.load_results(str(results_file))
                print(f"✅ Loaded {len(results.features)} features successfully")
            except Exception as e:
                print(f"❌ Error loading results: {e}")
                return False
        else:
            print("❌ No pre-analyzed results found. Please run analysis first.")
            return False
        print("✅ Analyzer loaded successfully")
    return True

@app.route('/')
def index():
    """Main page."""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and similarity analysis."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.lower().endswith('.thm'):
        return jsonify({'error': 'Please upload a .thm file'}), 400
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Load analyzer if not already loaded
        if not load_analyzer():
            return jsonify({'error': 'Music analyzer not available. Please run analysis first.'}), 500
        
        # Analyze uploaded file
        print(f"🔍 Analyzing uploaded file: {filename}")
        uploaded_features = analyzer.analyze_file(filepath)
        
        if not uploaded_features:
            return jsonify({'error': 'Failed to analyze uploaded file'}), 500
        
        # Find similar pieces
        print("🔍 Finding similar pieces...")
        similar_pieces = analyzer.find_similar_pieces(
            filepath, 
            top_k=10, 
            analysis_type="spatial"
        )
        
        # Prepare results
        results = {
            'uploaded_file': {
                'filename': filename,
                'composer': uploaded_features.composer,
                'title': uploaded_features.title,
                'tempo': uploaded_features.tempo_estimate,
                'loudness': uploaded_features.average_loudness,
                'note_density': uploaded_features.note_density,
                'melodic_range': uploaded_features.melodic_range,
                'rhythmic_complexity': uploaded_features.rhythmic_complexity
            },
            'similar_pieces': []
        }
        
        for piece, similarity_data in similar_pieces:
            results['similar_pieces'].append({
                'file_id': piece.file_id,
                'composer': piece.composer,
                'title': piece.title,
                'similarity': similarity_data['similarity'],
                'confidence': similarity_data['confidence'],
                'tempo': piece.tempo_estimate,
                'loudness': piece.average_loudness,
                'note_density': piece.note_density,
                'melodic_range': piece.melodic_range,
                'rhythmic_complexity': piece.rhythmic_complexity,
                'breakdown': similarity_data.get('breakdown', {})
            })
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify(results)
        
    except Exception as e:
        print(f"❌ Error processing file: {e}")
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@app.route('/status')
def status():
    """Check if analyzer is loaded and ready."""
    return jsonify({
        'analyzer_loaded': analyzer is not None,
        'total_files': len(analyzer.features) if analyzer else 0
    })

@app.route('/sample')
def sample_files():
    """Get list of sample files for testing."""
    sample_dir = Path("Themes/a")
    if sample_dir.exists():
        sample_files = list(sample_dir.glob("*.thm"))[:10]  # First 10 files
        return jsonify({
            'sample_files': [
                {
                    'filename': f.name,
                    'path': str(f)
                }
                for f in sample_files
            ]
        })
    return jsonify({'sample_files': []})

if __name__ == '__main__':
    print("🎵 ScoreSense Web Interface")
    print("=" * 40)
    print("🚀 Starting web server...")
    print("📱 Open your browser to: http://localhost:3000")
    print("=" * 40)
    
    app.run(debug=True, host='0.0.0.0', port=3000)
