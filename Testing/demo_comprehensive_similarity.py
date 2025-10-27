"""
Comprehensive demo of the enhanced similarity analysis system.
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


def demo_enhanced_analyzer():
    """Demo the enhanced analyzer with similarity capabilities."""
    print("🎵 Demo: Enhanced Music Analyzer with Similarity")
    print("=" * 60)
    
    # Initialize analyzer with custom config
    config = AnalysisConfig(
        batch_size=10,
        max_workers=2,
        extract_tempo=True,
        extract_loudness=True,
        extract_rhythm=True,
        extract_melody=True,
        normalize_features=True
    )
    
    analyzer = MusicAnalyzer("Themes/a", config)
    
    try:
        # Analyze a small subset of files
        print("🔄 Analyzing music files...")
        features = analyzer.analyze_all_files()
        
        if not features:
            print("❌ No features extracted")
            return
        
        print(f"✅ Analyzed {len(features)} files")
        
        # Show basic statistics
        stats = analyzer.get_summary_statistics()
        print(f"\n📊 Dataset Statistics:")
        print(f"  Total files: {stats['total_files']}")
        print(f"  Successful: {stats['successful_files']}")
        print(f"  Unique composers: {stats['unique_composers']}")
        print(f"  Tempo range: {stats['tempo_range']}")
        print(f"  Loudness range: {stats['loudness_range']}")
        
        return analyzer
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def demo_find_similar_pieces(analyzer: MusicAnalyzer):
    """Demo finding similar pieces."""
    print("\n🎵 Demo: Finding Similar Pieces")
    print("=" * 50)
    
    if not analyzer:
        print("❌ No analyzer available")
        return
    
    try:
        # Find similar pieces to the first file
        target_file = analyzer.features_list[0].file_path
        print(f"🎯 Target: {analyzer.features_list[0].file_id}")
        
        # Find similar pieces using different analysis types
        analysis_types = ["spatial", "comprehensive"]
        
        for analysis_type in analysis_types:
            print(f"\n🔍 {analysis_type.upper()} Analysis:")
            similar_pieces = analyzer.find_similar_pieces(
                target_file, top_k=3, analysis_type=analysis_type
            )
            
            for rank, (features, result_data) in enumerate(similar_pieces, 1):
                print(f"  {rank}. {result_data['file_id']}")
                print(f"     Similarity: {result_data['overall_similarity']:.3f}")
                print(f"     Confidence: {result_data['confidence']:.3f}")
                
                # Show key metrics
                breakdown = result_data['similarity_breakdown']
                key_metrics = ['spatial_similarity', 'tempo_similarity', 'melodic_similarity']
                for metric in key_metrics:
                    if metric in breakdown:
                        print(f"     {metric}: {breakdown[metric]:.3f}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_piece_comparison(analyzer: MusicAnalyzer):
    """Demo comparing two specific pieces."""
    print("\n🎵 Demo: Piece Comparison")
    print("=" * 50)
    
    if not analyzer or len(analyzer.features_list) < 2:
        print("❌ Need at least 2 pieces for comparison")
        return
    
    try:
        # Compare first two pieces
        file1 = analyzer.features_list[0].file_path
        file2 = analyzer.features_list[1].file_path
        
        print(f"🔍 Comparing:")
        print(f"  File 1: {analyzer.features_list[0].file_id}")
        print(f"  File 2: {analyzer.features_list[1].file_id}")
        
        # Compare using different analysis types
        analysis_types = ["spatial", "alignment", "comprehensive"]
        
        for analysis_type in analysis_types:
            try:
                print(f"\n📊 {analysis_type.upper()} Comparison:")
                result = analyzer.compare_pieces(file1, file2, analysis_type)
                
                if result:
                    print(f"  Overall Similarity: {result['overall_similarity']:.3f}")
                    print(f"  Confidence: {result['confidence']:.3f}")
                    print(f"  Method: {result['analysis_method']}")
                    
                    # Show detailed breakdown
                    breakdown = result['similarity_breakdown']
                    print(f"  Detailed Breakdown:")
                    for metric, value in breakdown.items():
                        print(f"    {metric}: {value:.3f}")
                else:
                    print(f"  ❌ No result for {analysis_type}")
            
            except Exception as e:
                print(f"  ❌ Error with {analysis_type}: {e}")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_segment_comparison(analyzer: MusicAnalyzer):
    """Demo segment-based comparison."""
    print("\n🎵 Demo: Segment Comparison")
    print("=" * 50)
    
    if not analyzer or len(analyzer.features_list) < 2:
        print("❌ Need at least 2 pieces for comparison")
        return
    
    try:
        # Compare specific segments
        file1 = analyzer.features_list[0].file_path
        file2 = analyzer.features_list[1].file_path
        
        print(f"🎼 Comparing segments:")
        print(f"  {file1}: Notes 5-20")
        print(f"  {file2}: Notes 5-20")
        
        result = analyzer.compare_segments(file1, file2, 5, 20, 5, 20)
        
        if result:
            print(f"  Overall Similarity: {result['overall_similarity']:.3f}")
            print(f"  Confidence: {result['confidence']:.3f}")
            print(f"  Method: {result['analysis_method']}")
            
            # Show detailed breakdown
            breakdown = result['similarity_breakdown']
            print(f"  Detailed Breakdown:")
            for metric, value in breakdown.items():
                print(f"    {metric}: {value:.3f}")
        else:
            print("  ❌ No result")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_similarity_statistics(analyzer: MusicAnalyzer):
    """Demo similarity statistics."""
    print("\n🎵 Demo: Similarity Statistics")
    print("=" * 50)
    
    if not analyzer:
        print("❌ No analyzer available")
        return
    
    try:
        # Calculate statistics for different analysis types
        analysis_types = ["spatial", "comprehensive"]
        
        for analysis_type in analysis_types:
            print(f"\n📊 {analysis_type.upper()} Statistics:")
            stats = analyzer.get_similarity_statistics(analysis_type)
            
            if stats:
                print(f"  Mean Similarity: {stats.get('mean_similarity', 0):.3f}")
                print(f"  Max Similarity: {stats.get('max_similarity', 0):.3f}")
                print(f"  Min Similarity: {stats.get('min_similarity', 0):.3f}")
                print(f"  Variance: {stats.get('similarity_variance', 0):.3f}")
                print(f"  Total Pairs: {stats.get('total_pairs', 0)}")
            else:
                print(f"  ❌ No statistics for {analysis_type}")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_similarity_matrix_export(analyzer: MusicAnalyzer):
    """Demo exporting similarity matrix."""
    print("\n🎵 Demo: Similarity Matrix Export")
    print("=" * 50)
    
    if not analyzer:
        print("❌ No analyzer available")
        return
    
    try:
        # Export similarity matrix
        output_file = "demo_output/similarity_matrix.json"
        analyzer.export_similarity_matrix(output_file, "spatial")
        
        # Check if file was created
        if Path(output_file).exists():
            print(f"✅ Similarity matrix exported to {output_file}")
            
            # Show a preview of the matrix
            with open(output_file, 'r') as f:
                data = json.load(f)
            
            print(f"📊 Matrix Preview:")
            print(f"  Analysis Type: {data['analysis_type']}")
            print(f"  Total Files: {data['total_files']}")
            print(f"  Matrix Size: {len(data['similarity_matrix'])}x{len(data['similarity_matrix'][0])}")
            
            # Show first few similarities
            matrix = data['similarity_matrix']
            if len(matrix) >= 2:
                print(f"  First similarity: {matrix[0][1]:.3f}")
                if len(matrix) >= 3:
                    print(f"  Second similarity: {matrix[0][2]:.3f}")
        else:
            print(f"❌ Export failed")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_segment_extraction():
    """Demo segment extraction capabilities."""
    print("\n🎵 Demo: Segment Extraction")
    print("=" * 50)
    
    try:
        # Initialize segment extractor
        extractor = SegmentExtractor()
        
        # Extract segments from a file
        file_path = "Themes/a/a1.thm"
        print(f"📁 Extracting segments from: {file_path}")
        
        # Extract theme segments
        segments = extractor.extract_theme_segments(file_path, segment_length=8)
        print(f"🎼 Extracted {len(segments)} segments")
        
        if segments:
            # Show details of first segment
            seg = segments[0]
            print(f"\n🎵 First Segment (Notes {seg.start_note}-{seg.end_note}):")
            print(f"  Notes: {seg.notes[:5]}..." if len(seg.notes) > 5 else f"  Notes: {seg.notes}")
            print(f"  Durations: {[f'{d:.2f}' for d in seg.durations[:5]]}...")
            print(f"  Pitches: {seg.pitches[:5]}...")
            
            print(f"\n📊 Segment Features:")
            for feature, value in seg.segment_features.items():
                print(f"  {feature}: {value:.3f}")
        
        # Extract specific segment
        print(f"\n🎼 Extracting specific segment (notes 5-20):")
        specific_segment = extractor.extract_segment(file_path, 5, 20)
        print(f"  Segment ID: {specific_segment.segment_id}")
        print(f"  Notes: {len(specific_segment.notes)}")
        print(f"  Features: {len(specific_segment.segment_features)}")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_comprehensive_similarity_analyzer():
    """Demo the comprehensive similarity analyzer directly."""
    print("\n🎵 Demo: Comprehensive Similarity Analyzer")
    print("=" * 50)
    
    try:
        # Initialize analyzer with custom weights
        analyzer = ComprehensiveSimilarityAnalyzer(
            spatial_weights={
                'tempo': 0.3,
                'loudness': 0.2,
                'rhythm': 0.3,
                'melody': 0.2,
                'structure': 0.0
            },
            use_segments=True,
            segment_length=8
        )
        
        # Analyze similarity between two files
        file1 = "Themes/a/a1.thm"
        file2 = "Themes/a/a2.thm"
        
        print(f"🔍 Analyzing similarity:")
        print(f"  File 1: {file1}")
        print(f"  File 2: {file2}")
        
        # Try different analysis types
        analysis_types = ["spatial", "alignment", "segment", "comprehensive"]
        
        for analysis_type in analysis_types:
            try:
                print(f"\n📊 {analysis_type.upper()} Analysis:")
                result = analyzer.analyze_similarity(file1, file2, analysis_type)
                
                print(f"  Overall Similarity: {result.overall_similarity:.3f}")
                print(f"  Confidence: {result.confidence_score:.3f}")
                print(f"  Method: {result.analysis_method}")
                
                # Show key metrics
                breakdown = result.similarity_breakdown
                key_metrics = ['spatial_similarity', 'tempo_similarity', 'melodic_similarity']
                for metric in key_metrics:
                    if metric in breakdown:
                        print(f"  {metric}: {breakdown[metric]:.3f}")
            
            except Exception as e:
                print(f"  ❌ Error with {analysis_type}: {e}")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Run comprehensive similarity demo."""
    print("🎵 ScoreSense - Comprehensive Similarity Analysis Demo")
    print("=" * 70)
    
    # Run demos
    analyzer = demo_enhanced_analyzer()
    
    if analyzer:
        demo_find_similar_pieces(analyzer)
        demo_piece_comparison(analyzer)
        demo_segment_comparison(analyzer)
        demo_similarity_statistics(analyzer)
        demo_similarity_matrix_export(analyzer)
    
    demo_segment_extraction()
    demo_comprehensive_similarity_analyzer()
    
    print("\n🎉 Comprehensive Similarity Demo Completed!")
    print("\n💡 Key Features Demonstrated:")
    print("  ✅ Enhanced analyzer with similarity capabilities")
    print("  ✅ Finding similar pieces with multiple analysis types")
    print("  ✅ Direct piece comparison")
    print("  ✅ Segment-based comparison")
    print("  ✅ Similarity statistics calculation")
    print("  ✅ Similarity matrix export")
    print("  ✅ Segment extraction and analysis")
    print("  ✅ Comprehensive similarity analyzer")
    print("  ✅ Spatial distance calculations")
    print("  ✅ Alignment-based similarity")
    print("  ✅ Tempo and loudness similarity")
    print("  ✅ Structural similarity analysis")
    
    print("\n🔧 Usage Tips:")
    print("  - Use 'comprehensive' analysis for best results")
    print("  - Adjust spatial weights based on your criteria")
    print("  - Use segment analysis for detailed melodic comparison")
    print("  - Export similarity matrices for further analysis")
    print("  - Consider confidence scores when interpreting results")
    print("  - Combine multiple analysis types for robust results")


if __name__ == "__main__":
    main()
