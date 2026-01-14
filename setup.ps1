# LLM Quality Loop - Quick Setup Script
# This script helps you get started quickly

Write-Host "🔄 LLM Quality Loop - Setup Assistant" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($pythonVersion -match "Python 3\.1[0-9]") {
    Write-Host "✓ Python version OK: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "⚠ Warning: Python 3.10+ recommended. Current: $pythonVersion" -ForegroundColor Yellow
}

# Check pipx for Label Studio
Write-Host ""
Write-Host "Checking pipx..." -ForegroundColor Yellow
try {
    $pipxVersion = python -m pipx --version 2>&1
    Write-Host "✓ pipx found: $pipxVersion" -ForegroundColor Green
} catch {
    Write-Host "⚠ pipx not found. Installing pipx for Label Studio..." -ForegroundColor Yellow
    pip install pipx
    python -m pipx ensurepath
    Write-Host "✓ pipx installed" -ForegroundColor Green
}

# Create virtual environment
Write-Host ""
Write-Host "Setting up virtual environment..." -ForegroundColor Yellow
if (Test-Path "llm-lab") {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
} else {
    python -m venv llm-lab
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\llm-lab\Scripts\Activate.ps1

# Install dependencies
Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Create .env file
Write-Host ""
Write-Host "Setting up environment variables..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
} else {
    Copy-Item "env\sample.env" ".env"
    Write-Host "✓ Created .env file from template" -ForegroundColor Green
    Write-Host "⚠ IMPORTANT: Edit .env and add your API keys!" -ForegroundColor Yellow
}

# Summary
Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "✓ Setup Complete!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env file with your API keys (OpenAI, Langfuse Cloud)"
Write-Host "2. Install Label Studio: python -m pipx install label-studio"
Write-Host "3. Start Label Studio: label-studio start --port 8080"
Write-Host "4. Run test inference: python inference\llm_inference.py"
Write-Host "5. Or launch dashboard: streamlit run app\streamlit_app.py"
Write-Host ""
Write-Host "Note: Using Langfuse Cloud (https://cloud.langfuse.com)" -ForegroundColor Cyan
Write-Host "For full documentation, see README.md" -ForegroundColor Cyan
