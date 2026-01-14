"""
LLM Inference Module with LangChain and Langfuse Integration

This module handles:
- LLM inference using LangChain's ChatOpenAI
- Tracing with Langfuse for observability
- Storage of prompts, responses, and metadata
"""

import os
from typing import Dict, Any, Optional
from datetime import datetime

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from langfuse import Langfuse

# Load environment variables
load_dotenv()


class LLMInferenceEngine:
    """
    Handles LLM inference with integrated Langfuse tracing.
    """
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        temperature: float = 0.7,
    ):
        """
        Initialize the inference engine.
        
        Args:
            model_name: OpenAI model name (defaults to env variable)
            temperature: Sampling temperature for generation
        """
        self.model_name = model_name or os.getenv("MODEL_NAME", "gpt-4-turbo-preview")
        self.temperature = temperature
        
        # Initialize Langfuse client
        self.langfuse = Langfuse(
            public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
            secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
            host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com"),
        )
        
        # Initialize LangChain ChatOpenAI
        self.llm = ChatOpenAI(
            model=self.model_name,
            temperature=self.temperature,
            openai_api_key=os.getenv("OPENAI_API_KEY"),
        )
    
    def run_inference(
        self,
        user_prompt: str,
        system_prompt: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Run inference with full Langfuse tracing.
        
        Args:
            user_prompt: The user's input prompt
            system_prompt: Optional system instruction
            metadata: Additional metadata to log with the trace
            
        Returns:
            Dictionary containing:
                - trace_id: Langfuse trace identifier
                - response: LLM response text
                - prompt: Original user prompt
                - system_prompt: System prompt used
                - model: Model name
                - timestamp: ISO formatted timestamp
        """
        # Create Langfuse trace
        trace = self.langfuse.trace(
            name="llm_inference",
            metadata={
                "model": self.model_name,
                "temperature": self.temperature,
                **(metadata or {}),
            },
        )
        
        # Prepare messages
        messages = []
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))
        messages.append(HumanMessage(content=user_prompt))
        
        # Create generation span in Langfuse
        generation = trace.generation(
            name="chat_completion",
            model=self.model_name,
            input={"messages": [{"role": msg.type, "content": msg.content} for msg in messages]},
            metadata={
                "temperature": self.temperature,
            },
        )
        
        try:
            # Run inference
            response = self.llm.invoke(messages)
            response_text = response.content
            
            # Extract token usage from response (handle different LangChain versions)
            usage = {}
            if hasattr(response, 'usage_metadata') and response.usage_metadata:
                # Newer LangChain versions
                usage = {
                    "prompt_tokens": getattr(response.usage_metadata, 'input_tokens', 0),
                    "completion_tokens": getattr(response.usage_metadata, 'output_tokens', 0),
                    "total_tokens": getattr(response.usage_metadata, 'total_tokens', 0),
                }
            elif hasattr(response, 'response_metadata'):
                # Older LangChain versions
                token_usage = response.response_metadata.get("token_usage", {})
                usage = {
                    "prompt_tokens": token_usage.get("prompt_tokens", 0),
                    "completion_tokens": token_usage.get("completion_tokens", 0),
                    "total_tokens": token_usage.get("total_tokens", 0),
                }
            
            # Update generation with output
            generation.update(
                output=response_text,
                usage=usage if usage else None,
            )
            
            # End generation
            generation.end()
            
        except Exception as e:
            generation.end()
            raise e
        
        # Flush Langfuse to ensure data is sent
        self.langfuse.flush()
        
        return {
            "trace_id": trace.id,
            "response": response_text,
            "prompt": user_prompt,
            "system_prompt": system_prompt,
            "model": self.model_name,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata,
        }
    
    def close(self):
        """Cleanup resources."""
        self.langfuse.flush()


def main():
    """
    Example usage of the LLM Inference Engine.
    """
    # Initialize engine
    engine = LLMInferenceEngine()
    
    # Example inference
    result = engine.run_inference(
        user_prompt="What are the key principles of effective software testing?",
        system_prompt="You are a helpful AI assistant specializing in software engineering.",
        metadata={
            "use_case": "qa_testing",
            "user_id": "demo_user",
        }
    )
    
    print(f"\n{'='*60}")
    print(f"Trace ID: {result['trace_id']}")
    print(f"{'='*60}")
    print(f"\nPrompt: {result['prompt']}")
    print(f"\nResponse: {result['response']}")
    print(f"\nModel: {result['model']}")
    print(f"Timestamp: {result['timestamp']}")
    print(f"\n{'='*60}\n")
    
    # Cleanup
    engine.close()


if __name__ == "__main__":
    main()
