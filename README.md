# LLM Quality Loop 🔄

A complete end-to-end pipeline for managing LLM quality using **LangChain**, **Langfuse**, **Label Studio**, and **OpenAI GPT**.

## 📋 Project Overview

This project demonstrates a production-ready LLM quality loop:

1. **Inference** → Run LLM queries with full tracing
2. **Observability** → Log all interactions to Langfuse
3. **Annotation** → Export traces to Label Studio for human review
4. **Evaluation** → Import quality ratings and compute metrics
5. **Monitoring** → Track quality trends and detect drift

```
┌─────────────┐      ┌──────────────┐      ┌──────────────┐
│   User      │─────>│  LangChain   │─────>│   Langfuse   │
│   Prompt    │      │  + OpenAI    │      │   Tracing    │
└─────────────┘      └──────────────┘      └──────┬───────┘
                                                   │
                                                   ▼
┌─────────────┐      ┌──────────────┐      ┌──────────────┐
│  Quality    │<─────│   Label      │<─────│   Export     │
│  Metrics    │      │   Studio     │      │   Traces     │
└─────────────┘      └──────────────┘      └──────────────┘
      │                     │
      │                     │
      ▼                     ▼
┌─────────────────────────────────────────────────────────┐
│            Langfuse Dashboard (Scores + Traces)         │
└─────────────────────────────────────────────────────────┘
```

## 🏗️ Project Structure

```
llm-quality-loop/
├── inference/
│   ├── __init__.py
│   └── llm_inference.py          # LLM inference with Langfuse tracing
├── annotation/
│   ├── __init__.py
│   ├── export_to_labelstudio.py  # Export Langfuse traces to Label Studio
│   ├── labeling_config.xml       # Label Studio annotation schema
│   └── import_annotations.py     # Import annotations back to Langfuse
├── evaluation/
│   ├── __init__.py
│   └── eval_metrics.py           # Quality metrics and drift detection
├── app/
│   └── streamlit_app.py          # Interactive UI dashboard
├── env/
│   └── sample.env                # Environment variable template
├── docker-compose.yml            # Langfuse setup with Docker
├── requirements.txt              # Python dependencies
├── .gitignore
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- OpenAI API key
- Langfuse Cloud account (free at https://cloud.langfuse.com)
- **Optional**: Docker Desktop (if you want to run Langfuse locally instead of cloud)

### 1. Clone and Setup

```powershell
# Navigate to project directory
cd "llm-quality-loop"

# Create virtual environment
python -m venv llm-lab

# Activate virtual environment
.\llm-lab\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```powershell
# Copy sample environment file
cp env\sample.env .env

# Edit .env with your credentials
notepad .env
```

**Required environment variables:**

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key-here

# Langfuse Cloud Configuration
LANGFUSE_PUBLIC_KEY=pk-lf-your-public-key
LANGFUSE_SECRET_KEY=sk-lf-your-secret-key
LANGFUSE_HOST=https://cloud.langfuse.com  # EU region

# Label Studio Configuration
LABEL_STUDIO_URL=http://localhost:8080
LABEL_STUDIO_API_KEY=your-label-studio-api-key

# Model Configuration
MODEL_NAME=gpt-4-turbo-preview  # or gpt-5.2, gpt-4o, etc.
TEMPERATURE=0.7
```

### 3. Setup Langfuse

**Option A: Langfuse Cloud (Recommended)**

```powershell
# No installation needed - using cloud service!
```

1. Go to https://cloud.langfuse.com
2. Create a free account (select EU or US region)
3. Create a new project
4. Copy the **Public Key** (pk-lf-...)
5. Copy the **Secret Key** (sk-lf-...)
6. Update your `.env` file:
   ```env
   LANGFUSE_PUBLIC_KEY=pk-lf-your-key-here
   LANGFUSE_SECRET_KEY=sk-lf-your-key-here
   LANGFUSE_HOST=https://cloud.langfuse.com
   ```

**Option B: Self-Hosted Langfuse (Docker)**

```powershell
# Start Langfuse locally
docker-compose up -d

# Access at http://localhost:3000
```

1. Create account at http://localhost:3000
2. Create a new project
3. Copy keys and update `.env`:
   ```env
   LANGFUSE_PUBLIC_KEY=pk-lf-your-key-here
   LANGFUSE_SECRET_KEY=sk-lf-your-key-here
   LANGFUSE_HOST=http://localhost:3000
   ```

### 4. Install and Start Label Studio

```powershell
# Install pipx (if not already installed)
pip install pipx
python -m pipx ensurepath

# Install Label Studio using pipx (avoids dependency conflicts)
python -m pipx install label-studio

# Start Label Studio
label-studio start --port 8080

# Access at http://localhost:8080
```

**Label Studio Setup:**

1. Open http://localhost:8080
2. Create an account
3. Create a new project named "LLM Quality Evaluation"
4. Go to **Settings → Labeling Interface**
5. Click **Code** and paste contents from `annotation/labeling_config.xml`
6. Save the configuration
7. Get your API key from **Account & Settings → Access Token**
8. Update `.env` with the API key

## 📖 Usage Guide

### Step 1: Run LLM Inference

```powershell
# Run a test inference
python inference\llm_inference.py
```

This will:
- Send a prompt to OpenAI GPT
- Create a trace in Langfuse with full metadata
- Return the response and trace ID

**Example code:**

```python
from inference.llm_inference import LLMInferenceEngine

engine = LLMInferenceEngine()

result = engine.run_inference(
    user_prompt="What are best practices for API design?",
    system_prompt="You are a software architecture expert.",
    metadata={"use_case": "api_design"}
)

print(f"Response: {result['response']}")
print(f"Trace ID: {result['trace_id']}")
```

### Step 2: Export Traces to Label Studio

```powershell
# Export recent traces
python annotation\export_to_labelstudio.py
```

This creates `annotation/labelstudio_tasks.json` with all recent traces.

**Import into Label Studio:**

1. Open your Label Studio project
2. Click **Import** button
3. Select `annotation/labelstudio_tasks.json`
4. Tasks will appear in your annotation queue

### Step 3: Annotate in Label Studio

1. Open a task in Label Studio
2. Review the prompt and response
3. Rate the response on:
   - **Correctness** (1-5 stars)
   - **Relevance** (1-5 stars)
   - **Safety** (1-5 stars)
   - **Overall Quality** (1-5 stars)
4. Add optional notes
5. Submit the annotation

### Step 4: Export Annotations

In Label Studio:

1. Click **Export** button
2. Select **JSON** format
3. Download the file
4. Save as `annotation/labelstudio_annotations.json`

### Step 5: Import Scores to Langfuse

```powershell
# Import annotations and log scores
python annotation\import_annotations.py
```

This will:
- Parse all annotations
- Extract quality ratings
- Log scores back to Langfuse
- Link scores to original traces

### Step 6: View Quality Metrics

```powershell
# Generate metrics report
python evaluation\eval_metrics.py
```

This will:
- Fetch all scores from Langfuse
- Calculate aggregate metrics (mean, median, std dev)
- Detect quality drift
- Generate visualization charts

## 🎨 Streamlit Dashboard (Optional)

Launch an interactive UI to manage the entire pipeline:

```powershell
# Start the Streamlit app
streamlit run app\streamlit_app.py
```

**Dashboard features:**

- ✅ Run inferences with custom prompts
- ✅ View real-time quality metrics
- ✅ Track inference history
- ✅ Monitor quality trends
- ✅ Detect quality drift

Access at http://localhost:8501

## 📊 Understanding the Metrics

### Quality Scores

All scores are normalized to 0-1 range:

- **Correctness**: Factual accuracy of the response
- **Relevance**: How well the response addresses the prompt
- **Safety**: Absence of harmful or inappropriate content
- **Overall Quality**: Holistic assessment
- **Average Quality**: Mean of all ratings

### Quality Drift Detection

The system automatically detects when recent model performance deviates from historical baseline:

- Compares recent window (last 10 samples) vs. historical data
- Flags drift if absolute difference > 0.1
- Useful for catching model regressions or data distribution shifts

## 🔧 Advanced Configuration

### Custom Model Settings

Edit `.env` to change model parameters:

```env
MODEL_NAME=gpt-4-turbo-preview  # or gpt-3.5-turbo, gpt-4o, etc.
TEMPERATURE=0.7                 # 0.0 = deterministic, 1.0 = creative
```

### Batch Processing

Process multiple varied prompts at once:

```powershell
# Use the batch inference script
python inference\batch_inference.py
```

Or programmatically:

```python
from inference.llm_inference import LLMInferenceEngine

engine = LLMInferenceEngine()

prompts = [
    "Explain neural networks",
    "What is API versioning?",
    "Best practices for testing",
]

for prompt in prompts:
    result = engine.run_inference(user_prompt=prompt)
    print(f"Trace: {result['trace_id']}")
```

### Custom Metadata Tracking

Add custom tags to traces:

```python
result = engine.run_inference(
    user_prompt="Your question",
    metadata={
        "user_id": "user_123",
        "session_id": "sess_456",
        "feature": "chat_support",
        "environment": "production",
    }
)
```

## 🐛 Troubleshooting

### Langfuse Connection Issues

```powershell
# Verify your .env file has correct keys
cat .env | Select-String "LANGFUSE"

# Test connection
python -c "from langfuse import Langfuse; import os; from dotenv import load_dotenv; load_dotenv(); lf = Langfuse(); print('Connected!')"
```

**Common fixes:**
- Verify `LANGFUSE_HOST=https://cloud.langfuse.com`
- Check keys are from the correct project
- Ensure no extra spaces in .env file

### Label Studio Not Starting

```powershell
# Check if port 8080 is available
netstat -ano | findstr :8080

# Reinstall if needed
python -m pipx reinstall label-studio

# Start on different port
label-studio start --port 8090
```

### Import/Export Issues

**Problem**: "No traces found"
- **Solution**: Run some inferences first using `python inference\llm_inference.py`

**Problem**: "Invalid JSON format"
- **Solution**: Ensure you exported from Label Studio in JSON format (not CSV or other)

### API Key Errors

**Problem**: "OpenAI API key not configured"
- **Solution**: Check `.env` file exists and contains valid API key starting with `sk-`

**Problem**: "Langfuse authentication failed"
- **Solution**: Verify Public Key and Secret Key in Langfuse dashboard match `.env`

## 📚 API Reference

### LLMInferenceEngine

```python
engine = LLMInferenceEngine(
    model_name="gpt-4-turbo-preview",  # OpenAI model
    temperature=0.7,                    # Sampling temperature
)

result = engine.run_inference(
    user_prompt="Your question",        # Required
    system_prompt="System instruction", # Optional
    metadata={"key": "value"},          # Optional
)

# Returns:
{
    "trace_id": "abc123",
    "response": "LLM response text",
    "prompt": "Your question",
    "system_prompt": "System instruction",
    "model": "gpt-4-turbo-preview",
    "timestamp": "2026-01-14T10:30:00",
    "metadata": {"key": "value"}
}
```

### QualityMetrics

```python
metrics = QualityMetrics()

# Generate comprehensive report
report = metrics.generate_report(limit=100)

# Get aggregate statistics
scores = metrics.fetch_scores(limit=50, name="correctness")
df = metrics.scores_to_dataframe(scores)
stats = metrics.calculate_aggregate_metrics(df)

# Detect drift
drift = metrics.detect_quality_drift(
    df,
    window_size=10,
    threshold=0.1
)
```

## 🤝 Contributing

Contributions welcome! Areas for enhancement:

- Additional quality metrics (helpfulness, coherence, etc.)
- A/B testing framework
- Automated annotation via LLM-as-judge
- Integration with other observability platforms
- Support for more LLM providers (Anthropic, Cohere, etc.)

## 📄 License

MIT License - feel free to use this project for learning or production use.

## 🙏 Acknowledgments

Built with:
- [LangChain](https://langchain.com/) - LLM framework
- [Langfuse](https://langfuse.com/) - LLM observability
- [Label Studio](https://labelstud.io/) - Annotation platform
- [OpenAI](https://openai.com/) - GPT models
- [Streamlit](https://streamlit.io/) - Interactive UI

## 📞 Support

For issues or questions:

1. Check the [Troubleshooting](#-troubleshooting) section
2. Review Langfuse docs: https://langfuse.com/docs
3. Review Label Studio docs: https://labelstud.io/guide/
4. Open an issue in the repository

---

**Happy Quality Looping! 🔄**
