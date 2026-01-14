"""
Streamlit UI for LLM Quality Loop

This app provides an interactive interface to:
- Run LLM inferences with Langfuse tracing
- View recent traces and scores
- Generate quality reports
"""

import os
import sys
from pathlib import Path

import streamlit as st
import pandas as pd
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from inference.llm_inference import LLMInferenceEngine
from evaluation.eval_metrics import QualityMetrics

# Load environment variables
load_dotenv()


def init_session_state():
    """Initialize session state variables."""
    if 'inference_history' not in st.session_state:
        st.session_state.inference_history = []


def run_inference_tab():
    """Tab for running LLM inference."""
    st.header("🤖 Run LLM Inference")
    
    st.markdown("""
    Test the LLM with custom prompts. All inferences are automatically traced in Langfuse.
    """)
    
    # Input form
    with st.form("inference_form"):
        system_prompt = st.text_area(
            "System Prompt (optional)",
            value="You are a helpful AI assistant.",
            height=100,
        )
        
        user_prompt = st.text_area(
            "User Prompt",
            placeholder="Enter your question or prompt here...",
            height=150,
        )
        
        col1, col2 = st.columns(2)
        with col1:
            temperature = st.slider("Temperature", 0.0, 1.0, 0.7, 0.1)
        with col2:
            use_case = st.text_input("Use Case Tag", value="demo")
        
        submitted = st.form_submit_button("🚀 Run Inference")
    
    if submitted:
        if not user_prompt.strip():
            st.error("Please enter a user prompt")
            return
        
        with st.spinner("Running inference..."):
            try:
                # Initialize engine
                engine = LLMInferenceEngine(temperature=temperature)
                
                # Run inference
                result = engine.run_inference(
                    user_prompt=user_prompt,
                    system_prompt=system_prompt if system_prompt.strip() else None,
                    metadata={"use_case": use_case},
                )
                
                # Store in session
                st.session_state.inference_history.append(result)
                
                # Display result
                st.success("✅ Inference completed!")
                
                st.subheader("Response")
                st.markdown(f"**Trace ID:** `{result['trace_id']}`")
                st.markdown(f"**Model:** {result['model']}")
                st.markdown(f"**Timestamp:** {result['timestamp']}")
                
                st.markdown("---")
                st.markdown("**Response:**")
                st.write(result['response'])
                
                st.info("💡 This trace is now available in Langfuse for annotation and evaluation.")
                
                engine.close()
                
            except Exception as e:
                st.error(f"Error during inference: {str(e)}")


def view_metrics_tab():
    """Tab for viewing quality metrics."""
    st.header("📊 Quality Metrics")
    
    st.markdown("""
    View aggregate quality metrics and trends from annotated traces.
    """)
    
    if st.button("🔄 Generate Report", type="primary"):
        with st.spinner("Fetching data from Langfuse..."):
            try:
                metrics = QualityMetrics()
                report = metrics.generate_report(limit=100)
                
                if report.get('status') == 'No data available':
                    st.warning("No evaluation data available yet. Complete some annotations first!")
                    return
                
                # Display summary
                st.subheader("Summary Statistics")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Total Data Points", report.get('data_points', 0))
                with col2:
                    st.metric("Unique Traces", report.get('unique_traces', 0))
                with col3:
                    avg_score = report.get('metrics', {}).get('mean', 0)
                    st.metric("Average Score", f"{avg_score:.3f}")
                
                # Metrics breakdown
                if report.get('metrics'):
                    st.subheader("Detailed Metrics")
                    metrics_data = report['metrics']
                    
                    # Create dataframe for display
                    basic_metrics = {
                        'Mean': metrics_data.get('mean', 0),
                        'Median': metrics_data.get('median', 0),
                        'Std Dev': metrics_data.get('std', 0),
                        'Min': metrics_data.get('min', 0),
                        'Max': metrics_data.get('max', 0),
                    }
                    
                    df = pd.DataFrame([basic_metrics])
                    st.dataframe(df, use_container_width=True)
                    
                    # Per-metric breakdown
                    st.subheader("Per-Metric Breakdown")
                    metric_types = report.get('metric_types', [])
                    
                    if metric_types:
                        metric_cols = st.columns(len(metric_types))
                        for idx, metric_name in enumerate(metric_types):
                            with metric_cols[idx]:
                                mean_val = metrics_data.get(f'{metric_name}_mean', 0)
                                count_val = metrics_data.get(f'{metric_name}_count', 0)
                                st.metric(
                                    metric_name.replace('_', ' ').title(),
                                    f"{mean_val:.3f}",
                                    delta=f"{count_val} samples"
                                )
                
                # Drift analysis
                if report.get('drift_analysis'):
                    st.subheader("Quality Drift Analysis")
                    drift = report['drift_analysis']
                    
                    if drift.get('drift_detected'):
                        st.warning("⚠️ Quality drift detected!")
                    else:
                        st.success("✅ No significant quality drift detected")
                    
                    if 'drift_magnitude' in drift:
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Recent Mean", f"{drift['recent_mean']:.3f}")
                        with col2:
                            st.metric("Historical Mean", f"{drift['historical_mean']:.3f}")
                        with col3:
                            st.metric("Drift Magnitude", f"{drift['drift_magnitude']:.3f}")
                
                # Display plot if exists
                plot_path = Path(__file__).parent.parent / "evaluation" / "quality_trends.png"
                if plot_path.exists():
                    st.subheader("Quality Trends")
                    st.image(str(plot_path), use_container_width=True)
                
                metrics.close()
                
            except Exception as e:
                st.error(f"Error generating report: {str(e)}")


def history_tab():
    """Tab for viewing inference history."""
    st.header("📜 Inference History")
    
    if not st.session_state.inference_history:
        st.info("No inferences run in this session yet. Use the 'Run Inference' tab to get started!")
        return
    
    st.markdown(f"**Total inferences:** {len(st.session_state.inference_history)}")
    
    # Display history
    for idx, result in enumerate(reversed(st.session_state.inference_history)):
        with st.expander(f"Inference {len(st.session_state.inference_history) - idx}: {result['timestamp']}"):
            st.markdown(f"**Trace ID:** `{result['trace_id']}`")
            st.markdown(f"**Model:** {result['model']}")
            st.markdown(f"**Prompt:** {result['prompt']}")
            st.markdown(f"**Response:** {result['response']}")


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="LLM Quality Loop",
        page_icon="🔄",
        layout="wide",
    )
    
    st.title("🔄 LLM Quality Loop Dashboard")
    st.markdown("---")
    
    # Initialize session state
    init_session_state()
    
    # Sidebar
    with st.sidebar:
        st.header("Configuration")
        
        # Check environment
        api_key = os.getenv("OPENAI_API_KEY")
        langfuse_key = os.getenv("LANGFUSE_PUBLIC_KEY")
        
        if api_key and api_key.startswith("sk-"):
            st.success("✅ OpenAI API Key configured")
        else:
            st.error("❌ OpenAI API Key not configured")
        
        if langfuse_key:
            st.success("✅ Langfuse configured")
        else:
            st.error("❌ Langfuse not configured")
        
        st.markdown("---")
        
        st.markdown("### Quick Links")
        langfuse_host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com/project/cmkefg8pt00road072nw1npiq")
        st.markdown(f"- [Langfuse Dashboard]({langfuse_host})")
        st.markdown("- [Label Studio](http://localhost:8080)")
        st.markdown("- [GitHub - Project Repo](https://github.com/)")
        
        st.markdown("---")
        st.markdown("### About")
        st.markdown("""
        This dashboard demonstrates an end-to-end LLM quality loop:
        1. Run inferences with tracing
        2. Export to Label Studio
        3. Annotate for quality
        4. Import scores to Langfuse
        5. Monitor quality metrics
        """)
    
    # Main tabs
    tab1, tab2, tab3 = st.tabs(["🤖 Run Inference", "📊 Quality Metrics", "📜 History"])
    
    with tab1:
        run_inference_tab()
    
    with tab2:
        view_metrics_tab()
    
    with tab3:
        history_tab()


if __name__ == "__main__":
    main()
