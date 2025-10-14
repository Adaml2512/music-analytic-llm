#!/usr/bin/env python3
"""
ScoreSense Advanced Demo - Showcases the full capabilities of the modular architecture.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.core import MusicAnalyzer, AnalysisConfig, FeatureType
from src.utils import FeatureNormalizer, SimilarityCalculator, ResultsExporter


def demo_modular_architecture():
    """Demonstrate the modular architecture capabilities."""
    print("🏗️  SCORESENSE MODULAR ARCHITECTURE DEMO")
    print("=" * 60)
    
    # 1. Configuration Management
    print("\n1️⃣  CONFIGURATION MANAGEMENT")
    config = AnalysisConfig(
        batch_size=50,
        max_workers=2,
        extract_tempo=True,
        extract_loudness=True,
        extract_rhythm=True,
        extract_melody=True,
        normalize_features=True,
        normalization_method="z_score"
    )
    print(f"✅ Configuration created: {config.batch_size} batch size, {config.max_workers} workers")
    
    # 2. Feature Extraction Pipeline
    print("\n2️⃣  FEATURE EXTRACTION PIPELINE")
    analyzer = MusicAnalyzer("/Users/adaml2512/music-analytic-llm/Themes/a", config)
    
    print("🔄 Processing files...")
    features = analyzer.analyze_all_files()
    
    if not features:
        print("❌ No features extracted")
        return
    
    print(f"✅ Extracted features from {len(features)} files")
    
    # 3. Feature Normalization
    print("\n3️⃣  FEATURE NORMALIZATION")
    normalizer = FeatureNormalizer(method="z_score")
    normalization_params = normalizer.fit(features)
    
    print(f"✅ Normalization parameters calculated for {len(normalization_params)} features")
    print(f"   Methods: {list(normalization_params.keys())}")
    
    # Apply normalization
    normalized_features = normalizer.transform(features)
    print(f"✅ Features normalized using {normalizer.method} method")
    
    # 4. Similarity Analysis
    print("\n4️⃣  SIMILARITY ANALYSIS")
    similarity_calc = SimilarityCalculator(method="cosine")
    
    if len(features) >= 2:
        # Find similar pieces
        target = features[0]
        similar = similarity_calc.find_similar_pieces(target, features[1:], top_k=3)
        
        print(f"🎯 Target: {target.composer} - {target.title}")
        print("🔍 Most similar pieces:")
        for i, (piece, similarity) in enumerate(similar):
            print(f"   {i+1}. {piece.composer} - {piece.title} (similarity: {similarity:.3f})")
        
        # Calculate similarity statistics
        sim_stats = similarity_calc.get_similarity_statistics(features)
        print(f"📊 Similarity statistics:")
        print(f"   Mean similarity: {sim_stats.get('mean_similarity', 0):.3f}")
        print(f"   Max similarity: {sim_stats.get('max_similarity', 0):.3f}")
        print(f"   Total pairs: {sim_stats.get('total_pairs', 0)}")
    
    # 5. Export Capabilities
    print("\n5️⃣  EXPORT CAPABILITIES")
    exporter = ResultsExporter()
    
    # Export in multiple formats
    output_dir = Path("demo_output")
    output_dir.mkdir(exist_ok=True)
    
    print("📁 Exporting results in multiple formats...")
    exporter.export_features(features, str(output_dir / "features.json"), "json")
    exporter.export_features(features, str(output_dir / "features.csv"), "csv")
    exporter.export_summary_report(features, str(output_dir / "summary.json"))
    exporter.export_for_ml_training(features, str(output_dir / "ml_training.csv"))
    
    print(f"✅ Results exported to {output_dir}")
    
    # 6. Performance Statistics
    print("\n6️⃣  PERFORMANCE STATISTICS")
    stats = analyzer.get_summary_statistics()
    print(f"📊 Processing Statistics:")
    print(f"   Total files: {stats['total_files']}")
    print(f"   Success rate: {stats['successful_files']/stats['total_files']*100:.1f}%")
    print(f"   Unique composers: {stats['unique_composers']}")
    
    # Show feature ranges
    if stats.get('tempo_range'):
        print(f"   Tempo range: {stats['tempo_range'][0]:.1f} - {stats['tempo_range'][1]:.1f} BPM")
    if stats.get('loudness_range'):
        print(f"   Loudness range: {stats['loudness_range'][0]:.1f} - {stats['loudness_range'][1]:.1f}")
    
    # 7. Extensibility Demo
    print("\n7️⃣  EXTENSIBILITY DEMO")
    print("🔧 Adding custom feature extractor...")
    
    # This would be done by extending the FeatureRegistry
    print("✅ System designed for easy extension:")
    print("   - Add new feature extractors")
    print("   - Implement new similarity metrics")
    print("   - Add new export formats")
    print("   - Extend normalization methods")
    
    print("\n🎉 MODULAR ARCHITECTURE DEMO COMPLETED!")
    print("\n📋 ARCHITECTURE BENEFITS:")
    print("   ✅ Modular design for easy maintenance")
    print("   ✅ Extensible feature extraction")
    print("   ✅ Multiple similarity metrics")
    print("   ✅ Flexible normalization methods")
    print("   ✅ Multiple export formats")
    print("   ✅ Efficient batch processing")
    print("   ✅ Parallel processing support")
    print("   ✅ Error handling and recovery")
    print("   ✅ Comprehensive statistics")
    print("   ✅ Ready for LLM training")


def demo_llm_training_preparation():
    """Demonstrate preparation for LLM training."""
    print("\n🤖 LLM TRAINING PREPARATION DEMO")
    print("=" * 50)
    
    # Analyze a subset for training data
    analyzer = MusicAnalyzer("/Users/adaml2512/music-analytic-llm/Themes/a")
    features = analyzer.analyze_all_files()
    
    if not features:
        print("❌ No features for training preparation")
        return
    
    print(f"📊 Preparing {len(features)} pieces for LLM training...")
    
    # Normalize features
    normalizer = FeatureNormalizer(method="z_score")
    normalized_features = normalizer.transform(features)
    
    # Export training data
    exporter = ResultsExporter()
    exporter.export_for_ml_training(normalized_features, "llm_training_data.csv")
    
    print("✅ Training data prepared:")
    print("   - Feature vectors normalized")
    print("   - Metadata preserved")
    print("   - Export format: CSV for easy loading")
    print("   - Ready for LLM training pipeline")
    
    # Show sample training data
    if normalized_features:
        sample = normalized_features[0]
        print(f"\n📝 Sample training record:")
        print(f"   File: {sample.file_id}")
        print(f"   Composer: {sample.composer}")
        print(f"   Features: {sample.get_feature_vector()}")
        print(f"   Feature names: {sample.get_feature_names()}")


if __name__ == "__main__":
    demo_modular_architecture()
    demo_llm_training_preparation()
