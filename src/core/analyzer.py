"""
Main music analyzer with efficient batch processing and parallel execution.
"""

import time
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
import multiprocessing as mp

from .data_models import MusicFeatures, AnalysisConfig, AnalysisResults
from .parser import KernParser
from .feature_extractor import FeatureRegistry, AdvancedFeatureExtractor
from .comprehensive_similarity import ComprehensiveSimilarityAnalyzer


class MusicAnalyzer:
    """Main analyzer class with efficient batch processing."""
    
    def __init__(self, themes_dir: str, config: Optional[AnalysisConfig] = None):
        self.themes_dir = Path(themes_dir)
        self.config = config or AnalysisConfig()
        self.parser = KernParser(self.config)
        self.feature_registry = FeatureRegistry()
        self.advanced_extractor = AdvancedFeatureExtractor(self.feature_registry)
        self.similarity_analyzer = ComprehensiveSimilarityAnalyzer()
        self.features_list: List[MusicFeatures] = []
        
    def analyze_all_files(self, progress_callback: Optional[callable] = None) -> List[MusicFeatures]:
        """Analyze all .thm files with efficient batch processing."""
        print(f"🎵 Analyzing music files in {self.themes_dir}")
        
        # Find all .thm files
        thm_files = list(self.themes_dir.rglob("*.thm"))
        print(f"📁 Found {len(thm_files)} music files")
        
        if not thm_files:
            print("❌ No .thm files found")
            return []
        
        # Process files in batches
        self.features_list = []
        batch_size = self.config.batch_size
        total_batches = (len(thm_files) + batch_size - 1) // batch_size
        
        for batch_idx in range(total_batches):
            start_idx = batch_idx * batch_size
            end_idx = min(start_idx + batch_size, len(thm_files))
            batch_files = thm_files[start_idx:end_idx]
            
            print(f"🔄 Processing batch {batch_idx + 1}/{total_batches} ({len(batch_files)} files)")
            
            # Process batch
            batch_features = self._process_batch(batch_files)
            self.features_list.extend(batch_features)
            
            if progress_callback:
                progress_callback(len(self.features_list), len(thm_files))
        
        print(f"✅ Successfully analyzed {len(self.features_list)} files")
        return self.features_list
    
    def _process_batch(self, file_paths: List[Path]) -> List[MusicFeatures]:
        """Process a batch of files efficiently."""
        if self.config.max_workers <= 1:
            # Sequential processing
            return [self._process_single_file(path) for path in file_paths]
        else:
            # Parallel processing
            return self._process_batch_parallel(file_paths)
    
    def _process_batch_parallel(self, file_paths: List[Path]) -> List[MusicFeatures]:
        """Process batch in parallel."""
        features = []
        
        with ThreadPoolExecutor(max_workers=self.config.max_workers) as executor:
            # Submit all tasks
            future_to_path = {
                executor.submit(self._process_single_file, path): path 
                for path in file_paths
            }
            
            # Collect results
            for future in as_completed(future_to_path):
                try:
                    feature = future.result()
                    features.append(feature)
                except Exception as e:
                    path = future_to_path[future]
                    print(f"❌ Error processing {path}: {e}")
                    # Create error feature
                    features.append(MusicFeatures(
                        file_path=str(path),
                        file_id=path.stem,
                        processing_errors=[str(e)]
                    ))
        
        return features
    
    def _process_single_file(self, file_path: Path) -> MusicFeatures:
        """Process a single file."""
        try:
            return self.parser.parse_file(str(file_path))
        except Exception as e:
            return MusicFeatures(
                file_path=str(file_path),
                file_id=file_path.stem,
                processing_errors=[str(e)]
            )
    
    def normalize_features(self) -> Dict[str, Any]:
        """Normalize features across all examples."""
        if not self.features_list:
            return {}
        
        print("🔄 Normalizing features...")
        
        # Extract numerical features
        feature_vectors = []
        valid_features = []
        
        for features in self.features_list:
            if not features.processing_errors:
                feature_vectors.append(features.get_feature_vector())
                valid_features.append(features)
        
        if not feature_vectors:
            print("❌ No valid features to normalize")
            return {}
        
        # Calculate normalization statistics
        import statistics
        feature_names = valid_features[0].get_feature_names()
        normalization_stats = {}
        
        for i, feature_name in enumerate(feature_names):
            values = [vec[i] for vec in feature_vectors]
            normalization_stats[feature_name] = {
                'mean': statistics.mean(values),
                'std': statistics.stdev(values) if len(values) > 1 else 0.0,
                'min': min(values),
                'max': max(values)
            }
        
        # Apply normalization
        if self.config.normalize_features:
            self._apply_normalization(valid_features, normalization_stats)
        
        print(f"✅ Normalization completed for {len(valid_features)} files")
        return normalization_stats
    
    def _apply_normalization(self, features_list: List[MusicFeatures], stats: Dict[str, Any]):
        """Apply normalization to features."""
        for features in features_list:
            feature_vector = features.get_feature_vector()
            feature_names = features.get_feature_names()
            
            for i, name in enumerate(feature_names):
                if name in stats:
                    mean = stats[name]['mean']
                    std = stats[name]['std']
                    
                    if self.config.normalization_method == "z_score":
                        normalized_value = (feature_vector[i] - mean) / max(std, 0.001)
                    elif self.config.normalization_method == "min_max":
                        min_val = stats[name]['min']
                        max_val = stats[name]['max']
                        normalized_value = (feature_vector[i] - min_val) / max(max_val - min_val, 0.001)
                    else:
                        normalized_value = feature_vector[i]
                    
                    # Update the feature
                    setattr(features, name, normalized_value)
    
    def get_similar_pieces(self, target_features: MusicFeatures, top_k: int = 5) -> List[Tuple[MusicFeatures, float]]:
        """Find similar pieces using feature similarity."""
        if not self.features_list:
            return []
        
        similarities = []
        target_vector = target_features.get_feature_vector()
        
        for features in self.features_list:
            if features.file_path == target_features.file_path or features.processing_errors:
                continue
            
            # Calculate similarity
            feature_vector = features.get_feature_vector()
            similarity = self._calculate_similarity(target_vector, feature_vector)
            similarities.append((features, similarity))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def _calculate_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between feature vectors."""
        if len(vec1) != len(vec2):
            return 0.0
        
        # Calculate cosine similarity
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = sum(a * a for a in vec1) ** 0.5
        norm2 = sum(b * b for b in vec2) ** 0.5
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def save_results(self, output_file: str = "music_analysis_results.json") -> None:
        """Save analysis results to file."""
        if not self.features_list:
            print("❌ No results to save")
            return
        
        # Create results object
        results = AnalysisResults(
            features=self.features_list,
            normalization_stats=self.normalize_features(),
            processing_stats=self._get_processing_stats(),
            config=self.config
        )
        
        # Save to file
        results.save(output_file)
        print(f"💾 Results saved to {output_file}")
    
    def _get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics."""
        if not self.features_list:
            return {}
        
        total_files = len(self.features_list)
        successful_files = len([f for f in self.features_list if not f.processing_errors])
        failed_files = total_files - successful_files
        
        extraction_times = [f.extraction_time for f in self.features_list if f.extraction_time > 0]
        avg_extraction_time = sum(extraction_times) / len(extraction_times) if extraction_times else 0
        
        return {
            'total_files': total_files,
            'successful_files': successful_files,
            'failed_files': failed_files,
            'success_rate': successful_files / total_files if total_files > 0 else 0,
            'average_extraction_time': avg_extraction_time,
            'total_processing_time': sum(extraction_times)
        }
    
    def load_results(self, input_file: str) -> AnalysisResults:
        """Load analysis results from file."""
        return AnalysisResults.load(input_file)
    
    def get_summary_statistics(self) -> Dict[str, Any]:
        """Get summary statistics of the analysis."""
        if not self.features_list:
            return {}
        
        # Basic statistics
        composers = [f.composer for f in self.features_list if not f.processing_errors]
        keys = [f.key_signature for f in self.features_list if not f.processing_errors]
        times = [f.time_signature for f in self.features_list if not f.processing_errors]
        
        # Feature statistics
        tempos = [f.tempo_estimate for f in self.features_list if not f.processing_errors]
        loudnesses = [f.average_loudness for f in self.features_list if not f.processing_errors]
        densities = [f.note_density for f in self.features_list if not f.processing_errors]
        ranges = [f.melodic_range for f in self.features_list if not f.processing_errors]
        
        return {
            'total_files': len(self.features_list),
            'successful_files': len([f for f in self.features_list if not f.processing_errors]),
            'unique_composers': len(set(composers)),
            'composers': list(set(composers)),
            'key_signatures': list(set(keys)),
            'time_signatures': list(set(times)),
            'tempo_range': [min(tempos), max(tempos)] if tempos else [0, 0],
            'loudness_range': [min(loudnesses), max(loudnesses)] if loudnesses else [0, 0],
            'note_density_range': [min(densities), max(densities)] if densities else [0, 0],
            'melodic_range_stats': [min(ranges), max(ranges)] if ranges else [0, 0]
        }
    
    def find_similar_pieces(self, target_file: str, top_k: int = 5, 
                           analysis_type: str = "comprehensive") -> List[Tuple[MusicFeatures, Dict[str, Any]]]:
        """Find pieces most similar to a target piece."""
        if not self.features_list:
            print("❌ No features available. Run analyze_all_files() first.")
            return []
        
        # Find target features
        target_features = None
        for features in self.features_list:
            if features.file_path == target_file or features.file_id in target_file:
                target_features = features
                break
        
        if not target_features:
            print(f"❌ Target file not found: {target_file}")
            return []
        
        # Get candidates (all other features)
        candidates = [f for f in self.features_list if f.file_path != target_features.file_path]
        
        if not candidates:
            print("❌ No candidate pieces found")
            return []
        
        print(f"🔍 Finding {top_k} most similar pieces to {target_features.file_id}")
        print(f"📊 Analyzing {len(candidates)} candidates using {analysis_type} analysis")
        
        # Find similar pieces
        similar_pieces = self.similarity_analyzer.find_most_similar(
            target_features, candidates, analysis_type, top_k
        )
        
        # Format results
        results = []
        for i, (features, similarity_result) in enumerate(similar_pieces, 1):
            result_data = {
                'rank': i,
                'file_id': features.file_id,
                'composer': features.composer,
                'title': features.title,
                'overall_similarity': similarity_result.overall_similarity,
                'confidence': similarity_result.confidence_score,
                'similarity_breakdown': similarity_result.similarity_breakdown
            }
            results.append((features, result_data))
        
        return results
    
    def compare_pieces(self, file1: str, file2: str, 
                      analysis_type: str = "comprehensive") -> Dict[str, Any]:
        """Compare two specific pieces."""
        if not self.features_list:
            print("❌ No features available. Run analyze_all_files() first.")
            return {}
        
        # Find features for both files
        features1 = None
        features2 = None
        
        for features in self.features_list:
            if features.file_path == file1 or features.file_id in file1:
                features1 = features
            if features.file_path == file2 or features.file_id in file2:
                features2 = features
        
        if not features1:
            print(f"❌ File not found: {file1}")
            return {}
        if not features2:
            print(f"❌ File not found: {file2}")
            return {}
        
        print(f"🔍 Comparing: {features1.file_id} vs {features2.file_id}")
        
        # Analyze similarity
        similarity_result = self.similarity_analyzer.analyze_similarity(
            features1, features2, analysis_type
        )
        
        return {
            'file1': {
                'file_id': features1.file_id,
                'composer': features1.composer,
                'title': features1.title
            },
            'file2': {
                'file_id': features2.file_id,
                'composer': features2.composer,
                'title': features2.title
            },
            'overall_similarity': similarity_result.overall_similarity,
            'confidence': similarity_result.confidence_score,
            'analysis_method': similarity_result.analysis_method,
            'similarity_breakdown': similarity_result.similarity_breakdown
        }
    
    def compare_segments(self, file1: str, file2: str, 
                        start_note1: int, end_note1: int,
                        start_note2: int, end_note2: int) -> Dict[str, Any]:
        """Compare specific segments of two pieces."""
        print(f"🎼 Comparing segments:")
        print(f"  {file1}: Notes {start_note1}-{end_note1}")
        print(f"  {file2}: Notes {start_note2}-{end_note2}")
        
        try:
            similarity_result = self.similarity_analyzer.compare_segments(
                file1, file2, start_note1, end_note1, start_note2, end_note2
            )
            
            return {
                'file1': {'file_path': file1, 'segment': f"{start_note1}-{end_note1}"},
                'file2': {'file_path': file2, 'segment': f"{start_note2}-{end_note2}"},
                'overall_similarity': similarity_result.overall_similarity,
                'confidence': similarity_result.confidence_score,
                'analysis_method': similarity_result.analysis_method,
                'similarity_breakdown': similarity_result.similarity_breakdown
            }
        
        except Exception as e:
            print(f"❌ Error comparing segments: {e}")
            return {}
    
    def get_similarity_statistics(self, analysis_type: str = "comprehensive") -> Dict[str, Any]:
        """Get similarity statistics for the analyzed dataset."""
        if not self.features_list:
            print("❌ No features available. Run analyze_all_files() first.")
            return {}
        
        print(f"📊 Calculating similarity statistics using {analysis_type} analysis")
        
        try:
            stats = self.similarity_analyzer.get_similarity_statistics(
                self.features_list, analysis_type
            )
            
            return stats
        
        except Exception as e:
            print(f"❌ Error calculating similarity statistics: {e}")
            return {}
    
    def export_similarity_matrix(self, output_file: str, 
                               analysis_type: str = "spatial") -> None:
        """Export similarity matrix for all pairs of pieces."""
        if not self.features_list:
            print("❌ No features available. Run analyze_all_files() first.")
            return
        
        print(f"📊 Exporting similarity matrix using {analysis_type} analysis")
        print(f"💾 Output file: {output_file}")
        
        try:
            # Calculate similarity matrix
            n = len(self.features_list)
            matrix = []
            
            for i in range(n):
                row = []
                for j in range(n):
                    if i == j:
                        row.append(1.0)  # Self-similarity
                    else:
                        try:
                            result = self.similarity_analyzer.analyze_similarity(
                                self.features_list[i], self.features_list[j], analysis_type
                            )
                            row.append(result.overall_similarity)
                        except Exception as e:
                            print(f"Warning: Could not calculate similarity for pair {i}-{j}: {e}")
                            row.append(0.0)
                matrix.append(row)
            
            # Create export data
            export_data = {
                'analysis_type': analysis_type,
                'total_files': n,
                'file_ids': [f.file_id for f in self.features_list],
                'similarity_matrix': matrix,
                'metadata': {
                    'composers': [f.composer for f in self.features_list],
                    'titles': [f.title for f in self.features_list]
                }
            }
            
            # Save to file
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Similarity matrix exported to {output_file}")
        
        except Exception as e:
            print(f"❌ Error exporting similarity matrix: {e}")
