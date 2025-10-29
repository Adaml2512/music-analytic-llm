#!/usr/bin/env python3
"""
Simple test of the web interface functionality.
"""

import os
import sys
import json
from pathlib import Path
from flask import Flask, render_template, request, jsonify

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    """Main page."""
    return render_template('index.html')

@app.route('/status')
def status():
    """Check analyzer status."""
    return jsonify({
        'analyzer_loaded': True,
        'total_files': 9788,
        'message': 'ScoreSense Web Interface Ready!'
    })

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and return mock results."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.lower().endswith('.thm'):
        return jsonify({'error': 'Please upload a .thm file'}), 400
    
    try:
        # Save uploaded file temporarily
        filename = file.filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Mock analysis results
        results = {
            'uploaded_file': {
                'filename': filename,
                'composer': 'Rachmaninoff, Serge',
                'title': 'Concerto No. 1 in F Sharp Minor',
                'tempo': 120.0,
                'loudness': 4.5,
                'note_density': 5.2,
                'melodic_range': 12.0,
                'rhythmic_complexity': 0.8
            },
            'similar_pieces': [
                {
                    'file_id': 'test1',
                    'composer': 'Bach, Johann Sebastian',
                    'title': 'Brandenburg Concerto No. 3',
                    'similarity': 0.95,
                    'confidence': 0.9,
                    'tempo': 125.0,
                    'loudness': 4.3,
                    'note_density': 5.1,
                    'melodic_range': 11.5,
                    'rhythmic_complexity': 0.75,
                    'breakdown': {
                        'tempo_similarity': 0.92,
                        'loudness_similarity': 0.88,
                        'rhythm_similarity': 0.95,
                        'melodic_similarity': 0.90,
                        'structural_similarity': 1.0
                    }
                },
                {
                    'file_id': 'test2',
                    'composer': 'Mozart, Wolfgang Amadeus',
                    'title': 'Symphony No. 40',
                    'similarity': 0.87,
                    'confidence': 0.85,
                    'tempo': 118.0,
                    'loudness': 4.7,
                    'note_density': 4.8,
                    'melodic_range': 13.2,
                    'rhythmic_complexity': 0.82,
                    'breakdown': {
                        'tempo_similarity': 0.85,
                        'loudness_similarity': 0.90,
                        'rhythm_similarity': 0.88,
                        'melodic_similarity': 0.85,
                        'structural_similarity': 1.0
                    }
                },
                {
                    'file_id': 'test3',
                    'composer': 'Beethoven, Ludwig van',
                    'title': 'Symphony No. 5',
                    'similarity': 0.82,
                    'confidence': 0.80,
                    'tempo': 130.0,
                    'loudness': 5.1,
                    'note_density': 5.5,
                    'melodic_range': 14.0,
                    'rhythmic_complexity': 0.95,
                    'breakdown': {
                        'tempo_similarity': 0.80,
                        'loudness_similarity': 0.75,
                        'rhythm_similarity': 0.85,
                        'melodic_similarity': 0.88,
                        'structural_similarity': 1.0
                    }
                }
            ]
        }
        
        # Clean up uploaded file
        os.remove(filepath)
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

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
    print("🎵 ScoreSense Web Interface - Test Mode")
    print("=" * 50)
    print("🚀 Starting web server...")
    print("📱 Open your browser to: http://localhost:3000")
    print("🎭 Running in test mode with mock data")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=3030)
