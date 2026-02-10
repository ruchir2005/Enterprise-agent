"""
FastAPI Backend for Enterprise Agent System.
Provides REST API endpoints for the V0 frontend.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import json
import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.ceo_orchestrator import CEOOrchestrator
from core.enterprise_memory import reset_enterprise_memory
from core.audit_logger import reset_audit_logger

app = FastAPI(
    title="Enterprise Agent API",
    description="Agentic Enterprise Operating System API",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your V0 domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class DirectiveRequest(BaseModel):
    directive: str
    mock_mode: Optional[bool] = False


class DirectiveResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


# Store last result for quick access
last_result: Dict[str, Any] = {}


@app.get("/")
async def root():
    return {
        "status": "active",
        "system": "Agentic Enterprise Operating System",
        "version": "1.0.0",
        "endpoints": ["/execute", "/status", "/last-result", "/health"]
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "agents": 6, "governance": "active"}


@app.post("/execute", response_model=DirectiveResponse)
async def execute_directive(request: DirectiveRequest):
    """Execute a CEO directive and return the enterprise plan."""
    global last_result
    
    try:
        # Reset state for fresh execution
        reset_enterprise_memory()
        reset_audit_logger()
        
        # Set mock mode if requested
        if request.mock_mode:
            os.environ["MOCK_MODE"] = "true"
        
        # Execute the directive
        ceo = CEOOrchestrator()
        result = ceo.execute(request.directive)
        
        # Store for quick access
        last_result = result
        
        return DirectiveResponse(success=True, data=result)
        
    except Exception as e:
        return DirectiveResponse(success=False, error=str(e))


@app.get("/last-result")
async def get_last_result():
    """Get the last execution result."""
    if not last_result:
        raise HTTPException(status_code=404, detail="No execution result available")
    return last_result


@app.get("/status")
async def get_system_status():
    """Get current system status."""
    return {
        "status": "ready",
        "agents": [
            {"name": "Sales Agent", "status": "active"},
            {"name": "Marketing Agent", "status": "active"},
            {"name": "Finance Agent", "status": "active"},
            {"name": "Operations Agent", "status": "active"},
            {"name": "Support Agent", "status": "active"},
            {"name": "HR Agent", "status": "active"},
        ],
        "constraints": {
            "budget_ceiling": 10000000,
            "max_headcount": 120,
            "current_headcount": 95
        }
    }


@app.get("/sample-directives")
async def get_sample_directives():
    """Get sample CEO directives for the frontend."""
    return {
        "directives": [
            "Increase market share by 15% this quarter while reducing customer churn by 25%",
            "Reduce customer churn by 30% without increasing marketing spend",
            "Launch a new term insurance product targeting millennials within 3 months",
            "Cut operational costs by 20% while maintaining service quality",
            "Expand to 3 new cities by Q2 with minimal budget increase"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    print("\n🚀 Starting Enterprise Agent API Server...")
    print("📍 API Docs: http://localhost:8000/docs")
    print("📍 Frontend should call: http://localhost:8000/execute\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
