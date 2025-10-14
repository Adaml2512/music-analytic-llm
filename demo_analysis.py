#!/usr/bin/env python3
"""
ScoreSense Demo - Music Analysis and Similarity Detection
Demonstrates the music analysis capabilities for tempo, loudness, and structural features.
"""

import sys
import json
from pathlib import Path
from music_analyzer import MusicAnalyzer, KernParser


def demo_single_file_analysis():
    """Demonstrate analysis of a single music file"""
    print("=== SINGLE FILE ANALYSIS DEMO ===")
    
    parser = KernParser()
    test_file = "/Users/adaml2512/music-analytic-llm/Themes/a/a1.thm"
    
    print(f"Analyzing: {test_file}")
    features = parser.parse_file(test_file)
    
    print(f"\n📊 EXTRACTED FEATURES:")
    print(f"  🎼 Composer: {features.composer}")
    print(f"  📝 Title: {features.title}")
    print(f"  🎵 Key Signature: {features.key_signature}")
    print(f"  ⏱️  Time Signature: {features.time_signature}")
    print(f"  🎯 Tempo Estimate: {features.tempo_estimate:.1f} BPM")
    print(f"  🔊 Average Loudness: {features.average_loudness:.2f}")
    print(f"  📈 Loudness Variance: {features.loudness_variance:.2f}")
    print(f"  🎶 Note Density: {features.note_density:.2f} notes/measure")
    print(f"  🎼 Melodic Range: {features.melodic_range:.1f} semitones")
    print(f"  🎵 Rhythmic Complexity: {features.rhythmic_complexity:.3f}")
    print(f"  🎚️  Dynamic Markings: {features.dynamic_markings}")
    print(f"  🎵 Note Durations: {len(features.note_durations)} total")
    print(f"  🎼 Pitch Classes: {len(features.pitch_classes)} unique")
    print(f"  🎵 Intervals: {len(features.intervals)} calculated")


def demo_batch_analysis():
    """Demonstrate batch analysis of multiple files"""
    print("\n=== BATCH ANALYSIS DEMO ===")
    
    # Analyze a small subset (just 'a' folder)
    analyzer = MusicAnalyzer("/Users/adaml2512/music-analytic-llm/Themes/a")
    print("Analyzing all files in Themes/a folder...")
    
    features = analyzer.analyze_all_files()
    
    if not features:
        print("❌ No features extracted")
        return
    
    print(f"\n✅ Successfully analyzed {len(features)} files")
    
    # Show statistics
    composers = [f.composer for f in features]
    unique_composers = list(set(composers))
    print(f"🎼 Unique composers: {len(unique_composers)}")
    print(f"📝 Sample composers: {unique_composers[:5]}")
    
    # Show tempo and loudness statistics
    tempos = [f.tempo_estimate for f in features]
    loudnesses = [f.average_loudness for f in features]
    note_densities = [f.note_density for f in features]
    melodic_ranges = [f.melodic_range for f in features]
    
    print(f"\n📊 STATISTICAL SUMMARY:")
    print(f"  🎯 Tempo range: {min(tempos):.1f} - {max(tempos):.1f} BPM")
    print(f"  🔊 Loudness range: {min(loudnesses):.1f} - {max(loudnesses):.1f}")
    print(f"  🎶 Note density range: {min(note_densities):.1f} - {max(note_densities):.1f}")
    print(f"  🎼 Melodic range: {min(melodic_ranges):.1f} - {max(melodic_ranges):.1f} semitones")
    
    # Show key and time signature distributions
    keys = [f.key_signature for f in features]
    times = [f.time_signature for f in features]
    
    from collections import Counter
    key_counts = Counter(keys)
    time_counts = Counter(times)
    
    print(f"\n🎵 KEY SIGNATURE DISTRIBUTION:")
    for key, count in key_counts.most_common(5):
        print(f"  {key}: {count} pieces")
    
    print(f"\n⏱️  TIME SIGNATURE DISTRIBUTION:")
    for time, count in time_counts.most_common(5):
        print(f"  {time}: {count} pieces")
    
    return analyzer, features


def demo_normalization(analyzer, features):
    """Demonstrate feature normalization"""
    print("\n=== FEATURE NORMALIZATION DEMO ===")
    
    print("Normalizing features across all examples...")
    norm_stats = analyzer.normalize_features()
    
    print(f"✅ Normalization completed for {norm_stats['total_files']} files")
    print(f"📊 Tempo statistics: mean={norm_stats['tempo_stats']['mean']:.1f}, std={norm_stats['tempo_stats']['std']:.1f}")
    print(f"📊 Loudness statistics: mean={norm_stats['loudness_stats']['mean']:.1f}, std={norm_stats['loudness_stats']['std']:.1f}")
    
    # Show normalized values for first few files
    print(f"\n📈 NORMALIZED FEATURES (first 3 files):")
    for i, f in enumerate(features[:3]):
        print(f"  File {i+1}: tempo={f.tempo_estimate:.3f}, loudness={f.average_loudness:.3f}")


def demo_similarity_search(analyzer, features):
    """Demonstrate similarity search functionality"""
    print("\n=== SIMILARITY SEARCH DEMO ===")
    
    if len(features) < 2:
        print("❌ Need at least 2 files for similarity search")
        return
    
    # Use the first file as target
    target = features[0]
    print(f"🎯 Target piece: {target.composer} - {target.title}")
    print(f"   Features: tempo={target.tempo_estimate:.1f}, loudness={target.average_loudness:.2f}")
    
    # Find similar pieces
    similar = analyzer.get_similar_pieces(target, top_k=5)
    
    print(f"\n🔍 TOP 5 SIMILAR PIECES:")
    for i, (piece, similarity) in enumerate(similar):
        print(f"  {i+1}. {piece.composer} - {piece.title}")
        print(f"     Similarity: {similarity:.3f}")
        print(f"     Features: tempo={piece.tempo_estimate:.1f}, loudness={piece.average_loudness:.2f}")


def demo_save_and_load():
    """Demonstrate saving and loading analysis results"""
    print("\n=== SAVE/LOAD DEMO ===")
    
    # Save results
    analyzer = MusicAnalyzer("/Users/adaml2512/music-analytic-llm/Themes/a")
    features = analyzer.analyze_all_files()
    
    if features:
        analyzer.normalize_features()
        analyzer.save_results("demo_results.json")
        print("✅ Results saved to demo_results.json")
        
        # Load and display summary
        with open("demo_results.json", 'r') as f:
            results = json.load(f)
        
        print(f"📁 Loaded results: {results['summary']['total_files']} files")
        print(f"🎼 Composers: {len(results['summary']['composers'])}")
        print(f"⏱️  Time signatures: {results['summary']['time_signatures']}")
        print(f"🎵 Key signatures: {results['summary']['key_signatures']}")


def main():
    """Run the complete demo"""
    print("🎵 ScoreSense Music Analysis Demo")
    print("=" * 50)
    
    try:
        # Demo 1: Single file analysis
        demo_single_file_analysis()
        
        # Demo 2: Batch analysis
        analyzer, features = demo_batch_analysis()
        
        if features:
            # Demo 3: Normalization
            demo_normalization(analyzer, features)
            
            # Demo 4: Similarity search
            demo_similarity_search(analyzer, features)
            
            # Demo 5: Save/load
            demo_save_and_load()
        
        print("\n🎉 Demo completed successfully!")
        print("\n📋 NEXT STEPS:")
        print("  1. Run full analysis on all themes: python3 music_analyzer.py")
        print("  2. Use the similarity search for music recommendation")
        print("  3. Train LLM with extracted features for pattern recognition")
        print("  4. Build web interface for interactive music analysis")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
