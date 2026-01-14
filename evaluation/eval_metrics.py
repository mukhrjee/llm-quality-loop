"""
Evaluation Metrics Module

This module provides utilities for:
- Calculating aggregate quality scores
- Detecting quality drift over time
- Generating visualizations of quality trends
"""

import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from dotenv import load_dotenv
from langfuse import Langfuse

# Load environment variables
load_dotenv()


class QualityMetrics:
    """
    Analyzes and visualizes LLM quality metrics from Langfuse.
    """
    
    def __init__(self):
        """Initialize Langfuse client."""
        self.langfuse = Langfuse(
            public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
            secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
            host=os.getenv("LANGFUSE_HOST", "http://localhost:3000"),
        )
    
    def fetch_scores(
        self,
        limit: int = 100,
        name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Fetch evaluation scores from Langfuse.
        
        Args:
            limit: Maximum number of scores to fetch
            name: Filter by score name (e.g., 'correctness', 'relevance')
            
        Returns:
            List of score dictionaries
        """
        print(f"Fetching scores from Langfuse...")
        
        # Fetch scores using the correct API endpoint
        try:
            # Use the fetch_observations method with score filter
            # Or get all traces and extract scores from them
            all_scores = []
            page = 1
            
            while len(all_scores) < limit:
                # Fetch traces (scores are attached to traces)
                traces = self.langfuse.client.trace.list(
                    limit=min(50, limit),
                    page=page,
                )
                
                if not hasattr(traces, 'data') or not traces.data:
                    break
                
                # Extract scores from each trace
                for trace in traces.data:
                    try:
                        full_trace = self.langfuse.get_trace(trace.id)
                        trace_scores = getattr(full_trace, 'scores', [])
                        
                        for score in trace_scores:
                            if name is None or getattr(score, 'name', '') == name:
                                all_scores.append(score)
                                
                        if len(all_scores) >= limit:
                            break
                    except Exception as e:
                        print(f"Warning: Could not fetch scores for trace {trace.id}: {e}")
                        continue
                
                if len(traces.data) < 50:  # No more pages
                    break
                    
                page += 1
            
            print(f"Retrieved {len(all_scores)} scores")
            return all_scores[:limit]
            
        except Exception as e:
            print(f"Warning: Could not fetch scores from Langfuse: {e}")
            print("This is expected if you haven't added any annotations yet.")
            return []
    
    def scores_to_dataframe(self, scores: List[Any]) -> pd.DataFrame:
        """
        Convert Langfuse scores to pandas DataFrame.
        
        Args:
            scores: List of Langfuse score objects
            
        Returns:
            DataFrame with score data
        """
        data = []
        for score in scores:
            data.append({
                'id': score.id,
                'trace_id': score.trace_id,
                'name': score.name,
                'value': score.value,
                'comment': getattr(score, 'comment', ''),
                'timestamp': getattr(score, 'timestamp', datetime.utcnow()),
            })
        
        df = pd.DataFrame(data)
        if not df.empty and 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    
    def calculate_aggregate_metrics(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate aggregate statistics for quality scores.
        
        Args:
            df: DataFrame with score data
            
        Returns:
            Dictionary of aggregate metrics
        """
        if df.empty:
            return {}
        
        metrics = {
            'mean': df['value'].mean(),
            'median': df['value'].median(),
            'std': df['value'].std(),
            'min': df['value'].min(),
            'max': df['value'].max(),
            'count': len(df),
        }
        
        # Per-metric breakdown
        if 'name' in df.columns:
            for metric_name in df['name'].unique():
                metric_df = df[df['name'] == metric_name]
                metrics[f'{metric_name}_mean'] = metric_df['value'].mean()
                metrics[f'{metric_name}_count'] = len(metric_df)
        
        return metrics
    
    def detect_quality_drift(
        self,
        df: pd.DataFrame,
        window_size: int = 10,
        threshold: float = 0.1,
    ) -> Dict[str, Any]:
        """
        Detect quality drift by comparing recent vs. historical performance.
        
        Args:
            df: DataFrame with score data sorted by timestamp
            window_size: Number of recent samples to compare
            threshold: Drift threshold (absolute difference in means)
            
        Returns:
            Dictionary with drift analysis results
        """
        if len(df) < window_size * 2:
            return {
                'drift_detected': False,
                'reason': 'Insufficient data for drift detection',
            }
        
        # Sort by timestamp
        df = df.sort_values('timestamp')
        
        # Compare recent window vs. historical
        recent = df.tail(window_size)
        historical = df.iloc[:-window_size]
        
        recent_mean = recent['value'].mean()
        historical_mean = historical['value'].mean()
        drift = abs(recent_mean - historical_mean)
        
        return {
            'drift_detected': drift > threshold,
            'drift_magnitude': drift,
            'recent_mean': recent_mean,
            'historical_mean': historical_mean,
            'threshold': threshold,
            'recent_count': len(recent),
            'historical_count': len(historical),
        }
    
    def plot_quality_trends(
        self,
        df: pd.DataFrame,
        output_file: str = "quality_trends.png",
        by_metric: bool = True,
    ):
        """
        Generate visualization of quality trends over time.
        
        Args:
            df: DataFrame with score data
            output_file: Path to save the plot
            by_metric: If True, plot separate lines for each metric
        """
        if df.empty:
            print("No data to plot")
            return
        
        # Sort by timestamp
        df = df.sort_values('timestamp')
        
        # Create plot
        plt.figure(figsize=(12, 6))
        
        if by_metric and 'name' in df.columns:
            # Plot each metric separately
            for metric_name in df['name'].unique():
                metric_df = df[df['name'] == metric_name]
                plt.plot(
                    metric_df['timestamp'],
                    metric_df['value'],
                    marker='o',
                    label=metric_name,
                    alpha=0.7,
                )
        else:
            # Plot all scores together
            plt.plot(df['timestamp'], df['value'], marker='o', alpha=0.7)
        
        plt.xlabel('Timestamp')
        plt.ylabel('Score Value (0-1)')
        plt.title('LLM Quality Metrics Over Time')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        # Save plot
        output_path = os.path.join(os.path.dirname(__file__), output_file)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✓ Saved plot to {output_path}")
        plt.close()
    
    def generate_report(self, limit: int = 100) -> Dict[str, Any]:
        """
        Generate a comprehensive quality report.
        
        Args:
            limit: Number of scores to analyze
            
        Returns:
            Dictionary with report data
        """
        # Fetch scores
        scores = self.fetch_scores(limit=limit)
        df = self.scores_to_dataframe(scores)
        
        if df.empty:
            return {
                'status': 'No data available',
                'metrics': {},
                'drift': {},
            }
        
        # Calculate metrics
        metrics = self.calculate_aggregate_metrics(df)
        drift = self.detect_quality_drift(df)
        
        # Generate plot
        self.plot_quality_trends(df)
        
        report = {
            'status': 'success',
            'data_points': len(df),
            'metrics': metrics,
            'drift_analysis': drift,
            'unique_traces': df['trace_id'].nunique() if 'trace_id' in df.columns else 0,
            'metric_types': df['name'].unique().tolist() if 'name' in df.columns else [],
            'generated_at': datetime.utcnow().isoformat(),
        }
        
        return report
    
    def close(self):
        """Cleanup resources."""
        self.langfuse.flush()


def main():
    """
    Example usage: Generate quality metrics report.
    """
    metrics = QualityMetrics()
    
    # Generate report
    print("Generating quality metrics report...\n")
    report = metrics.generate_report(limit=100)
    
    # Print report
    print(f"{'='*60}")
    print(f"Quality Metrics Report")
    print(f"{'='*60}")
    print(f"Generated at: {report.get('generated_at', 'N/A')}")
    print(f"Data points analyzed: {report.get('data_points', 0)}")
    print(f"Unique traces: {report.get('unique_traces', 0)}")
    print(f"\nMetric types: {', '.join(report.get('metric_types', []))}")
    
    if report.get('metrics'):
        print(f"\n{'='*60}")
        print(f"Aggregate Metrics:")
        print(f"{'='*60}")
        for key, value in report['metrics'].items():
            if isinstance(value, float):
                print(f"  {key}: {value:.4f}")
            else:
                print(f"  {key}: {value}")
    
    if report.get('drift_analysis'):
        print(f"\n{'='*60}")
        print(f"Drift Analysis:")
        print(f"{'='*60}")
        drift = report['drift_analysis']
        print(f"  Drift detected: {drift.get('drift_detected', False)}")
        if 'drift_magnitude' in drift:
            print(f"  Drift magnitude: {drift['drift_magnitude']:.4f}")
            print(f"  Recent mean: {drift['recent_mean']:.4f}")
            print(f"  Historical mean: {drift['historical_mean']:.4f}")
    
    print(f"\n{'='*60}\n")
    
    metrics.close()


if __name__ == "__main__":
    main()
