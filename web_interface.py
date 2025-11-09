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

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️  python-dotenv not installed. Install with: pip install python-dotenv")
    print("   Or set OPENAI_API_KEY environment variable manually.")

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.core import MusicAnalyzer, AnalysisConfig, compare_files_music21
from src.core.similarity_music21 import segment_vectors_for_file, best_distance_from_vectors, category_distances
from src.core.music21_adapter import Music21Adapter
from src.core.parser import KernParser
from src.core.comprehensive_similarity import ComprehensiveSimilarityAnalyzer
from src.core.ai_explanation import generate_explanation_safe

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
        
        # Get metric weights from request (default: 0.5 for all)
        weights = {
            'melody': float(request.form.get('melody_weight', 0.5)),
            'rhythm': float(request.form.get('rhythm_weight', 0.5)),
            'structure': float(request.form.get('structure_weight', 0.5)),
        }
        print(f"📊 Using metric weights: melody={weights['melody']}, rhythm={weights['rhythm']}, structure={weights['structure']}")
        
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
                d, pair = best_distance_from_vectors(uploaded_vecs, cand_vecs, weights=weights)
                if d != float('inf'):
                    # category distances are already in pair if weights were used
                    if 'cats' not in pair:
                        sa = pair.get('sa')
                        sb = pair.get('sb')
                        if sa and sb:
                            pair['cats'] = category_distances(sa, sb)
                    distances.append((piece, {'distance': d, **pair}))
            except Exception:
                continue
        distances.sort(key=lambda x: x[1]['distance'])
        # Filter out 100% similar matches (same file - distance = 0 or similarity = 1.0)
        filtered_matches = []
        for piece, match in distances:
            d = float(match['distance'])
            similarity_score = 1.0 / (1.0 + d)
            # Skip if it's the same file (100% similar or very close to 100%)
            if similarity_score >= 0.999 or d < 0.001:
                continue
            filtered_matches.append((piece, match))
        top_matches = filtered_matches[:10]
        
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

            # Ensure candidate features are parsed via music21 for accurate display
            cand_feats = candidate_features_cache.get(piece.file_path)
            if cand_feats is None:
                cand_feats = adapter.parse_file(piece.file_path)
                candidate_features_cache[piece.file_path] = cand_feats

            cats = match.get('cats', {})
            
            # Always ensure category distances are computed for display
            sa = match.get('sa')
            sb = match.get('sb')
            if sa and sb:
                # Recompute to ensure we have fresh distances
                cats = category_distances(sa, sb)
                match['cats'] = cats
                # Debug: log category distances with detailed info
                print(f"🔍 Category distances for {piece.file_id} ({piece.title}):")
                print(f"   Melody: {cats.get('melody', 0):.6f} -> similarity: {1/(1+cats.get('melody', 0)):.1%}")
                print(f"   Rhythm: {cats.get('rhythm', 0):.6f} -> similarity: {1/(1+cats.get('rhythm', 0)):.1%}")
                print(f"   Structure: {cats.get('structure', 0):.6f} -> similarity: {1/(1+cats.get('structure', 0)):.1%}")
                print(f"   Segment A: start={sa.start_index}, end={sa.end_index}, intervals_len={sa.intervals_len}, durations_len={sa.durations_len}")
                print(f"   Segment B: start={sb.start_index}, end={sb.end_index}, intervals_len={sb.intervals_len}, durations_len={sb.durations_len}")
            else:
                print(f"⚠️  WARNING: Missing segment vectors for {piece.file_id}")
                print(f"   match keys: {list(match.keys())}")
            
            # Convert distances to similarity-like scores per category
            def sim_from_dist(val: float) -> float:
                if val is None or val == float('inf'):
                    return 0.0
                val = float(val)
                # Standard conversion: similarity = 1 / (1 + distance)
                # This gives a score in [0, 1] where higher = more similar
                return 1.0 / (1.0 + val)

            # Use actual category distances, not fallback to overall distance
            rhythm_dist = cats.get('rhythm') if cats else None
            melody_dist = cats.get('melody') if cats else None
            structure_dist = cats.get('structure') if cats else None

            # Validate distances are not None
            if rhythm_dist is None or melody_dist is None or structure_dist is None:
                print(f"⚠️  WARNING: Missing category distances for {piece.file_id}")
                print(f"   cats={cats}, rhythm={rhythm_dist}, melody={melody_dist}, structure={structure_dist}")

            results['similar_pieces'].append({
                'file_id': piece.file_id,
                'composer': cand_feats.composer,  # Use re-parsed metadata from music21
                'title': cand_feats.title,  # Use re-parsed metadata from music21
                'distance': d,
                'similarity': similarity_score,
                'breakdown': {
                    'tempo_similarity': 0.0,
                    'loudness_similarity': 0.0,
                    'rhythm_similarity': sim_from_dist(rhythm_dist) if rhythm_dist is not None else 0.0,
                    'melodic_similarity': sim_from_dist(melody_dist) if melody_dist is not None else 0.0,
                    'structural_similarity': sim_from_dist(structure_dist) if structure_dist is not None else 0.0,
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
        
        # Generate AI explanation for the top result
        if results['similar_pieces']:
            print("🤖 Generating AI explanation for top result...")
            top_result = results['similar_pieces'][0]
            uploaded_info = {
                'title': uploaded_features.title,
                'composer': uploaded_features.composer
            }
            explanation = generate_explanation_safe(
                uploaded_file=uploaded_info,
                top_result=top_result,
                metric_weights=weights
            )
            results['ai_explanation'] = explanation
            print("✅ AI explanation generated")
        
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
