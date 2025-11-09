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

from src.core import MusicAnalyzer, AnalysisConfig, compare_files_music21
from src.core.similarity_music21 import segment_vectors_for_file, best_distance_from_vectors, category_distances
from src.core.music21_adapter import Music21Adapter
from src.core.parser import KernParser
from src.core.comprehensive_similarity import ComprehensiveSimilarityAnalyzer

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global analyzer instance
analyzer = None
similarity_analyzer = ComprehensiveSimilarityAnalyzer()
candidate_vectors_cache = {}
candidate_features_cache = {}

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
    """Handle file upload and similarity analysis using music21-based parameters."""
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
        
        # Analyze uploaded file (music21-backed) for display-only features
        print(f"🔍 Analyzing uploaded file (music21): {filename}")
        m21_config = AnalysisConfig(use_music21=True)
        uploaded_features = KernParser(m21_config).parse_file(str(Path(filepath)))
        
        if not uploaded_features or uploaded_features.processing_errors:
            return jsonify({'error': 'Failed to analyze uploaded file'}), 500
        
        # Compute standardized similarity using cached segment vectors
        print("🔍 Comparing against database using cached music21 segment vectors...")
        uploaded_vecs = segment_vectors_for_file(str(Path(filepath)), window=8, step=1)
        distances = []
        for piece in analyzer.features_list:
            try:
                key = piece.file_path
                if key not in candidate_vectors_cache:
                    candidate_vectors_cache[key] = segment_vectors_for_file(key, window=8, step=1)
                cand_vecs = candidate_vectors_cache[key]
                d, pair = best_distance_from_vectors(uploaded_vecs, cand_vecs)
                if d != float('inf'):
                    # category distances
                    sa = pair.pop('sa')
                    sb = pair.pop('sb')
                    cats = category_distances(sa, sb)
                    distances.append((piece, {'distance': d, **pair, 'cats': cats}))
            except Exception:
                continue
        distances.sort(key=lambda x: x[1]['distance'])
        top_matches = distances[:10]
        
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
        
        adapter = Music21Adapter()
        for piece, match in top_matches:
            # Map distance to a similarity score in [0,1] to preserve UI expectations
            d = float(match['distance'])
            similarity_score = 1.0 / (1.0 + d)
            confidence_score = similarity_score  # placeholder; could be refined

            # Ensure candidate features are parsed via music21 for accurate display
            cand_feats = candidate_features_cache.get(piece.file_path)
            if cand_feats is None:
                cand_feats = adapter.parse_file(piece.file_path)
                candidate_features_cache[piece.file_path] = cand_feats

            cats = match.get('cats', {})
            # Convert distances to similarity-like scores per category
            def sim_from_dist(val: float) -> float:
                return 1.0 / (1.0 + float(val))

            results['similar_pieces'].append({
                'file_id': piece.file_id,
                'composer': piece.composer,
                'title': piece.title,
                'distance': d,
                'similarity': similarity_score,
                'confidence': confidence_score,
                'breakdown': {
                    'tempo_similarity': 0.0,
                    'loudness_similarity': 0.0,
                    'rhythm_similarity': sim_from_dist(cats.get('rhythm', d)),
                    'melodic_similarity': sim_from_dist(cats.get('melody', d)),
                    'structural_similarity': sim_from_dist(cats.get('structure', d)),
                },
                'best_segment': {
                    'uploaded': match['a'],
                    'candidate': match['b']
                },
                'key_signature': cand_feats.key_signature,
                'time_signature': cand_feats.time_signature,
                'note_density': cand_feats.note_density,
                'melodic_range': cand_feats.melodic_range,
                'rhythmic_complexity': cand_feats.rhythmic_complexity,
                'structural_features': {
                    'passage_count': len(cand_feats.structural_features.passages) if cand_feats.structural_features else 0,
                    'melodic_contour_length': len(cand_feats.structural_features.melodic_contour) if cand_feats.structural_features else 0,
                    'repetition_patterns': len(cand_feats.structural_features.repetition_patterns) if cand_feats.structural_features else 0
                }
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
