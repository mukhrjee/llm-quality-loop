"""
Export Langfuse Traces to Label Studio

This module:
- Fetches recent traces from Langfuse
- Converts them to Label Studio JSON task format
- Saves tasks for annotation
"""

import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from dotenv import load_dotenv
from langfuse import Langfuse

# Load environment variables
load_dotenv()


class LangfuseToLabelStudio:
    """
    Exports Langfuse traces to Label Studio annotation tasks.
    """
    
    def __init__(self):
        """Initialize Langfuse client."""
        self.langfuse = Langfuse(
            public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
            secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
            host=os.getenv("LANGFUSE_HOST", "http://localhost:3000"),
        )
    
    def fetch_traces(
        self,
        limit: int = 50,
        name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Fetch traces from Langfuse.
        
        Args:
            limit: Maximum number of traces to fetch
            name: Filter by trace name
            
        Returns:
            List of trace dictionaries
        """
        print(f"Fetching up to {limit} traces from Langfuse...")
        
        # Fetch traces using the client API
        try:
            traces = self.langfuse.client.trace.list(
                limit=limit,
                name=name,
            )
            trace_list = traces.data if hasattr(traces, 'data') else []
            print(f"Retrieved {len(trace_list)} traces")
            return trace_list
        except Exception as e:
            print(f"Warning: Could not fetch traces from Langfuse: {e}")
            print("Make sure you have run some inferences first.")
            return []
    
    def convert_trace_to_task(self, trace: Any) -> Dict[str, Any]:
        """
        Convert a Langfuse trace to a Label Studio task.
        
        Args:
            trace: Langfuse trace object
            
        Returns:
            Label Studio task dictionary
        """
        # Extract trace data
        trace_id = trace.id
        trace_name = getattr(trace, 'name', 'unknown')
        metadata = getattr(trace, 'metadata', {})
        timestamp = getattr(trace, 'timestamp', datetime.utcnow())
        
        # Initialize prompt and response
        prompt = ""
        response = ""
        model = metadata.get('model', 'unknown')
        
        # Fetch full trace details to get observations
        try:
            full_trace = self.langfuse.get_trace(trace_id)
            observations = getattr(full_trace, 'observations', [])
            
            if observations:
                for obs in observations:
                    obs_input = getattr(obs, 'input', None)
                    obs_output = getattr(obs, 'output', None)
                    
                    # Extract prompt from messages in input
                    if obs_input:
                        if isinstance(obs_input, dict):
                            # Check for messages array
                            if 'messages' in obs_input:
                                messages = obs_input['messages']
                                if isinstance(messages, list):
                                    for msg in messages:
                                        if isinstance(msg, dict):
                                            role = msg.get('role', '')
                                            content = msg.get('content', '')
                                            if role in ['human', 'user', 'HumanMessage']:
                                                prompt = content
                            # Also check if input itself is the prompt
                            elif not prompt and isinstance(obs_input, str):
                                prompt = obs_input
                        elif isinstance(obs_input, str):
                            prompt = obs_input
                    
                    # Extract response from output
                    if obs_output:
                        if isinstance(obs_output, str):
                            response = obs_output
                        elif isinstance(obs_output, dict):
                            response = obs_output.get('content', str(obs_output))
                        else:
                            response = str(obs_output)
        except Exception as e:
            print(f"Warning: Could not fetch full trace details for {trace_id}: {e}")
        
        # Create Label Studio task
        task = {
            "id": trace_id,
            "data": {
                "trace_id": trace_id,
                "prompt": prompt,
                "response": response,
                "model": model,
                "timestamp": str(timestamp),
                "metadata": json.dumps(metadata),
            },
            "meta": {
                "trace_name": trace_name,
                "exported_at": datetime.utcnow().isoformat(),
            },
        }
        
        return task
    
    def export_to_json(
        self,
        output_file: str = "labelstudio_tasks.json",
        limit: int = 50,
        trace_name: Optional[str] = None,
    ) -> str:
        """
        Export traces to Label Studio JSON format.
        
        Args:
            output_file: Output filename
            limit: Maximum traces to export
            trace_name: Filter by trace name
            
        Returns:
            Path to output file
        """
        # Fetch traces
        traces = self.fetch_traces(limit=limit, name=trace_name)
        
        # Convert to tasks
        tasks = []
        for trace in traces:
            try:
                task = self.convert_trace_to_task(trace)
                tasks.append(task)
            except Exception as e:
                print(f"Warning: Failed to convert trace {trace.id}: {e}")
                continue
        
        # Save to JSON
        output_path = os.path.join(os.path.dirname(__file__), output_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Exported {len(tasks)} tasks to {output_path}")
        return output_path
    
    def close(self):
        """Cleanup resources."""
        self.langfuse.flush()


def main():
    """
    Example usage: Export Langfuse traces to Label Studio.
    """
    exporter = LangfuseToLabelStudio()
    
    # Export traces
    output_file = exporter.export_to_json(
        output_file="labelstudio_tasks.json",
        limit=50,
        trace_name="llm_inference",  # Filter to inference traces
    )
    
    print(f"\nNext steps:")
    print(f"1. Import {output_file} into Label Studio")
    print(f"2. Annotate the tasks using the labeling interface")
    print(f"3. Export completed annotations from Label Studio")
    
    exporter.close()


if __name__ == "__main__":
    main()
