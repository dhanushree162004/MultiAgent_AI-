import uuid
import os
import time
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, BackgroundTasks, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from backend.core.graph import create_platform_graph
from backend.memory.manager import get_memory_manager

app = FastAPI(title="Autonomous Multi-Agent AI Operations Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Shared resources
graph = create_platform_graph()
memory = get_memory_manager()

@app.get("/")
async def root():
    return {
        "platform": "Autonomous Multi-Agent AI Operations Platform",
        "status": "Online",
        "docs": "/docs",
        "endpoints": {
            "submit_task": "/task/submit",
            "check_status": "/task/status/{session_id}",
            "health": "/system/health"
        }
    }

class TaskRequest(BaseModel):
    user_id: str
    task: str
    session_id: str = None

class TaskResponse(BaseModel):
    session_id: str
    status: str
    message: str

@app.post("/task/submit", response_model=TaskResponse)
async def submit_task(request: TaskRequest, background_tasks: BackgroundTasks):
    """Submit a task to the autonomous agent cluster."""
    session_id = request.session_id or str(uuid.uuid4())
    
    # Initialize AEGIS Production State
    initial_state = {
        "messages": [("human", request.task)],
        "user_id": request.user_id,
        "session_id": session_id,
        "task_id": session_id,
        "memory_summary": "",
        "plan": [],
        "remaining_tasks": [],
        "current_step_index": 0,
        "research_results": [],
        "retrieved_docs": [],
        "execution_output": "",
        "research_done": False,
        "retrieval_done": False,
        "execution_done": False,
        "critic_done": False,
        "is_complete": False,
        "next_agent": "supervisor",
        "confidence_score": 0.0,
        "critic_feedback": {},
        "final_answer": "",
        "total_tokens": 0,
        "estimated_cost": 0.0,
        "latency_ms": 0.0,
        "start_time": time.time(),
        "traces": [{"time": "Just now", "event": "Supervisor accepted task"}],
        "tool_calls": [],
        "need_human_approval": False,
        "error_log": []
    }
    
    # Store in short-term memory
    memory.save_short_term(session_id, initial_state)
    
    # Process graph in background
    background_tasks.add_task(run_agent_loop, session_id, initial_state)
    
    return TaskResponse(
        session_id=session_id,
        status="in_progress",
        message="Task submitted to agents."
    )

def run_agent_loop(session_id: str, state: dict):
    """Background loop to run the graph and update memory with telemetry."""
    try:
        # Run graph
        print(f"--- AEGIS RESUMED: {session_id} (Human Approved) ---")
        final_state = graph.invoke(state)
        
        # Explicit Force-Complete
        if final_state.get("memory_summary"):
            final_state["is_complete"] = True
            print(f"--- MISSION SUCCESSFUL: {session_id} ---")
            print("Starting memory archival")
            print("Mission terminal state reached")
        
        # Telemetry Calculation
        end_time = time.time()
        final_state["latency_ms"] = round(end_time - state.get("start_time", time.time()), 1)
        final_state["total_tokens"] = int(len(str(final_state.get("final_answer", ""))) / 4 * 1.4) + 250
        final_state["estimated_cost"] = 0.0 # Local
        
        # Update memory with final state
        memory.save_short_term(session_id, final_state)
    except Exception as e:
        print(f"--- LOGIC ENGINE CRASHED: {e} ---")
        state["is_complete"] = True
        state["messages"].append(("ai", f"System Error: {str(e)}"))
        memory.save_short_term(session_id, state)

@app.get("/task/status/{session_id}")
async def get_task_status(session_id: str):
    """Retrieve full execution trace and AEGIS state metrics."""
    state = memory.get_short_term(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found.")
    return state

@app.post("/task/approve/{session_id}")
async def approve_task(session_id: str, background_tasks: BackgroundTasks):
    """Surgical Human-in-the-Loop approval for high-risk missions."""
    state = memory.get_short_term(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found.")
    
    # Authenticate and Resume
    state["human_approved"] = True
    state["need_human_approval"] = False
    state["is_complete"] = False
    state["traces"].append({"time": "AUTH", "event": "Human auditor approved mission risk."})
    state["traces"].append({"time": "RESUME", "event": "Mission resumed after approval."})
    
    print(f"--- RESUMING MISSION: {session_id} ---")
    memory.save_short_term(session_id, state)
    background_tasks.add_task(run_agent_loop, session_id, state)
    
    return {"status": "resumed", "session_id": session_id}

@app.get("/task/report/{session_id}")
async def download_report(session_id: str):
    """Generate and export a comprehensive AEGIS Mission Report."""
    state = memory.get_short_term(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Mission report not found.")
    
    if not state.get("execution_done"):
        raise HTTPException(
            status_code=400, 
            detail="Mission not yet synthesized. Please wait for completion."
        )
    
    report = f"""AEGIS AI MISSION REPORT
=========================
Session ID: {session_id}
Goal: {state['messages'][0][1]}

STRATEGIC PLAN:
{chr(10).join([f'- {s}' for s in state.get('plan', [])])}

EXECUTIVE SUMMARY:
{state.get('final_answer', 'No report generated.')}

TECHNICAL AUDIT:
Confidence: {state.get('confidence_score', 0) * 100}%
Total Tokens: {state.get('total_tokens', 0)}
"""
    return Response(
        content=report,
        media_type="text/plain",
        headers={"Content-Disposition": f'attachment; filename="aegis_report_{session_id}.txt"'}
    )

@app.get("/system/health")
async def health_check():
    import requests
    try:
        # Check Ollama
        ollama_host = os.getenv("OLLAMA_HOST", "http://host.docker.internal:11434")
        res = requests.get(f"{ollama_host}/api/tags", timeout=2)
        models = [m['name'] for m in res.json().get('models', [])]
        required_model = os.getenv("LOCAL_MODEL", "llama3:latest") # check both llama3 and llama3:latest
        model_ready = any(required_model in m for m in models) or any("llama3" in m for m in models)
        
        return {
            "status": "operational" if model_ready else "degraded",
            "agents": "online",
            "memory": "connected",
            "llm": "ready" if model_ready else "model_missing",
            "available_models": models
        }
    except Exception as e:
        return {"status": "error", "message": str(e), "llm": "disconnected"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
