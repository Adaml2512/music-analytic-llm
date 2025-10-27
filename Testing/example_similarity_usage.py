"""
Example usage of the comprehensive similarity analysis system.
"""

import json
from pathlib import Path
from typing import List, Dict, Any

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.comprehensive_similarity import ComprehensiveSimilarityAnalyzer
from src.core.segment_extractor import SegmentExtractor
from src.core.data_models import MusicFeatures
from src.core.analyzer import MusicAnalyzer


def example_basic_similarity():
    """Example: Basic similarity analysis between two music files."""
    print("🎵 Example: Basic Similarity Analysis")
    print("=" * 50)
    
    # Initialize the comprehensive similarity analyzer
    analyzer = ComprehensiveSimilarityAnalyzer(
        spatial_weights={
            'tempo': 0.2,
            'loudness': 0.15,
            'rhythm': 0.25,
            'melody': 0.25,
            'structure': 0.15
        },
        use_segments=True,
        segment_length=8
    )
    
    # Analyze similarity between two files
    file1 = "Themes/a/a1.thm"
    file2 = "Themes/a/a2.thm"
    
    try:
        result = analyzer.analyze_similarity(file1, file2, "comprehensive")
        
        print(f"📁 Files: {file1} vs {file2}")
        print(f"🎯 Overall Similarity: {result.overall_similarity:.3f}")
        print(f"🔍 Confidence: {result.confidence_score:.3f}")
        
        print("\n📈 Detailed Breakdown:")
        for metric, value in result.similarity_breakdown.items():
            print(f"  {metric}: {value:.3f}")
        
        return result
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def example_segment_extraction():
    """Example: Extract and analyze segments from a music file."""
    print("\n🎵 Example: Segment Extraction")
    print("=" * 50)
    
    # Initialize segment extractor
    extractor = SegmentExtractor()
    
    file_path = "Themes/a/a1.thm"
    
    try:
        # Extract theme segments (8-note segments with overlap)
        segments = extractor.extract_theme_segments(file_path, segment_length=8)
        
        print(f"📁 File: {file_path}")
        print(f"🎼 Extracted {len(segments)} segments")
        
        # Show details of first segment
        if segments:
            seg = segments[0]
            print(f"\n🎵 First Segment (Notes {seg.start_note}-{seg.end_note}):")
            print(f"  Notes: {seg.notes[:5]}..." if len(seg.notes) > 5 else f"  Notes: {seg.notes}")
            print(f"  Durations: {[f'{d:.2f}' for d in seg.durations[:5]]}...")
            print(f"  Pitches: {seg.pitches[:5]}...")
            
            print(f"\n📊 Segment Features:")
            for feature, value in seg.segment_features.items():
                print(f"  {feature}: {value:.3f}")
        
        return segments
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return []


def example_specific_segment_comparison():
    """Example: Compare specific segments of two files."""
    print("\n🎵 Example: Specific Segment Comparison")
    print("=" * 50)
    
    analyzer = ComprehensiveSimilarityAnalyzer()
    
    file1 = "Themes/a/a1.thm"
    file2 = "Themes/a/a2.thm"
    
    try:
        # Compare notes 5-20 from each file
        result = analyzer.compare_segments(
            file1, file2,
            start_note1=5, end_note1=20,
            start_note2=5, end_note2=20
        )
        
        print(f"📁 Comparing segments:")
        print(f"  {file1}: Notes 5-20")
        print(f"  {file2}: Notes 5-20")
        print(f"🎯 Overall Similarity: {result.overall_similarity:.3f}")
        
        print(f"\n📈 Detailed Analysis:")
        for metric, value in result.similarity_breakdown.items():
            print(f"  {metric}: {value:.3f}")
        
        if result.spatial_similarity:
            print(f"\n🌐 Spatial Analysis:")
            print(f"  Tempo Similarity: {result.spatial_similarity.tempo_similarity:.3f}")
            print(f"  Loudness Similarity: {result.spatial_similarity.loudness_similarity:.3f}")
            print(f"  Rhythm Similarity: {result.spatial_similarity.rhythm_similarity:.3f}")
            print(f"  Melodic Similarity: {result.spatial_similarity.melodic_similarity:.3f}")
        
        if result.alignment_similarity:
            print(f"\n🎼 Alignment Analysis:")
            print(f"  Pitch Similarity: {result.alignment_similarity.pitch_similarity:.3f}")
            print(f"  Rhythm Similarity: {result.alignment_similarity.rhythm_similarity:.3f}")
            print(f"  Structural Similarity: {result.alignment_similarity.structural_similarity:.3f}")
            print(f"  Edit Distance: {result.alignment_similarity.edit_distance}")
        
        return result
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def example_find_similar_pieces():
    """Example: Find similar pieces in a dataset."""
    print("\n🎵 Example: Finding Similar Pieces")
    print("=" * 50)
    
    analyzer = ComprehensiveSimilarityAnalyzer()
    
    # List of files to compare
    files = [
        "Themes/a/a1.thm",
        "Themes/a/a2.thm",
        "Themes/a/a3.thm",
        "Themes/a/a4.thm",
        "Themes/a/a5.thm"
    ]
    
    target_file = files[0]
    candidate_files = files[1:]
    
    try:
        print(f"🎯 Finding pieces similar to: {target_file}")
        print(f"🔍 Searching among {len(candidate_files)} candidates")
        
        # Find most similar pieces
        similar_pieces = analyzer.find_most_similar(
            target_file, 
            candidate_files,
            analysis_type="comprehensive",
            top_k=3
        )
        
        print(f"\n🏆 Most Similar Pieces:")
        for i, (candidate, result) in enumerate(similar_pieces, 1):
            print(f"  {i}. {candidate}")
            print(f"     Overall Similarity: {result.overall_similarity:.3f}")
            print(f"     Confidence: {result.confidence_score:.3f}")
            
            # Show key metrics
            key_metrics = ['spatial_similarity', 'tempo_similarity', 'melodic_similarity']
            for metric in key_metrics:
                if metric in result.similarity_breakdown:
                    print(f"     {metric}: {result.similarity_breakdown[metric]:.3f}")
            print()
        
        return similar_pieces
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return []


def example_different_analysis_types():
    """Example: Compare different analysis types."""
    print("\n🎵 Example: Different Analysis Types")
    print("=" * 50)
    
    analyzer = ComprehensiveSimilarityAnalyzer()
    
    file1 = "Themes/a/a1.thm"
    file2 = "Themes/a/a2.thm"
    
    analysis_types = {
        "spatial": "Spatial distance-based similarity",
        "alignment": "Sequence alignment-based similarity", 
        "segment": "Segment-based similarity",
        "comprehensive": "Combined comprehensive analysis"
    }
    
    results = {}
    
    for analysis_type, description in analysis_types.items():
        try:
            print(f"\n🔍 {analysis_type.upper()}: {description}")
            result = analyzer.analyze_similarity(file1, file2, analysis_type)
            
            print(f"  Overall Similarity: {result.overall_similarity:.3f}")
            print(f"  Confidence: {result.confidence_score:.3f}")
            
            # Show key metrics for this analysis type
            if analysis_type == "spatial":
                key_metrics = ['spatial_similarity', 'tempo_similarity', 'loudness_similarity']
            elif analysis_type == "alignment":
                key_metrics = ['alignment_similarity', 'pitch_similarity', 'rhythm_similarity']
            elif analysis_type == "segment":
                key_metrics = ['segment_similarity']
            else:  # comprehensive
                key_metrics = ['spatial_similarity', 'alignment_similarity', 'segment_similarity']
            
            for metric in key_metrics:
                if metric in result.similarity_breakdown:
                    print(f"  {metric}: {result.similarity_breakdown[metric]:.3f}")
            
            results[analysis_type] = result
            
        except Exception as e:
            print(f"  ❌ Error: {e}")
            results[analysis_type] = None
    
    return results


def example_custom_weights():
    """Example: Using custom weights for similarity analysis."""
    print("\n🎵 Example: Custom Similarity Weights")
    print("=" * 50)
    
    # Create analyzer with custom weights emphasizing different aspects
    tempo_focused_analyzer = ComprehensiveSimilarityAnalyzer(
        spatial_weights={
            'tempo': 0.5,      # Emphasize tempo
            'loudness': 0.1,
            'rhythm': 0.2,
            'melody': 0.1,
            'structure': 0.1
        }
    )
    
    melody_focused_analyzer = ComprehensiveSimilarityAnalyzer(
        spatial_weights={
            'tempo': 0.1,
            'loudness': 0.1,
            'rhythm': 0.2,
            'melody': 0.5,     # Emphasize melody
            'structure': 0.1
        }
    )
    
    file1 = "Themes/a/a1.thm"
    file2 = "Themes/a/a2.thm"
    
    try:
        print(f"📁 Comparing: {file1} vs {file2}")
        
        # Tempo-focused analysis
        tempo_result = tempo_focused_analyzer.analyze_similarity(file1, file2, "spatial")
        print(f"\n🎵 Tempo-Focused Analysis:")
        print(f"  Overall Similarity: {tempo_result.overall_similarity:.3f}")
        print(f"  Tempo Similarity: {tempo_result.tempo_similarity:.3f}")
        
        # Melody-focused analysis
        melody_result = melody_focused_analyzer.analyze_similarity(file1, file2, "spatial")
        print(f"\n🎼 Melody-Focused Analysis:")
        print(f"  Overall Similarity: {melody_result.overall_similarity:.3f}")
        print(f"  Melodic Similarity: {melody_result.melodic_similarity:.3f}")
        
        # Compare results
        print(f"\n📊 Comparison:")
        print(f"  Tempo-focused similarity: {tempo_result.overall_similarity:.3f}")
        print(f"  Melody-focused similarity: {melody_result.overall_similarity:.3f}")
        print(f"  Difference: {abs(tempo_result.overall_similarity - melody_result.overall_similarity):.3f}")
        
        return {
            'tempo_focused': tempo_result,
            'melody_focused': melody_result
        }
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return {}


def example_similarity_statistics():
    """Example: Calculate similarity statistics for a dataset."""
    print("\n🎵 Example: Similarity Statistics")
    print("=" * 50)
    
    # This would typically load from saved analysis results
    # For demo purposes, we'll show the structure
    
    print("📊 Similarity Statistics Structure:")
    print("  - mean_similarity: Average similarity across all pairs")
    print("  - max_similarity: Highest similarity found")
    print("  - min_similarity: Lowest similarity found")
    print("  - similarity_variance: Variance in similarity scores")
    print("  - total_pairs: Number of pairs analyzed")
    print("  - analysis_type: Type of analysis performed")
    
    print("\n💡 To get actual statistics:")
    print("  1. Load a dataset of MusicFeatures")
    print("  2. Call analyzer.get_similarity_statistics(features_list)")
    print("  3. Specify analysis_type ('spatial', 'alignment', 'segment', 'comprehensive')")
    
    # Example of what the statistics would look like
    example_stats = {
        'mean_similarity': 0.45,
        'max_similarity': 0.89,
        'min_similarity': 0.12,
        'similarity_variance': 0.08,
        'total_pairs': 10,
        'analysis_type': 'comprehensive'
    }
    
    print(f"\n📈 Example Statistics:")
    for key, value in example_stats.items():
        print(f"  {key}: {value}")


def main():
    """Run all similarity examples."""
    print("🎵 ScoreSense - Comprehensive Similarity Analysis Examples")
    print("=" * 70)
    
    # Run examples
    basic_result = example_basic_similarity()
    segments = example_segment_extraction()
    segment_comparison = example_specific_segment_comparison()
    similar_pieces = example_find_similar_pieces()
    analysis_comparison = example_different_analysis_types()
    custom_weights = example_custom_weights()
    example_similarity_statistics()
    
    print("\n🎉 All Examples Completed!")
    print("\n💡 Key Features Demonstrated:")
    print("  ✅ Basic similarity analysis with comprehensive metrics")
    print("  ✅ Segment extraction and analysis")
    print("  ✅ Specific segment comparison")
    print("  ✅ Finding similar pieces in datasets")
    print("  ✅ Multiple analysis types comparison")
    print("  ✅ Custom weight configuration")
    print("  ✅ Spatial distance calculations")
    print("  ✅ Alignment-based similarity")
    print("  ✅ Tempo and loudness similarity")
    print("  ✅ Structural similarity analysis")
    
    print("\n🔧 Usage Tips:")
    print("  - Use 'comprehensive' analysis for best results")
    print("  - Adjust weights based on your similarity criteria")
    print("  - Use segment analysis for detailed melodic comparison")
    print("  - Combine multiple analysis types for robust results")
    print("  - Consider confidence scores when interpreting results")


if __name__ == "__main__":
    main()
