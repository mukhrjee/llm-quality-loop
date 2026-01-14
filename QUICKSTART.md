# Quick Reference Guide

## Common Commands

### 🚀 Startup

```powershell
# Activate virtual environment
.\llm-lab\Scripts\Activate.ps1

# Start Label Studio
label-studio start --port 8080

# Start Streamlit dashboard
streamlit run app\streamlit_app.py
```

**Note**: Using **Langfuse Cloud** (https://cloud.langfuse.com) - no local setup needed!

**Optional - Local Langfuse**: If you prefer self-hosted:
```powershell
docker-compose up -d  # Start at http://localhost:3000
```

### 🔄 Workflow

```powershell
# 1. Run single inference
python inference\llm_inference.py

# OR run batch inference with varied prompts
python inference\batch_inference.py

# 2. Export to Label Studio
python annotation\export_to_labelstudio.py

# 3. Annotate in Label Studio (http://localhost:8080)
# Then export annotations as JSON and save to:
# annotation/labelstudio_annotations.json

# 4. Import annotations to Langfuse
python annotation\import_annotations.py

# 5. View metrics
python evaluation\eval_metrics.py
```

### 🛠️ Maintenance

```powershell
# Update dependencies
pip install -r requirements.txt --upgrade

# Reinstall Label Studio (if needed)
python -m pipx reinstall label-studio

# Clean generated files
.\run.ps1 clean
```

## 🔗 Quick Links

- **Langfuse Dashboard**: https://cloud.langfuse.com (EU region)
- **Label Studio**: http://localhost:8080
- **Streamlit App**: http://localhost:8501 (when running)

## 📝 File Locations

- **Tasks for annotation**: `annotation/labelstudio_tasks.json`
- **Completed annotations**: `annotation/labelstudio_annotations.json`
- **Quality charts**: `evaluation/quality_trends.png`
- **Environment config**: `.env`

## 🎯 Key Environment Variables

```env
OPENAI_API_KEY=sk-...                    # Your OpenAI API key
LANGFUSE_PUBLIC_KEY=pk-lf-...            # From Langfuse Cloud dashboard
LANGFUSE_SECRET_KEY=sk-lf-...            # From Langfuse Cloud dashboard
LANGFUSE_HOST=https://cloud.langfuse.com # Langfuse Cloud (EU region)
LABEL_STUDIO_API_KEY=...                 # From Label Studio Account settings
LABEL_STUDIO_URL=http://localhost:8080   # Local Label Studio
MODEL_NAME=gpt-4-turbo-preview           # Or gpt-5.2, gpt-4o, etc.
```

## 🐛 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Label Studio won't start | Run `python -m pipx reinstall label-studio` |
| Port 8080 in use | Change port: `label-studio start --port 8090` |
| No traces found | Run inference first: `python inference\llm_inference.py` |
| Import fails | Ensure file is `annotation/labelstudio_annotations.json` |
| API key error | Check `.env` file exists with Langfuse Cloud keys |
| Langfuse connection fails | Verify LANGFUSE_HOST=https://cloud.langfuse.com |

## 📊 Quality Score Scale

- **5 stars**: Excellent - Perfect response
- **4 stars**: Good - Minor issues
- **3 stars**: Acceptable - Some problems
- **2 stars**: Poor - Major issues
- **1 star**: Very Poor - Incorrect/unsafe

Scores are normalized to 0-1 in Langfuse (5 stars = 1.0)

## 🎨 Streamlit Dashboard Tabs

1. **Run Inference**: Test prompts with live tracing
2. **Quality Metrics**: View aggregate scores and trends
3. **History**: Review session inference history

## 📦 Module Import Examples

```python
# Inference
from inference.llm_inference import LLMInferenceEngine
engine = LLMInferenceEngine()
result = engine.run_inference("Your prompt")

# Export
from annotation.export_to_labelstudio import LangfuseToLabelStudio
exporter = LangfuseToLabelStudio()
exporter.export_to_json()

# Import
from annotation.import_annotations import AnnotationImporter
importer = AnnotationImporter()
stats = importer.import_and_log("labelstudio_annotations.json")

# Metrics
from evaluation.eval_metrics import QualityMetrics
metrics = QualityMetrics()
report = metrics.generate_report()
```

## 💡 Tips

- Run 5-10 inferences before exporting to Label Studio
- Annotate in batches for consistency
- Check Langfuse dashboard regularly for trace details
- Use Streamlit for quick testing and demos
- Export metrics visualizations for reporting

---

For detailed information, see [README.md](README.md)
