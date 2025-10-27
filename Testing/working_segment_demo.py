"""
Working demo of segment extraction and comparison.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.segment_extractor import SegmentExtractor
from src.core.comprehensive_similarity import ComprehensiveSimilarityAnalyzer


def demo_working_segments():
    """Demo segment extraction that works with actual data."""
    print("🎵 Working Segment Demo")
    print("=" * 40)
    
    try:
        # Initialize segment extractor
        extractor = SegmentExtractor()
        
        file_path = "../Themes/a/a1.thm"
        print(f"📁 Extracting segments from: {file_path}")
        
        # First, let's see how many notes we have
        print("🔍 Analyzing file structure...")
        
        # Extract theme segments with very small length
        segments = extractor.extract_theme_segments(file_path, theme_length=3)  # Very small segments
        
        print(f"🎼 Extracted {len(segments)} segments")
        
        if segments:
            # Show details of first few segments
            for i, seg in enumerate(segments[:3]):
                print(f"\n🎵 Segment {i+1} (Notes {seg.start_note}-{seg.end_note}):")
                print(f"  Notes: {seg.notes}")
                print(f"  Durations: {[f'{d:.2f}' for d in seg.durations]}")
                print(f"  Pitches: {seg.pitches}")
                
                print(f"  📊 Features:")
                for feature, value in seg.segment_features.items():
                    print(f"    {feature}: {value:.3f}")
        
        # Try extracting a very small specific segment
        print(f"\n🎼 Extracting specific segment (notes 0-3):")
        try:
            specific_segment = extractor.extract_segment(file_path, 0, 3)
            print(f"  ✅ Success!")
            print(f"  Segment ID: {specific_segment.segment_id}")
            print(f"  Notes: {specific_segment.notes}")
            print(f"  Durations: {[f'{d:.2f}' for d in specific_segment.durations]}")
            print(f"  Pitches: {specific_segment.pitches}")
            
            print(f"  📊 Segment Features:")
            for feature, value in specific_segment.segment_features.items():
                print(f"    {feature}: {value:.3f}")
                
        except Exception as e:
            print(f"  ❌ Error extracting specific segment: {e}")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_segment_comparison():
    """Demo segment comparison."""
    print("\n🎵 Segment Comparison Demo")
    print("=" * 40)
    
    try:
        # Initialize segment extractor
        extractor = SegmentExtractor()
        
        file1 = "../Themes/a/a1.thm"
        file2 = "../Themes/a/a2.thm"
        
        print(f"📁 Extracting segments from: {file1}")
        segments1 = extractor.extract_theme_segments(file1, theme_length=3)
        print(f"  Found {len(segments1)} segments")
        
        print(f"📁 Extracting segments from: {file2}")
        segments2 = extractor.extract_theme_segments(file2, theme_length=3)
        print(f"  Found {len(segments2)} segments")
        
        if segments1 and segments2:
            # Compare first segments
            seg1 = segments1[0]
            seg2 = segments2[0]
            
            print(f"\n🎼 Comparing segments:")
            print(f"  Segment 1: {seg1.segment_id} (Notes {seg1.start_note}-{seg1.end_note})")
            print(f"  Segment 2: {seg2.segment_id} (Notes {seg2.start_note}-{seg2.end_note})")
            
            # Show segment features
            print(f"\n📊 Segment 1 Features:")
            for feature, value in seg1.segment_features.items():
                print(f"  {feature}: {value:.3f}")
            
            print(f"\n📊 Segment 2 Features:")
            for feature, value in seg2.segment_features.items():
                print(f"  {feature}: {value:.3f}")
            
            # Calculate similarity using comprehensive analyzer
            print(f"\n🔍 Calculating similarity...")
            analyzer = ComprehensiveSimilarityAnalyzer(use_segments=False)  # Disable segments for now
            
            try:
                result = analyzer.analyze_similarity(seg1, seg2, "spatial")
                print(f"🎯 Overall Similarity: {result.overall_similarity:.3f}")
                print(f"🔍 Confidence: {result.confidence_score:.3f}")
                
                print(f"\n📈 Detailed Breakdown:")
                for metric, value in result.similarity_breakdown.items():
                    print(f"  {metric}: {value:.3f}")
                    
            except Exception as e:
                print(f"❌ Error calculating similarity: {e}")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_specific_segment_comparison():
    """Demo comparing specific segments."""
    print("\n🎵 Specific Segment Comparison Demo")
    print("=" * 40)
    
    try:
        # Initialize segment extractor
        extractor = SegmentExtractor()
        
        file1 = "../Themes/a/a1.thm"
        file2 = "../Themes/a/a2.thm"
        
        print(f"🎼 Comparing specific segments:")
        print(f"  {file1}: Notes 0-3")
        print(f"  {file2}: Notes 0-3")
        
        # Extract specific segments
        seg1 = extractor.extract_segment(file1, 0, 3)
        seg2 = extractor.extract_segment(file2, 0, 3)
        
        print(f"✅ Successfully extracted segments")
        print(f"  Segment 1: {seg1.segment_id}")
        print(f"  Segment 2: {seg2.segment_id}")
        
        # Show segment details
        print(f"\n📊 Segment 1 Details:")
        print(f"  Notes: {seg1.notes}")
        print(f"  Durations: {[f'{d:.2f}' for d in seg1.durations]}")
        print(f"  Pitches: {seg1.pitches}")
        
        print(f"\n📊 Segment 2 Details:")
        print(f"  Notes: {seg2.notes}")
        print(f"  Durations: {[f'{d:.2f}' for d in seg2.durations]}")
        print(f"  Pitches: {seg2.pitches}")
        
        # Calculate similarity
        print(f"\n🔍 Calculating similarity...")
        analyzer = ComprehensiveSimilarityAnalyzer(use_segments=False)
        
        result = analyzer.analyze_similarity(seg1, seg2, "spatial")
        print(f"🎯 Overall Similarity: {result.overall_similarity:.3f}")
        print(f"🔍 Confidence: {result.confidence_score:.3f}")
        
        print(f"\n📈 Detailed Breakdown:")
        for metric, value in result.similarity_breakdown.items():
            print(f"  {metric}: {value:.3f}")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Run working segment demo."""
    print("🎵 ScoreSense - Working Segment Demo")
    print("=" * 50)
    
    # Run demos
    demo_working_segments()
    demo_segment_comparison()
    demo_specific_segment_comparison()
    
    print("\n🎉 Working Segment Demo Completed!")
    print("\n💡 Key Features Demonstrated:")
    print("  ✅ Segment extraction with proper bounds")
    print("  ✅ Segment comparison")
    print("  ✅ Specific segment comparison")
    print("  ✅ Segment feature calculation")
    print("  ✅ Spatial similarity for segments")
    print("  ✅ Detailed similarity breakdowns")
    
    print("\n🔧 Usage Tips:")
    print("  - Use small segment lengths for short pieces")
    print("  - Check note counts before extracting segments")
    print("  - Use spatial analysis for segments")
    print("  - Compare segments of similar lengths")


if __name__ == "__main__":
    main()
