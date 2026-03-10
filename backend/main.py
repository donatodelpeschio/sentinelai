"""
SentinelAI Backend API
Main FastAPI application for code and log analysis
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
import json
import httpx
from datetime import datetime
from pathlib import Path

# Import analyzers
from analyzers.log_analyzer import LogAnalyzer
from analyzers.security_analyzer import SecurityAnalyzer

app = FastAPI(
    title="SentinelAI API",
    description="AI-powered code and log analysis platform",
    version="0.1.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://ollama:11434")
ANALYSIS_PATH = "/analysis"
REPORTS_PATH = "/app/reports"

# Ensure reports directory exists
Path(REPORTS_PATH).mkdir(parents=True, exist_ok=True)

# Models
class AnalysisRequest(BaseModel):
    project_path: str
    analysis_types: List[str] = ["security", "logs"]
    ollama_model: str = "llama3.2"

class AnalysisStatus(BaseModel):
    task_id: str
    status: str
    progress: int
    result: Optional[Dict[str, Any]] = None

# In-memory task storage (use Redis in production)
analysis_tasks: Dict[str, AnalysisStatus] = {}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "SentinelAI",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    # Check Ollama connection
    ollama_status = "unknown"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_HOST}/api/tags", timeout=5.0)
            ollama_status = "healthy" if response.status_code == 200 else "unhealthy"
    except Exception as e:
        ollama_status = f"error: {str(e)}"
    
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "api": "healthy",
            "ollama": ollama_status
        }
    }


@app.get("/ollama/models")
async def list_ollama_models():
    """List available Ollama models"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_HOST}/api/tags", timeout=10.0)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch Ollama models: {str(e)}")


@app.post("/ollama/pull")
async def pull_ollama_model(model_name: str):
    """Pull an Ollama model"""
    try:
        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.post(
                f"{OLLAMA_HOST}/api/pull",
                json={"name": model_name}
            )
            return {"status": "success", "model": model_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to pull model: {str(e)}")


@app.post("/analyze")
async def start_analysis(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """Start a new analysis task"""
    import uuid
    task_id = str(uuid.uuid4())
    
    # Initialize task status
    analysis_tasks[task_id] = AnalysisStatus(
        task_id=task_id,
        status="queued",
        progress=0
    )
    
    # Add background task
    background_tasks.add_task(
        run_analysis,
        task_id=task_id,
        project_path=request.project_path,
        analysis_types=request.analysis_types,
        model=request.ollama_model
    )
    
    return {"task_id": task_id, "status": "queued"}


@app.get("/analyze/{task_id}")
async def get_analysis_status(task_id: str):
    """Get analysis task status"""
    if task_id not in analysis_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return analysis_tasks[task_id]


@app.get("/reports/{task_id}")
async def get_report(task_id: str):
    """Download analysis report"""
    report_path = Path(REPORTS_PATH) / f"{task_id}.json"
    
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    
    return FileResponse(
        path=report_path,
        media_type="application/json",
        filename=f"sentinelai_report_{task_id}.json"
    )


async def run_analysis(task_id: str, project_path: str, analysis_types: List[str], model: str):
    """Background task to run analysis"""
    try:
        # Update status
        analysis_tasks[task_id].status = "running"
        analysis_tasks[task_id].progress = 10
        
        results = {
            "task_id": task_id,
            "timestamp": datetime.utcnow().isoformat(),
            "project_path": project_path,
            "analyses": {}
        }
        
        # Run security analysis
        if "security" in analysis_types:
            analysis_tasks[task_id].progress = 30
            security_analyzer = SecurityAnalyzer(OLLAMA_HOST, model)
            security_results = await security_analyzer.analyze(ANALYSIS_PATH)
            results["analyses"]["security"] = security_results
        
        # Run log analysis
        if "logs" in analysis_types:
            analysis_tasks[task_id].progress = 60
            log_analyzer = LogAnalyzer(OLLAMA_HOST, model)
            log_results = await log_analyzer.analyze(ANALYSIS_PATH)
            results["analyses"]["logs"] = log_results
        
        # Save report
        analysis_tasks[task_id].progress = 90
        report_path = Path(REPORTS_PATH) / f"{task_id}.json"
        with open(report_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Update status
        analysis_tasks[task_id].status = "completed"
        analysis_tasks[task_id].progress = 100
        analysis_tasks[task_id].result = results
        
    except Exception as e:
        analysis_tasks[task_id].status = "failed"
        analysis_tasks[task_id].result = {"error": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
