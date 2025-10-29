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
                # IMPORTANT: Set the features_list so similarity analysis works
                analyzer.features_list = results.features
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
        uploaded_features = analyzer._process_single_file(Path(filepath))
        
        if not uploaded_features or uploaded_features.processing_errors:
            return jsonify({'error': 'Failed to analyze uploaded file'}), 500
        
        # Find similar pieces using the similarity analyzer directly
        print("🔍 Finding similar pieces...")
        candidates = analyzer.features_list
        similar_pieces = analyzer.similarity_analyzer.find_most_similar(
            uploaded_features,
            candidates,
            analysis_type="spatial",
            top_k=10
        )
        
        # Prepare results
        results = {
            'uploaded_file': {
                'filename': filename,
                'composer': uploaded_features.composer,
                'title': uploaded_features.title,
                'key_signature': uploaded_features.key_signature,
                'time_signature': uploaded_features.time_signature,
                'note_density': uploaded_features.note_density,
                'melodic_range': uploaded_features.melodic_range,
                'rhythmic_complexity': uploaded_features.rhythmic_complexity,
                'structural_features': {
                    'passage_count': len(uploaded_features.structural_features.passages) if uploaded_features.structural_features else 0,
                    'melodic_contour_length': len(uploaded_features.structural_features.melodic_contour) if uploaded_features.structural_features else 0,
                    'repetition_patterns': len(uploaded_features.structural_features.repetition_patterns) if uploaded_features.structural_features else 0
                }
            },
            'similar_pieces': []
        }
        
        for piece, similarity_result in similar_pieces:
            # Ensure similarity values are real numbers
            overall_similarity = similarity_result.overall_similarity
            if isinstance(overall_similarity, complex):
                overall_similarity = overall_similarity.real
            
            confidence_score = similarity_result.confidence_score
            if isinstance(confidence_score, complex):
                confidence_score = confidence_score.real
            
            # Ensure breakdown values are real numbers
            breakdown = {}
            for key, value in similarity_result.similarity_breakdown.items():
                if isinstance(value, complex):
                    breakdown[key] = value.real
                else:
                    breakdown[key] = value
            
            results['similar_pieces'].append({
                'file_id': piece.file_id,
                'composer': piece.composer,
                'title': piece.title,
                'similarity': overall_similarity,
                'confidence': confidence_score,
                'key_signature': piece.key_signature,
                'time_signature': piece.time_signature,
                'note_density': piece.note_density,
                'melodic_range': piece.melodic_range,
                'rhythmic_complexity': piece.rhythmic_complexity,
                'structural_features': {
                    'passage_count': len(piece.structural_features.passages) if piece.structural_features else 0,
                    'melodic_contour_length': len(piece.structural_features.melodic_contour) if piece.structural_features else 0,
                    'repetition_patterns': len(piece.structural_features.repetition_patterns) if piece.structural_features else 0
                },
                'breakdown': breakdown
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
        'total_files': len(analyzer.features_list) if analyzer else 0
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
    
    # Load analyzer on startup
    print("🔄 Loading analyzer on startup...")
    if load_analyzer():
        print("✅ Analyzer loaded successfully")
    else:
        print("❌ Failed to load analyzer")
    
    print("📱 Open your browser to: http://localhost:3000")
    print("=" * 40)
    
    app.run(debug=True, host='0.0.0.0', port=3000)
