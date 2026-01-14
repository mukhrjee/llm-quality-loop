"""
Batch Inference Script - Run Multiple Varied Prompts

This script runs multiple inferences with different prompts to generate
a diverse dataset for quality evaluation.
"""

from llm_inference import LLMInferenceEngine
import time


def main():
    """Run batch inferences with varied prompts."""
    
    # Initialize engine
    engine = LLMInferenceEngine()
    
    # Define varied prompts for testing
    prompts = [
        {
            "user_prompt": "What are the key principles of effective software testing?",
            "system_prompt": "You are a helpful AI assistant specializing in software engineering.",
            "metadata": {"use_case": "qa_testing", "category": "software_engineering"}
        },
        {
            "user_prompt": "Explain the difference between REST and GraphQL APIs.",
            "system_prompt": "You are an API design expert.",
            "metadata": {"use_case": "api_design", "category": "architecture"}
        },
        {
            "user_prompt": "How does machine learning differ from traditional programming?",
            "system_prompt": "You are an AI/ML educator.",
            "metadata": {"use_case": "ml_education", "category": "machine_learning"}
        },
        {
            "user_prompt": "What are best practices for database indexing?",
            "system_prompt": "You are a database optimization specialist.",
            "metadata": {"use_case": "database_optimization", "category": "databases"}
        },
        {
            "user_prompt": "Explain the concept of containerization and its benefits.",
            "system_prompt": "You are a DevOps engineer.",
            "metadata": {"use_case": "devops", "category": "infrastructure"}
        },
        {
            "user_prompt": "What is the CAP theorem in distributed systems?",
            "system_prompt": "You are a distributed systems expert.",
            "metadata": {"use_case": "distributed_systems", "category": "architecture"}
        },
        {
            "user_prompt": "How do you implement authentication in a web application?",
            "system_prompt": "You are a security specialist.",
            "metadata": {"use_case": "security", "category": "web_development"}
        },
        {
            "user_prompt": "Explain the differences between SQL and NoSQL databases.",
            "system_prompt": "You are a database architect.",
            "metadata": {"use_case": "database_choice", "category": "databases"}
        },
        {
            "user_prompt": "What are the main components of a CI/CD pipeline?",
            "system_prompt": "You are a DevOps automation expert.",
            "metadata": {"use_case": "cicd", "category": "devops"}
        },
        {
            "user_prompt": "How does Git branching strategy work in team development?",
            "system_prompt": "You are a version control specialist.",
            "metadata": {"use_case": "version_control", "category": "collaboration"}
        },
    ]
    
    print(f"\n{'='*70}")
    print(f"Running batch inference with {len(prompts)} varied prompts...")
    print(f"{'='*70}\n")
    
    results = []
    
    for i, prompt_config in enumerate(prompts, 1):
        print(f"[{i}/{len(prompts)}] Processing prompt: {prompt_config['user_prompt'][:60]}...")
        
        try:
            result = engine.run_inference(
                user_prompt=prompt_config["user_prompt"],
                system_prompt=prompt_config["system_prompt"],
                metadata=prompt_config["metadata"]
            )
            
            results.append(result)
            print(f"  ✓ Trace ID: {result['trace_id']}")
            print(f"  Response preview: {result['response'][:100]}...\n")
            
            # Small delay to avoid rate limiting
            if i < len(prompts):
                time.sleep(1)
                
        except Exception as e:
            print(f"  ✗ Error: {e}\n")
            continue
    
    # Summary
    print(f"\n{'='*70}")
    print(f"✓ Batch Complete: {len(results)}/{len(prompts)} successful inferences")
    print(f"{'='*70}")
    print(f"\nNext steps:")
    print(f"1. View traces in Langfuse: https://cloud.langfuse.com")
    print(f"2. Export to Label Studio: python annotation\\export_to_labelstudio.py")
    print(f"3. View metrics: python evaluation\\eval_metrics.py")
    print(f"4. Launch dashboard: streamlit run app\\streamlit_app.py")
    print()
    
    # Cleanup
    engine.close()


if __name__ == "__main__":
    main()
