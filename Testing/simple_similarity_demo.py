"""
Simple demo of the similarity analysis features.
"""

import json
from pathlib import Path
from typing import List, Dict, Any

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.analyzer import MusicAnalyzer
from src.core.data_models import AnalysisConfig
from src.core.comprehensive_similarity import ComprehensiveSimilarityAnalyzer
from src.core.segment_extractor import SegmentExtractor


def demo_basic_analysis():
    """Demo basic music analysis and similarity."""
    print("🎵 Simple Similarity Demo")
    print("=" * 40)
    
    # Initialize analyzer with small batch
    config = AnalysisConfig(
        batch_size=5,
        max_workers=1,
        extract_tempo=True,
        extract_loudness=True,
        extract_rhythm=True,
        extract_melody=True,
        normalize_features=False  # Disable normalization for simplicity
    )
    
    analyzer = MusicAnalyzer("../Themes/a", config)
    
    try:
        print("🔄 Analyzing music files...")
        features = analyzer.analyze_all_files()
        
        if not features:
            print("❌ No features extracted")
            return None
        
        print(f"✅ Analyzed {len(features)} files")
        
        # Show basic info about first few files
        for i, feature in enumerate(features[:3]):
            print(f"\n📁 File {i+1}: {feature.file_id}")
            print(f"  Composer: {feature.composer}")
            print(f"  Tempo: {feature.tempo_estimate:.1f} BPM")
            print(f"  Loudness: {feature.average_loudness:.2f}")
            print(f"  Note Density: {feature.note_density:.2f}")
            print(f"  Melodic Range: {feature.melodic_range:.1f}")
        
        return analyzer
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def demo_direct_similarity():
    """Demo direct similarity analysis between two files."""
    print("\n🎵 Direct Similarity Analysis")
    print("=" * 40)
    
    try:
        # Initialize comprehensive similarity analyzer
        analyzer = ComprehensiveSimilarityAnalyzer(
            spatial_weights={
                'tempo': 0.3,
                'loudness': 0.2,
                'rhythm': 0.3,
                'melody': 0.2,
                'structure': 0.0
            },
            use_segments=False  # Disable segments for simplicity
        )
        
        # Analyze similarity between two files
        file1 = "../Themes/a/a1.thm"
        file2 = "../Themes/a/a2.thm"
        
        print(f"🔍 Comparing: {file1} vs {file2}")
        
        # Try spatial analysis only
        result = analyzer.analyze_similarity(file1, file2, "spatial")
        
        print(f"🎯 Overall Similarity: {result.overall_similarity:.3f}")
        print(f"🔍 Confidence: {result.confidence_score:.3f}")
        print(f"📊 Method: {result.analysis_method}")
        
        print(f"\n📈 Detailed Breakdown:")
        for metric, value in result.similarity_breakdown.items():
            print(f"  {metric}: {value:.3f}")
        
        return result
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def demo_segment_extraction():
    """Demo segment extraction."""
    print("\n🎵 Segment Extraction Demo")
    print("=" * 40)
    
    try:
        # Initialize segment extractor
        extractor = SegmentExtractor()
        
        file_path = "../Themes/a/a1.thm"
        print(f"📁 Extracting segments from: {file_path}")
        
        # Extract theme segments
        segments = extractor.extract_theme_segments(file_path, theme_length=4)  # Smaller segments
        
        print(f"🎼 Extracted {len(segments)} segments")
        
        if segments:
            # Show details of first segment
            seg = segments[0]
            print(f"\n🎵 First Segment (Notes {seg.start_note}-{seg.end_note}):")
            print(f"  Notes: {seg.notes}")
            print(f"  Durations: {[f'{d:.2f}' for d in seg.durations]}")
            print(f"  Pitches: {seg.pitches}")
            
            print(f"\n📊 Segment Features:")
            for feature, value in seg.segment_features.items():
                print(f"  {feature}: {value:.3f}")
        
        # Try extracting a specific small segment
        print(f"\n🎼 Extracting specific segment (notes 0-4):")
        try:
            specific_segment = extractor.extract_segment(file_path, 0, 4)
            print(f"  Segment ID: {specific_segment.segment_id}")
            print(f"  Notes: {len(specific_segment.notes)}")
            print(f"  Features: {len(specific_segment.segment_features)}")
        except Exception as e:
            print(f"  ❌ Error extracting specific segment: {e}")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_enhanced_analyzer_similarity():
    """Demo similarity using the enhanced analyzer."""
    print("\n🎵 Enhanced Analyzer Similarity")
    print("=" * 40)
    
    try:
        # Initialize analyzer
        config = AnalysisConfig(
            batch_size=3,
            max_workers=1,
            extract_tempo=True,
            extract_loudness=True,
            extract_rhythm=True,
            extract_melody=True,
            normalize_features=False
        )
        
        analyzer = MusicAnalyzer("../Themes/a", config)
        
        # Analyze files
        print("🔄 Analyzing files...")
        features = analyzer.analyze_all_files()
        
        if len(features) < 2:
            print("❌ Need at least 2 files for comparison")
            return
        
        print(f"✅ Analyzed {len(features)} files")
        
        # Compare first two files
        file1 = features[0].file_path
        file2 = features[1].file_path
        
        print(f"\n🔍 Comparing: {features[0].file_id} vs {features[1].file_id}")
        
        # Use spatial analysis
        result = analyzer.compare_pieces(file1, file2, "spatial")
        
        if result:
            print(f"🎯 Overall Similarity: {result['overall_similarity']:.3f}")
            print(f"🔍 Confidence: {result['confidence']:.3f}")
            print(f"📊 Method: {result['analysis_method']}")
            
            print(f"\n📈 Detailed Breakdown:")
            for metric, value in result['similarity_breakdown'].items():
                print(f"  {metric}: {value:.3f}")
        else:
            print("❌ No comparison result")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_similarity_statistics():
    """Demo similarity statistics."""
    print("\n🎵 Similarity Statistics Demo")
    print("=" * 40)
    
    try:
        # Initialize analyzer
        config = AnalysisConfig(
            batch_size=3,
            max_workers=1,
            extract_tempo=True,
            extract_loudness=True,
            extract_rhythm=True,
            extract_melody=True,
            normalize_features=False
        )
        
        analyzer = MusicAnalyzer("../Themes/a", config)
        
        # Analyze files
        print("🔄 Analyzing files...")
        features = analyzer.analyze_all_files()
        
        if len(features) < 2:
            print("❌ Need at least 2 files for statistics")
            return
        
        print(f"✅ Analyzed {len(features)} files")
        
        # Calculate statistics
        print("📊 Calculating similarity statistics...")
        stats = analyzer.get_similarity_statistics("spatial")
        
        if stats:
            print(f"📈 Statistics:")
            print(f"  Mean Similarity: {stats.get('mean_similarity', 0):.3f}")
            print(f"  Max Similarity: {stats.get('max_similarity', 0):.3f}")
            print(f"  Min Similarity: {stats.get('min_similarity', 0):.3f}")
            print(f"  Variance: {stats.get('similarity_variance', 0):.3f}")
            print(f"  Total Pairs: {stats.get('total_pairs', 0)}")
        else:
            print("❌ No statistics available")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Run simple similarity demo."""
    print("🎵 ScoreSense - Simple Similarity Demo")
    print("=" * 50)
    
    # Run demos
    analyzer = demo_basic_analysis()
    demo_direct_similarity()
    demo_segment_extraction()
    demo_enhanced_analyzer_similarity()
    demo_similarity_statistics()
    
    print("\n🎉 Simple Similarity Demo Completed!")
    print("\n💡 Key Features Demonstrated:")
    print("  ✅ Basic music analysis")
    print("  ✅ Direct similarity analysis")
    print("  ✅ Segment extraction")
    print("  ✅ Enhanced analyzer similarity")
    print("  ✅ Similarity statistics")
    print("  ✅ Spatial distance calculations")
    print("  ✅ Tempo and loudness similarity")
    print("  ✅ Melodic similarity analysis")
    
    print("\n🔧 Usage Tips:")
    print("  - Start with spatial analysis for fast results")
    print("  - Use smaller segments for detailed analysis")
    print("  - Disable normalization for simpler comparisons")
    print("  - Check similarity statistics for dataset insights")


if __name__ == "__main__":
    main()
