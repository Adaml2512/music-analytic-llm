"""
Export utilities for analysis results in multiple formats.
"""

import json
import csv
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Optional
from ..core.data_models import MusicFeatures, AnalysisResults


class ResultsExporter:
    """Export analysis results in multiple formats."""
    
    def __init__(self):
        self.supported_formats = ['json', 'csv', 'excel', 'parquet']
    
    def export_features(self, features_list: List[MusicFeatures], 
                      output_path: str, 
                      format: str = 'json') -> None:
        """Export features to specified format."""
        if format not in self.supported_formats:
            raise ValueError(f"Unsupported format: {format}. Supported: {self.supported_formats}")
        
        if format == 'json':
            self._export_json(features_list, output_path)
        elif format == 'csv':
            self._export_csv(features_list, output_path)
        elif format == 'excel':
            self._export_excel(features_list, output_path)
        elif format == 'parquet':
            self._export_parquet(features_list, output_path)
    
    def _export_json(self, features_list: List[MusicFeatures], output_path: str) -> None:
        """Export to JSON format."""
        data = {
            'features': [f.to_dict() for f in features_list],
            'metadata': {
                'total_files': len(features_list),
                'successful_files': len([f for f in features_list if not f.processing_errors]),
                'export_format': 'json'
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _export_csv(self, features_list: List[MusicFeatures], output_path: str) -> None:
        """Export to CSV format."""
        if not features_list:
            return
        
        # Get all field names
        fieldnames = list(features_list[0].to_dict().keys())
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for features in features_list:
                row = features.to_dict()
                # Convert lists to strings for CSV
                for key, value in row.items():
                    if isinstance(value, list):
                        row[key] = '|'.join(map(str, value))
                writer.writerow(row)
    
    def _export_excel(self, features_list: List[MusicFeatures], output_path: str) -> None:
        """Export to Excel format."""
        if not features_list:
            return
        
        # Convert to DataFrame
        data = []
        for features in features_list:
            row = features.to_dict()
            # Convert lists to strings
            for key, value in row.items():
                if isinstance(value, list):
                    row[key] = '|'.join(map(str, value))
            data.append(row)
        
        df = pd.DataFrame(data)
        df.to_excel(output_path, index=False)
    
    def _export_parquet(self, features_list: List[MusicFeatures], output_path: str) -> None:
        """Export to Parquet format."""
        if not features_list:
            return
        
        # Convert to DataFrame
        data = []
        for features in features_list:
            row = features.to_dict()
            # Convert lists to strings
            for key, value in row.items():
                if isinstance(value, list):
                    row[key] = '|'.join(map(str, value))
            data.append(row)
        
        df = pd.DataFrame(data)
        df.to_parquet(output_path, index=False)
    
    def export_summary_report(self, features_list: List[MusicFeatures], 
                            output_path: str) -> None:
        """Export a summary report."""
        if not features_list:
            return
        
        # Calculate statistics
        successful_features = [f for f in features_list if not f.processing_errors]
        
        if not successful_features:
            report = {"error": "No successful features to analyze"}
        else:
            # Basic statistics
            composers = [f.composer for f in successful_features]
            keys = [f.key_signature for f in successful_features]
            times = [f.time_signature for f in successful_features]
            
            # Feature statistics
            tempos = [f.tempo_estimate for f in successful_features]
            loudnesses = [f.average_loudness for f in successful_features]
            densities = [f.note_density for f in successful_features]
            ranges = [f.melodic_range for f in successful_features]
            
            report = {
                "summary": {
                    "total_files": len(features_list),
                    "successful_files": len(successful_features),
                    "success_rate": len(successful_features) / len(features_list),
                    "unique_composers": len(set(composers)),
                    "unique_keys": len(set(keys)),
                    "unique_times": len(set(times))
                },
                "composers": list(set(composers)),
                "key_signatures": list(set(keys)),
                "time_signatures": list(set(times)),
                "feature_statistics": {
                    "tempo": {
                        "min": min(tempos),
                        "max": max(tempos),
                        "mean": sum(tempos) / len(tempos)
                    },
                    "loudness": {
                        "min": min(loudnesses),
                        "max": max(loudnesses),
                        "mean": sum(loudnesses) / len(loudnesses)
                    },
                    "note_density": {
                        "min": min(densities),
                        "max": max(densities),
                        "mean": sum(densities) / len(densities)
                    },
                    "melodic_range": {
                        "min": min(ranges),
                        "max": max(ranges),
                        "mean": sum(ranges) / len(ranges)
                    }
                }
            }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
    
    def export_for_ml_training(self, features_list: List[MusicFeatures], 
                             output_path: str) -> None:
        """Export features in format suitable for ML training."""
        if not features_list:
            return
        
        # Extract feature vectors and metadata
        training_data = []
        
        for features in features_list:
            if features.processing_errors:
                continue
            
            row = {
                'file_id': features.file_id,
                'composer': features.composer,
                'title': features.title,
                'key_signature': features.key_signature,
                'time_signature': features.time_signature
            }
            
            # Add feature vector
            feature_vector = features.get_feature_vector()
            feature_names = features.get_feature_names()
            
            for name, value in zip(feature_names, feature_vector):
                row[name] = value
            
            training_data.append(row)
        
        # Export as CSV for ML training
        if training_data:
            df = pd.DataFrame(training_data)
            df.to_csv(output_path, index=False)
    
    def export_similarity_matrix(self, features_list: List[MusicFeatures], 
                               similarity_matrix: List[List[float]], 
                               output_path: str) -> None:
        """Export similarity matrix."""
        if not features_list or not similarity_matrix:
            return
        
        # Create DataFrame with file IDs as index and columns
        file_ids = [f.file_id for f in features_list]
        df = pd.DataFrame(similarity_matrix, index=file_ids, columns=file_ids)
        df.to_csv(output_path)
