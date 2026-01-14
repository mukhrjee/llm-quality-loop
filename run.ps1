# LLM Quality Loop - Command Helper
# Run: .\run.ps1 <command>

param(
    [Parameter(Position=0)]
    [string]$Command = "help"
)

function Show-Help {
    Write-Host @"
🔄 LLM Quality Loop - Command Helper
====================================

Usage: .\run.ps1 <command>

Available Commands:
-------------------

Setup & Installation:
  setup         - Initial project setup (venv, dependencies, .env)
  install       - Install/update Python dependencies

Langfuse (Optional - Docker):
  langfuse-up   - Start local Langfuse via Docker
  langfuse-down - Stop local Langfuse
  langfuse-logs - View Langfuse logs

Label Studio:
  labelstudio   - Start Label Studio (pipx)

Workflow:
  inference     - Run test inference
  batch         - Run batch inference with varied prompts
  export        - Export traces to Label Studio
  import        - Import annotations from Label Studio
  metrics       - Generate quality metrics report

UI:
  dashboard     - Start Streamlit dashboard

Utilities:
  status        - Check service status
  clean         - Clean generated files
  help          - Show this help message

Examples:
---------
  .\run.ps1 setup
  .\run.ps1 labelstudio
  .\run.ps1 batch
  .\run.ps1 dashboard

Default: Using Langfuse Cloud (https://cloud.langfuse.com)
          Docker commands available for local Langfuse if needed.

"@ -ForegroundColor Cyan
}

switch ($Command.ToLower()) {
    "setup" {
        Write-Host "Running setup..." -ForegroundColor Yellow
        .\setup.ps1
    }
    
    "install" {
        Write-Host "Installing dependencies..." -ForegroundColor Yellow
        pip install -r requirements.txt
        Write-Host "✓ Done" -ForegroundColor Green
    }
    
    "langfuse-up" {
        Write-Host "Starting local Langfuse (Docker)..." -ForegroundColor Yellow
        docker-compose up -d
        Write-Host "✓ Langfuse running at http://localhost:3000" -ForegroundColor Green
        Write-Host "Remember to update .env with LANGFUSE_HOST=http://localhost:3000" -ForegroundColor Cyan
    }
    
    "langfuse-down" {
        Write-Host "Stopping local Langfuse..." -ForegroundColor Yellow
        docker-compose down
        Write-Host "✓ Langfuse stopped" -ForegroundColor Green
    }
    
    "langfuse-logs" {
        Write-Host "Showing Langfuse logs (Ctrl+C to exit)..." -ForegroundColor Yellow
        docker-compose logs -f
    }
    
    "labelstudio" {
        Write-Host "Starting Label Studio..." -ForegroundColor Yellow
        Write-Host "Access at http://localhost:8080" -ForegroundColor Cyan
        & "$env:USERPROFILE\.local\bin\label-studio.exe" start --port 8080
    }
    
    "inference" {
        Write-Host "Running test inference..." -ForegroundColor Yellow
        python inference\llm_inference.py
    }
    
    "batch" {
        Write-Host "Running batch inference with varied prompts..." -ForegroundColor Yellow
        python inference\batch_inference.py
    }
    
    "export" {
        Write-Host "Exporting traces to Label Studio..." -ForegroundColor Yellow
        python annotation\export_to_labelstudio.py
    }
    
    "import" {
        Write-Host "Importing annotations from Label Studio..." -ForegroundColor Yellow
        python annotation\import_annotations.py
    }
    
    "metrics" {
        Write-Host "Generating quality metrics..." -ForegroundColor Yellow
        python evaluation\eval_metrics.py
    }
    
    "dashboard" {
        Write-Host "Starting Streamlit dashboard..." -ForegroundColor Yellow
        Write-Host "Access at http://localhost:8501" -ForegroundColor Cyan
        streamlit run app\streamlit_app.py
    }
    
    "status" {
        Write-Host "Checking service status..." -ForegroundColor Yellow
        Write-Host ""
        
        # Check .env file
        if (Test-Path ".env") {
            Write-Host "Configuration: .env file found" -ForegroundColor Green
            $langfuseHost = Select-String -Path ".env" -Pattern "LANGFUSE_HOST" | Select-Object -First 1
            if ($langfuseHost -match "cloud.langfuse.com") {
                Write-Host "Langfuse: Using Cloud (https://cloud.langfuse.com)" -ForegroundColor Green
            } elseif ($langfuseHost -match "localhost") {
                Write-Host "Langfuse: Configured for local Docker" -ForegroundColor Cyan
                try {
                    $containers = docker ps --filter "name=langfuse" --format "{{.Names}}"
                    if ($containers) {
                        Write-Host "  Docker: Running" -ForegroundColor Green
                    } else {
                        Write-Host "  Docker: Not running (use .\run.ps1 langfuse-up)" -ForegroundColor Yellow
                    }
                } catch {
                    Write-Host "  Docker: Not available" -ForegroundColor Red
                }
            }
        } else {
            Write-Host "Configuration: .env file missing!" -ForegroundColor Red
        }
        
        # Check Label Studio
        $labelStudioRunning = netstat -ano | Select-String ":8080" -Quiet
        if ($labelStudioRunning) {
            Write-Host "Label Studio: Running on port 8080" -ForegroundColor Green
        } else {
            Write-Host "Label Studio: Not running" -ForegroundColor Yellow
        }
        
        Write-Host ""
        Write-Host "Quick Links:" -ForegroundColor Cyan
        Write-Host "  Langfuse Cloud: https://cloud.langfuse.com"
        Write-Host "  Langfuse Local: http://localhost:3000 (if using Docker)"
        Write-Host "  Label Studio: http://localhost:8080"
        Write-Host "  Streamlit: http://localhost:8501 (when running)"
    }
    
    "clean" {
        Write-Host "Cleaning generated files..." -ForegroundColor Yellow
        
        # Remove generated files
        $filesToRemove = @(
            "annotation\labelstudio_tasks.json",
            "annotation\labelstudio_annotations.json",
            "evaluation\quality_trends.png"
        )
        
        foreach ($file in $filesToRemove) {
            if (Test-Path $file) {
                Remove-Item $file
                Write-Host "  Removed: $file" -ForegroundColor Gray
            }
        }
        
        Write-Host "✓ Cleanup complete" -ForegroundColor Green
    }
    
    "help" {
        Show-Help
    }
    
    default {
        Write-Host "Unknown command: $Command" -ForegroundColor Red
        Write-Host ""
        Show-Help
    }
}
