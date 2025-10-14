#!/usr/bin/env python3
"""
ScoreSense - Main entry point for music analysis system.
A modular, extensible system for symbolic music analysis and LLM training.
"""

import sys
import argparse
from pathlib import Path
from typing import Optional

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.core import MusicAnalyzer, AnalysisConfig
from src.utils import FeatureNormalizer, SimilarityCalculator, ResultsExporter


def main():
    """Main entry point for ScoreSense."""
    parser = argparse.ArgumentParser(description="ScoreSense Music Analysis System")
    parser.add_argument("--themes-dir", type=str, default="/Users/adaml2512/music-analytic-llm/Themes",
                       help="Path to themes directory")
    parser.add_argument("--output", type=str, default="results",
                       help="Output directory for results")
    parser.add_argument("--batch-size", type=int, default=100,
                       help="Batch size for processing")
    parser.add_argument("--max-workers", type=int, default=4,
                       help="Maximum number of parallel workers")
    parser.add_argument("--normalize", action="store_true", default=True,
                       help="Normalize features")
    parser.add_argument("--export-format", type=str, default="json",
                       choices=["json", "csv", "excel", "parquet"],
                       help="Export format")
    parser.add_argument("--demo", action="store_true",
                       help="Run demo analysis on subset")
    
    args = parser.parse_args()
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(exist_ok=True)
    
    # Create configuration
    config = AnalysisConfig(
        batch_size=args.batch_size,
        max_workers=args.max_workers,
        normalize_features=args.normalize,
        output_format=args.export_format
    )
    
    print("🎵 ScoreSense Music Analysis System")
    print("=" * 50)
    
    if args.demo:
        run_demo_analysis(args.themes_dir, output_dir, config)
    else:
        run_full_analysis(args.themes_dir, output_dir, config)


def run_demo_analysis(themes_dir: str, output_dir: Path, config: AnalysisConfig):
    """Run demo analysis on a subset of files."""
    print("🚀 Running demo analysis...")
    
    # Analyze just the 'a' folder for demo
    demo_dir = Path(themes_dir) / "a"
    analyzer = MusicAnalyzer(str(demo_dir), config)
    
    print(f"📁 Analyzing files in {demo_dir}")
    features = analyzer.analyze_all_files()
    
    if not features:
        print("❌ No features extracted")
        return
    
    print(f"✅ Successfully analyzed {len(features)} files")
    
    # Show statistics
    stats = analyzer.get_summary_statistics()
    print(f"\n📊 ANALYSIS SUMMARY:")
    print(f"  Total files: {stats['total_files']}")
    print(f"  Successful: {stats['successful_files']}")
    print(f"  Unique composers: {stats['unique_composers']}")
    print(f"  Key signatures: {stats['key_signatures']}")
    print(f"  Time signatures: {stats['time_signatures']}")
    
    # Normalize features
    if config.normalize_features:
        print("\n🔄 Normalizing features...")
        analyzer.normalize_features()
    
    # Save results
    output_file = output_dir / f"demo_results.{config.output_format}"
    analyzer.save_results(str(output_file))
    
    # Export additional formats
    exporter = ResultsExporter()
    exporter.export_summary_report(features, str(output_dir / "demo_summary.json"))
    exporter.export_for_ml_training(features, str(output_dir / "demo_ml_training.csv"))
    
    print(f"\n💾 Results saved to {output_dir}")
    print("🎉 Demo completed successfully!")


def run_full_analysis(themes_dir: str, output_dir: Path, config: AnalysisConfig):
    """Run full analysis on all themes."""
    print("🚀 Running full analysis...")
    
    analyzer = MusicAnalyzer(themes_dir, config)
    
    print(f"📁 Analyzing all files in {themes_dir}")
    features = analyzer.analyze_all_files()
    
    if not features:
        print("❌ No features extracted")
        return
    
    print(f"✅ Successfully analyzed {len(features)} files")
    
    # Show statistics
    stats = analyzer.get_summary_statistics()
    print(f"\n📊 ANALYSIS SUMMARY:")
    print(f"  Total files: {stats['total_files']}")
    print(f"  Successful: {stats['successful_files']}")
    print(f"  Success rate: {stats['successful_files']/stats['total_files']*100:.1f}%")
    print(f"  Unique composers: {stats['unique_composers']}")
    
    # Normalize features
    if config.normalize_features:
        print("\n🔄 Normalizing features...")
        analyzer.normalize_features()
    
    # Save results
    output_file = output_dir / f"full_results.{config.output_format}"
    analyzer.save_results(str(output_file))
    
    # Export additional formats
    exporter = ResultsExporter()
    exporter.export_summary_report(features, str(output_dir / "full_summary.json"))
    exporter.export_for_ml_training(features, str(output_dir / "full_ml_training.csv"))
    
    # Calculate similarity matrix for a subset (to avoid memory issues)
    if len(features) <= 1000:  # Only for manageable sizes
        print("\n🔍 Calculating similarity matrix...")
        similarity_calc = SimilarityCalculator()
        similarity_matrix = similarity_calc.calculate_similarity_matrix(features)
        exporter.export_similarity_matrix(features, similarity_matrix, 
                                        str(output_dir / "similarity_matrix.csv"))
    
    print(f"\n💾 Results saved to {output_dir}")
    print("🎉 Full analysis completed successfully!")


if __name__ == "__main__":
    main()
