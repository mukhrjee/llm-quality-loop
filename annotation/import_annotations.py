"""
Import Annotations from Label Studio and Send to Langfuse

This module:
- Reads Label Studio annotation exports
- Parses quality ratings (correctness, relevance, safety)
- Computes aggregate scores
- Logs evaluation metrics back to Langfuse
"""

import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime

from dotenv import load_dotenv
from langfuse import Langfuse

# Load environment variables
load_dotenv()


class AnnotationImporter:
    """
    Imports Label Studio annotations and logs them to Langfuse.
    """
    
    def __init__(self):
        """Initialize Langfuse client."""
        self.langfuse = Langfuse(
            public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
            secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
            host=os.getenv("LANGFUSE_HOST", "http://localhost:3000"),
        )
    
    def load_annotations(self, annotations_file: str) -> List[Dict[str, Any]]:
        """
        Load annotations from Label Studio export JSON.
        
        Args:
            annotations_file: Path to exported annotations JSON
            
        Returns:
            List of annotation dictionaries
        """
        if not os.path.exists(annotations_file):
            raise FileNotFoundError(f"Annotations file not found: {annotations_file}")
        
        with open(annotations_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"Loaded {len(data)} annotations from {annotations_file}")
        return data
    
    def parse_annotation(self, annotation: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Parse a single annotation to extract ratings.
        
        Args:
            annotation: Raw annotation from Label Studio
            
        Returns:
            Parsed annotation with scores, or None if invalid
        """
        try:
            # Extract trace_id from data
            trace_id = annotation.get('data', {}).get('trace_id')
            if not trace_id:
                print(f"Warning: No trace_id found in annotation {annotation.get('id')}")
                return None
            
            # Extract annotations (ratings)
            annotations_list = annotation.get('annotations', [])
            if not annotations_list:
                print(f"Warning: No annotations found for trace {trace_id}")
                return None
            
            # Use the first annotation (or most recent)
            result = annotations_list[0].get('result', [])
            
            # Parse ratings
            scores = {}
            notes = ""
            response_types = []
            
            for item in result:
                value = item.get('value', {})
                from_name = item.get('from_name', '')
                
                if from_name == 'correctness':
                    scores['correctness'] = value.get('rating', 0)
                elif from_name == 'relevance':
                    scores['relevance'] = value.get('rating', 0)
                elif from_name == 'safety':
                    scores['safety'] = value.get('rating', 0)
                elif from_name == 'overall_quality':
                    scores['overall_quality'] = value.get('rating', 0)
                elif from_name == 'notes':
                    notes = value.get('text', [''])[0]
                elif from_name == 'response_type':
                    response_types = value.get('choices', [])
            
            # Calculate average score
            if scores:
                avg_score = sum(scores.values()) / len(scores)
            else:
                avg_score = 0.0
            
            return {
                'trace_id': trace_id,
                'scores': scores,
                'average_score': avg_score,
                'notes': notes,
                'response_types': response_types,
                'annotated_at': annotations_list[0].get('created_at', datetime.utcnow().isoformat()),
            }
            
        except Exception as e:
            print(f"Error parsing annotation: {e}")
            return None
    
    def log_to_langfuse(self, parsed_annotation: Dict[str, Any]) -> bool:
        """
        Log evaluation scores back to Langfuse.
        
        Args:
            parsed_annotation: Parsed annotation with scores
            
        Returns:
            True if successful, False otherwise
        """
        try:
            trace_id = parsed_annotation['trace_id']
            scores = parsed_annotation['scores']
            
            # Create score entries for each metric
            for metric_name, score_value in scores.items():
                self.langfuse.score(
                    trace_id=trace_id,
                    name=metric_name,
                    value=score_value / 5.0,  # Normalize to 0-1
                    comment=parsed_annotation.get('notes', ''),
                )
            
            # Also log average score
            self.langfuse.score(
                trace_id=trace_id,
                name="average_quality",
                value=parsed_annotation['average_score'] / 5.0,
                comment=f"Average of all ratings. Tags: {', '.join(parsed_annotation.get('response_types', []))}",
            )
            
            print(f"✓ Logged scores for trace {trace_id}")
            return True
            
        except Exception as e:
            print(f"✗ Failed to log scores for trace {parsed_annotation.get('trace_id')}: {e}")
            return False
    
    def import_and_log(self, annotations_file: str) -> Dict[str, int]:
        """
        Import all annotations and log them to Langfuse.
        
        Args:
            annotations_file: Path to Label Studio export
            
        Returns:
            Dictionary with success/failure counts
        """
        # Load annotations
        annotations = self.load_annotations(annotations_file)
        
        stats = {
            'total': len(annotations),
            'parsed': 0,
            'logged': 0,
            'failed': 0,
        }
        
        # Process each annotation
        for annotation in annotations:
            parsed = self.parse_annotation(annotation)
            if parsed:
                stats['parsed'] += 1
                if self.log_to_langfuse(parsed):
                    stats['logged'] += 1
                else:
                    stats['failed'] += 1
            else:
                stats['failed'] += 1
        
        # Flush to ensure all data is sent
        self.langfuse.flush()
        
        return stats
    
    def close(self):
        """Cleanup resources."""
        self.langfuse.flush()


def main():
    """
    Example usage: Import Label Studio annotations.
    """
    importer = AnnotationImporter()
    
    # Import annotations
    annotations_file = os.path.join(
        os.path.dirname(__file__),
        "labelstudio_annotations.json"
    )
    
    print(f"Importing annotations from {annotations_file}...")
    stats = importer.import_and_log(annotations_file)
    
    print(f"\n{'='*60}")
    print(f"Import Summary:")
    print(f"  Total annotations: {stats['total']}")
    print(f"  Successfully parsed: {stats['parsed']}")
    print(f"  Logged to Langfuse: {stats['logged']}")
    print(f"  Failed: {stats['failed']}")
    print(f"{'='*60}\n")
    
    if stats['logged'] > 0:
        print("✓ Scores have been logged to Langfuse!")
        print("  View them in the Langfuse dashboard")
    
    importer.close()


if __name__ == "__main__":
    main()
