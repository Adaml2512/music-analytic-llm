"""
Demo script showcasing the comprehensive similarity analysis capabilities.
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


def demo_basic_similarity():
    """Demo basic similarity analysis between two files."""
    print("🎵 Demo: Basic Similarity Analysis")
    print("=" * 50)
    
    # Initialize analyzer
    analyzer = ComprehensiveSimilarityAnalyzer()
    
    # Example file paths (adjust as needed)
    file1 = "Themes/a/a1.thm"
    file2 = "Themes/a/a2.thm"
    
    try:
        # Analyze similarity
        result = analyzer.analyze_similarity(file1, file2, "comprehensive")
        
        print(f"📁 File 1: {file1}")
        print(f"📁 File 2: {file2}")
        print(f"🎯 Overall Similarity: {result.overall_similarity:.3f}")
        print(f"🔍 Confidence Score: {result.confidence_score:.3f}")
        print(f"📊 Analysis Method: {result.analysis_method}")
        
        print("\n📈 Similarity Breakdown:")
        for metric, value in result.similarity_breakdown.items():
            print(f"  {metric}: {value:.3f}")
        
        if result.spatial_similarity:
            print(f"\n🌐 Spatial Distance: {result.spatial_similarity.spatial_distance:.3f}")
        
        if result.alignment_similarity:
            print(f"\n🎼 Alignment Details:")
            print(f"  Edit Distance: {result.alignment_similarity.edit_distance}")
            print(f"  Alignment Path Length: {len(result.alignment_similarity.alignment_path)}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_segment_comparison():
    """Demo segment-based comparison."""
    print("\n🎵 Demo: Segment Comparison")
    print("=" * 50)
    
    # Initialize extractor
    extractor = SegmentExtractor()
    
    try:
        # Extract segments from two files
        file1 = "Themes/a/a1.thm"
        file2 = "Themes/a/a2.thm"
        
        print(f"📁 Extracting segments from {file1}")
        segments1 = extractor.extract_theme_segments(file1, theme_length=8)
        print(f"  Found {len(segments1)} segments")
        
        print(f"📁 Extracting segments from {file2}")
        segments2 = extractor.extract_theme_segments(file2, theme_length=8)
        print(f"  Found {len(segments2)} segments")
        
        if segments1 and segments2:
            # Compare first segments
            seg1 = segments1[0]
            seg2 = segments2[0]
            
            print(f"\n🎼 Comparing segments:")
            print(f"  Segment 1: Notes {seg1.start_note}-{seg1.end_note}")
            print(f"  Segment 2: Notes {seg2.start_note}-{seg2.end_note}")
            
            # Show segment features
            print(f"\n📊 Segment 1 Features:")
            for feature, value in seg1.segment_features.items():
                print(f"  {feature}: {value:.3f}")
            
            print(f"\n📊 Segment 2 Features:")
            for feature, value in seg2.segment_features.items():
                print(f"  {feature}: {value:.3f}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_specific_segment_comparison():
    """Demo comparison of specific segments."""
    print("\n🎵 Demo: Specific Segment Comparison")
    print("=" * 50)
    
    analyzer = ComprehensiveSimilarityAnalyzer()
    
    try:
        # Compare specific segments (notes 5-20 from each file)
        file1 = "Themes/a/a1.thm"
        file2 = "Themes/a/a2.thm"
        
        result = analyzer.compare_segments(
            file1, file2,
            start_note1=5, end_note1=20,
            start_note2=5, end_note2=20
        )
        
        print(f"📁 Comparing segments:")
        print(f"  {file1}: Notes 5-20")
        print(f"  {file2}: Notes 5-20")
        print(f"🎯 Overall Similarity: {result.overall_similarity:.3f}")
        
        print("\n📈 Detailed Breakdown:")
        for metric, value in result.similarity_breakdown.items():
            print(f"  {metric}: {value:.3f}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_find_similar_pieces():
    """Demo finding similar pieces in a dataset."""
    print("\n🎵 Demo: Finding Similar Pieces")
    print("=" * 50)
    
    # Initialize analyzer
    analyzer = ComprehensiveSimilarityAnalyzer()
    
    try:
        # Load some features (you would typically load from saved results)
        # For demo, we'll use a few files
        files = [
            "Themes/a/a1.thm",
            "Themes/a/a2.thm", 
            "Themes/a/a3.thm"
        ]
        
        # Find most similar to first file
        target = files[0]
        candidates = files[1:]
        
        print(f"🎯 Finding pieces similar to: {target}")
        
        similar_pieces = analyzer.find_most_similar(
            target, candidates, 
            analysis_type="comprehensive", 
            top_k=2
        )
        
        print(f"\n🔍 Most similar pieces:")
        for i, (candidate, result) in enumerate(similar_pieces, 1):
            print(f"  {i}. {candidate}")
            print(f"     Similarity: {result.overall_similarity:.3f}")
            print(f"     Confidence: {result.confidence_score:.3f}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_different_analysis_types():
    """Demo different types of similarity analysis."""
    print("\n🎵 Demo: Different Analysis Types")
    print("=" * 50)
    
    analyzer = ComprehensiveSimilarityAnalyzer()
    
    file1 = "Themes/a/a1.thm"
    file2 = "Themes/a/a2.thm"
    
    analysis_types = ["spatial", "alignment", "segment", "comprehensive"]
    
    for analysis_type in analysis_types:
        try:
            print(f"\n🔍 {analysis_type.upper()} Analysis:")
            result = analyzer.analyze_similarity(file1, file2, analysis_type)
            
            print(f"  Overall Similarity: {result.overall_similarity:.3f}")
            print(f"  Confidence: {result.confidence_score:.3f}")
            
            # Show key metrics
            key_metrics = ['spatial_similarity', 'alignment_similarity', 'segment_similarity']
            for metric in key_metrics:
                if metric in result.similarity_breakdown:
                    print(f"  {metric}: {result.similarity_breakdown[metric]:.3f}")
        
        except Exception as e:
            print(f"  ❌ Error: {e}")


def demo_similarity_statistics():
    """Demo similarity statistics for a dataset."""
    print("\n🎵 Demo: Similarity Statistics")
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
    
    print("\n💡 To get actual statistics, load a dataset of MusicFeatures")
    print("   and call analyzer.get_similarity_statistics(features_list)")


def main():
    """Run all similarity demos."""
    print("🎵 ScoreSense - Comprehensive Similarity Analysis Demo")
    print("=" * 60)
    
    # Run demos
    demo_basic_similarity()
    demo_segment_comparison()
    demo_specific_segment_comparison()
    demo_find_similar_pieces()
    demo_different_analysis_types()
    demo_similarity_statistics()
    
    print("\n🎉 Demo completed!")
    print("\n💡 Key Features Demonstrated:")
    print("  ✅ Basic similarity analysis")
    print("  ✅ Segment extraction and comparison")
    print("  ✅ Specific segment comparison")
    print("  ✅ Finding similar pieces")
    print("  ✅ Multiple analysis types")
    print("  ✅ Spatial distance calculations")
    print("  ✅ Alignment-based similarity")
    print("  ✅ Tempo and loudness similarity")
    print("  ✅ Structural similarity analysis")


if __name__ == "__main__":
    main()
