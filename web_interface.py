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

from src.core import MusicAnalyzer, AnalysisConfig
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
# Use music21 for all analysis to ensure fair comparison
m21_config = AnalysisConfig(use_music21=True)
similarity_analyzer = ComprehensiveSimilarityAnalyzer(use_segments=True, segment_length=8)
# Cache file path for re-analyzed features with music21
MUSIC21_CACHE_FILE = Path("results/music21_features_cache.json")

def load_analyzer():
    """Load the music analyzer with all analyzed files using music21 for fair comparison."""
    global analyzer, m21_config
    if analyzer is None:
        # Check if music21 is available
        try:
            import music21
        except ImportError:
            print("❌ ERROR: music21 module is not installed!")
            print("   Please install it with: pip install music21")
            print("   Or install all requirements: pip install -r requirements.txt")
            return False
        
        print("🔄 Loading music analyzer with music21...")
        # Try to load from results directory first
        results_file = Path("results/full_results.json")
        if not results_file.exists():
            print("❌ No pre-analyzed results found. Please run analysis first.")
            return False
        
        try:
            # Use music21 config
            analyzer = MusicAnalyzer("results", m21_config)
            results = analyzer.load_results(str(results_file))
            analyzer.features_list = results.features
            
            # Check if music21 cache exists
            if MUSIC21_CACHE_FILE.exists():
                print(f"📁 Loading music21-analyzed features from cache: {MUSIC21_CACHE_FILE}")
                try:
                    cached_results = analyzer.load_results(str(MUSIC21_CACHE_FILE))
                    analyzer.features_list = cached_results.features
                    print(f"✅ Loaded {len(analyzer.features_list)} music21-analyzed features from cache")
                    print("✅ All database files ready (using cached music21 analysis)")
                except Exception as e:
                    print(f"⚠️  Error loading cache: {e}. Re-analyzing...")
                    _reanalyze_and_cache()
            else:
                # Cache doesn't exist - re-analyze and create cache
                print(f"📝 Music21 cache not found. Creating cache...")
                _reanalyze_and_cache()
            
            print("✅ Analyzer loaded successfully")
        except Exception as e:
            print(f"❌ Error loading results: {e}")
            return False
    return True

def _reanalyze_and_cache():
    """Re-analyze all database files with music21 and save to cache."""
    global analyzer
    print(f"🔄 Re-analyzing all {len(analyzer.features_list)} database files with music21...")
    print("   This ensures fair comparison with uploaded files (same methods for both)")
    print("   This will only happen once - results will be cached for future use")
    
    reanalyzed_count = 0
    failed_count = 0
    
    for i, features in enumerate(analyzer.features_list):
        # Check if file exists and re-analyze with music21
        if features.file_path and Path(features.file_path).exists():
            try:
                # Re-parse with music21 to ensure consistency
                reanalyzed = analyzer.parser.parse_file(features.file_path)
                if not reanalyzed.processing_errors:
                    # Update features in the list with music21-analyzed version
                    analyzer.features_list[i] = reanalyzed
                    reanalyzed_count += 1
                else:
                    failed_count += 1
            except Exception as e:
                # If re-analysis fails, keep original features
                failed_count += 1
        
        # Progress indicator every 500 files
        if (i + 1) % 500 == 0:
            print(f"   Re-analyzed {i + 1}/{len(analyzer.features_list)} files... ({reanalyzed_count} successful, {failed_count} failed)")
    
    # Save to cache
    print(f"💾 Saving {reanalyzed_count} re-analyzed features to cache...")
    try:
        from src.core.data_models import AnalysisResults
        cache_results = AnalysisResults(
            features=analyzer.features_list,
            normalization_stats={},
            processing_stats={'reanalyzed_count': reanalyzed_count, 'failed_count': failed_count},
            config=m21_config
        )
        cache_results.save(str(MUSIC21_CACHE_FILE))
        print(f"✅ Cache saved to {MUSIC21_CACHE_FILE}")
    except Exception as e:
        print(f"⚠️  Warning: Could not save cache: {e}")
    
    print(f"✅ Re-analyzed {reanalyzed_count} files with music21 ({failed_count} failed)")
    print(f"✅ Loaded {len(analyzer.features_list)} features successfully")
    print("✅ All database files now use music21 + comprehensive analysis (same as uploaded files)")

@app.route('/')
def index():
    """Main page."""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and similarity analysis using the same methods as database files."""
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
        
        # Verify file was saved
        if not Path(filepath).exists():
            error_msg = f'Failed to save uploaded file to {filepath}'
            print(f"❌ {error_msg}")
            return jsonify({'error': error_msg}), 500
        
        file_size = Path(filepath).stat().st_size
        print(f"📁 Saved uploaded file: {filename} ({file_size} bytes)")
        
        # Check if file is empty
        if file_size == 0:
            error_msg = 'Uploaded file is empty'
            print(f"❌ {error_msg}")
            return jsonify({'error': error_msg}), 400
        
        # Quick check if file contains **kern marker (basic validation)
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                first_lines = ''.join(f.readlines()[:20])
                if '**kern' not in first_lines and '**KERN' not in first_lines:
                    print(f"⚠️  Warning: File may not be a valid Kern file (no **kern marker found in first 20 lines)")
        except Exception as e:
            print(f"⚠️  Warning: Could not validate file format: {e}")
        
        # Load analyzer if not already loaded
        if not load_analyzer():
            return jsonify({'error': 'Music analyzer not available. Please run analysis first.'}), 500
        
        # Analyze uploaded file using music21 (same as database files)
        print(f"🔍 Analyzing uploaded file with music21: {filename}")
        print(f"   File path: {filepath}")
        try:
            uploaded_features = analyzer.parser.parse_file(str(Path(filepath)))
        except ImportError as e:
            if 'music21' in str(e):
                error_msg = 'music21 module is not installed. Please install it with: pip install music21'
                print(f"❌ {error_msg}")
                print(f"   Or install all requirements: pip install -r requirements.txt")
                return jsonify({
                    'error': error_msg,
                    'details': [
                        'The music21 library is required for file analysis.',
                        'Install it with: pip install music21',
                        'Or install all dependencies: pip install -r requirements.txt'
                    ],
                    'install_command': 'pip install music21'
                }), 500
            else:
                error_msg = f'Import error during file parsing: {str(e)}'
                print(f"❌ {error_msg}")
                import traceback
                print(f"   Traceback: {traceback.format_exc()}")
                return jsonify({
                    'error': error_msg,
                    'details': [str(e)]
                }), 500
        except Exception as e:
            error_msg = f'Exception during file parsing: {str(e)}'
            print(f"❌ {error_msg}")
            import traceback
            print(f"   Traceback: {traceback.format_exc()}")
            return jsonify({
                'error': error_msg,
                'details': [str(e)]
            }), 500
        
        if not uploaded_features:
            error_msg = 'Failed to analyze uploaded file: parser returned None'
            print(f"❌ {error_msg}")
            return jsonify({'error': error_msg}), 500
        
        if uploaded_features.processing_errors:
            error_details = '; '.join(uploaded_features.processing_errors)
            error_msg = f'Failed to analyze uploaded file: {error_details}'
            print(f"❌ {error_msg}")
            print(f"   File path: {filepath}")
            print(f"   File exists: {Path(filepath).exists()}")
            return jsonify({
                'error': error_msg,
                'details': uploaded_features.processing_errors
            }), 500
        
        # Extract the original filename (without extension) to identify the file
        # This helps us exclude the uploaded file from results if it's in the database
        uploaded_file_id = Path(filename).stem  # e.g., "a1" from "a1.thm"
        uploaded_original_path = None
        
        # Try to find the original file path in the database
        # The uploaded file might be from Themes/all/, so we check against database file paths
        for db_feature in analyzer.features_list:
            # Compare by file_id (most reliable)
            if db_feature.file_id == uploaded_file_id:
                uploaded_original_path = db_feature.file_path
                print(f"ℹ️  Uploaded file matches database file: {uploaded_file_id} ({uploaded_original_path})")
                break
        
        # Get metric weights from request and map to comprehensive similarity weights
        # UI provides: melody, rhythm, structure (0.0-1.0)
        # ComprehensiveSimilarityAnalyzer uses: spatial_weights and alignment_weights
        melody_weight = float(request.form.get('melody_weight', 0.5))
        rhythm_weight = float(request.form.get('rhythm_weight', 0.5))
        structure_weight = float(request.form.get('structure_weight', 0.5))
        
        # Normalize weights to sum to 1.0
        total_weight = melody_weight + rhythm_weight + structure_weight
        if total_weight > 0:
            melody_weight /= total_weight
            rhythm_weight /= total_weight
            structure_weight /= total_weight
        
        # Map UI weights to comprehensive similarity analyzer weights
        # Spatial weights: tempo, loudness, rhythm, melody, structure
        # Distribute user weights across relevant features
        # Keep tempo and loudness at small default weights, focus user weights on rhythm/melody/structure
        base_weight = 0.05  # Small base weight for tempo and loudness
        user_weight_total = melody_weight + rhythm_weight + structure_weight
        
        spatial_weights = {
            'tempo': base_weight,
            'loudness': base_weight,
            'rhythm': rhythm_weight * (1.0 - 2 * base_weight) if user_weight_total > 0 else 0.3,
            'melody': melody_weight * (1.0 - 2 * base_weight) if user_weight_total > 0 else 0.3,
            'structure': structure_weight * (1.0 - 2 * base_weight) if user_weight_total > 0 else 0.3
        }
        
        # Alignment weights: pitch (melody), rhythm, structure
        alignment_weights = {
            'pitch': melody_weight if user_weight_total > 0 else 0.4,
            'rhythm': rhythm_weight if user_weight_total > 0 else 0.3,
            'structure': structure_weight if user_weight_total > 0 else 0.3
        }
        
        print(f"📊 Using weights - Melody: {melody_weight:.2f}, Rhythm: {rhythm_weight:.2f}, Structure: {structure_weight:.2f}")
        
        # Use ComprehensiveSimilarityAnalyzer for fair comparison
        print("🔍 Comparing against database using ComprehensiveSimilarityAnalyzer...")
        print("   Note: Using two-phase approach for memory efficiency")
        print("   Phase 1: Fast spatial similarity to find top candidates")
        print("   Phase 2: Detailed analysis on top candidates only")
        similarity_analyzer.spatial_calculator.weights = spatial_weights
        similarity_analyzer.alignment_weights = alignment_weights
        
        # Two-phase approach for memory efficiency:
        # Phase 1: Fast spatial similarity (no file I/O) to find top candidates
        # Phase 2: Detailed comprehensive analysis only on top candidates
        
        total_files = len(analyzer.features_list)
        print(f"🔍 Phase 1: Fast spatial similarity on {total_files} database files...")
        
        # Phase 1: Quick spatial similarity (memory efficient, no file I/O)
        spatial_similarities = []
        for idx, piece in enumerate(analyzer.features_list):
            try:
                # Skip if this is the same file as the uploaded file
                if (piece.file_id == uploaded_file_id or 
                    (uploaded_original_path and piece.file_path == uploaded_original_path)):
                    continue
                
                # Fast spatial similarity only (no segment extraction, no file I/O)
                spatial_result = similarity_analyzer.spatial_calculator.calculate_similarity(
                    uploaded_features, 
                    piece
                )
                
                if spatial_result and spatial_result.overall_similarity >= 0:
                    spatial_similarities.append((piece, spatial_result.overall_similarity))
                
                # Progress indicator every 500 files (less frequent for speed)
                if (idx + 1) % 500 == 0:
                    print(f"   Processed {idx + 1}/{total_files} files...")
                    
            except Exception as e:
                print(f"⚠️  Error in spatial comparison with {piece.file_id}: {e}")
                continue
        
        # Sort by spatial similarity and take top candidates
        spatial_similarities.sort(key=lambda x: x[1], reverse=True)
        top_candidates = spatial_similarities[:100]  # Top 100 for detailed analysis
        
        print(f"✅ Phase 1 complete. Found {len(spatial_similarities)} matches.")
        print(f"🔍 Phase 2: Detailed comprehensive analysis on top {len(top_candidates)} candidates...")
        
        # Phase 2: Detailed comprehensive analysis only on top candidates
        similarities = []
        for idx, (piece, spatial_sim) in enumerate(top_candidates):
            try:
                # Use comprehensive similarity analysis (with segments) for top candidates
                result = similarity_analyzer.analyze_similarity(
                    uploaded_features, 
                    piece,
                    analysis_type="comprehensive"
                )
                
                if result and result.overall_similarity >= 0:
                    similarities.append((piece, result))
                
                # Progress indicator
                if (idx + 1) % 10 == 0:
                    print(f"   Detailed analysis: {idx + 1}/{len(top_candidates)}...")
                    
            except Exception as e:
                print(f"⚠️  Error in comprehensive comparison with {piece.file_id}: {e}")
                # Fallback to spatial similarity if comprehensive fails
                from src.core.comprehensive_similarity import ComprehensiveSimilarityResult
                from src.core.spatial_similarity import SpatialSimilarityResult
                spatial_only = similarity_analyzer.spatial_calculator.calculate_similarity(
                    uploaded_features, piece
                )
                if spatial_only:
                    result = ComprehensiveSimilarityResult(
                        overall_similarity=spatial_only.overall_similarity,
                        spatial_similarity=spatial_only,
                        alignment_similarity=None,
                        segment_similarity=None,
                        structural_similarity=None
                    )
                    similarities.append((piece, result))
                continue
        
        # Sort by similarity (descending)
        similarities.sort(key=lambda x: x[1].overall_similarity, reverse=True)
        
        # Filter out the uploaded file itself and very high similarity matches
        # (in case file_id matching didn't catch it)
        filtered_matches = []
        for piece, result in similarities:
            # Skip if it's the same file (by file_id or very high similarity)
            if (piece.file_id == uploaded_file_id or 
                (uploaded_original_path and piece.file_path == uploaded_original_path) or
                result.overall_similarity >= 0.999):
                continue
            filtered_matches.append((piece, result))
        
        top_matches = filtered_matches[:10]
        
        # Clear segment cache to free memory
        similarity_analyzer.clear_cache()
        
        print(f"✅ Comparison complete! Found {len(filtered_matches)} similar pieces (showing top 10)")
        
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
        
        for piece, result in top_matches:
            # Extract similarity breakdown from comprehensive result
            breakdown = result.similarity_breakdown or {}
            spatial = result.spatial_similarity
            
            results['similar_pieces'].append({
                'file_id': piece.file_id,
                'composer': piece.composer,
                'title': piece.title,
                'similarity': result.overall_similarity,
                'confidence': result.confidence_score,
                'breakdown': {
                    'tempo_similarity': spatial.tempo_similarity if spatial else breakdown.get('tempo_similarity', 0.0),
                    'loudness_similarity': spatial.loudness_similarity if spatial else breakdown.get('loudness_similarity', 0.0),
                    'rhythm_similarity': spatial.rhythm_similarity if spatial else breakdown.get('rhythm_similarity', 0.0),
                    'melodic_similarity': spatial.melodic_similarity if spatial else breakdown.get('melodic_similarity', 0.0),
                    'structural_similarity': spatial.structural_similarity if spatial else breakdown.get('structural_similarity', 0.0),
                },
                'key_signature': piece.key_signature,
                'time_signature': piece.time_signature,
                'note_density': piece.note_density,
                'melodic_range': piece.melodic_range,
                'rhythmic_complexity': piece.rhythmic_complexity,
                'structural_features': {
                    'passage_count': len(piece.structural_features.passages) if piece.structural_features else 0,
                    'melodic_contour_length': len(piece.structural_features.melodic_contour) if piece.structural_features else 0,
                    'repetition_patterns': len(piece.structural_features.repetition_patterns) if piece.structural_features else 0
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
            # Create weights dict for AI explanation
            metric_weights = {
                'melody': melody_weight,
                'rhythm': rhythm_weight,
                'structure': structure_weight
            }
            explanation = generate_explanation_safe(
                uploaded_file=uploaded_info,
                top_result=top_result,
                metric_weights=metric_weights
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

@app.route('/file-content/<file_id>')
def get_file_content(file_id):
    """Get the content of a Humdrum file by file_id."""
    if not analyzer:
        return jsonify({'error': 'Analyzer not loaded'}), 500
    
    # Find the file in the database
    for feature in analyzer.features_list:
        if feature.file_id == file_id:
            file_path = Path(feature.file_path)
            if file_path.exists():
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    return jsonify({
                        'file_id': file_id,
                        'content': content,
                        'title': feature.title,
                        'composer': feature.composer
                    })
                except Exception as e:
                    return jsonify({'error': f'Error reading file: {str(e)}'}), 500
    
    return jsonify({'error': 'File not found'}), 404

@app.route('/health')
def health():
    """Health check endpoint for monitoring."""
    return jsonify({
        'status': 'healthy',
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
    
    # Production environment configuration: read from environment variables
    port = int(os.environ.get('PORT', 3000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    print(f"📱 Open your browser to: http://localhost:{port}")
    print(f"🔧 Debug mode: {debug}")
    print("=" * 40)
    
    try:
        app.run(debug=debug, host='0.0.0.0', port=port)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        import traceback
        traceback.print_exc()
