import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException

from agents.orchestrator import orchestrator
from api.schemas import ExecuteRequest, MemorySnapshot, PlanRequest, TaskDetailResponse, TaskResponse
from database import db
from memory.memory_agent import memory_agent
from planner.planner_agent import planner_agent

router = APIRouter()


@router.post("/plan")
def create_plan(req: PlanRequest):
    """Preview the execution plan without running the browser - lets the UI
    show the AI Planner's breakdown before committing to a full run."""
    try:
        plan = planner_agent.create_plan(req.instruction)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Planner failed: {exc}") from exc
    return {
        "workflow": plan.workflow,
        "summary": plan.summary,
        "websites": plan.websites,
        "constraints": plan.constraints,
        "steps": plan.steps,
        "implemented": plan.implemented,
    }


@router.post("/execute", response_model=TaskResponse)
async def execute_task(req: ExecuteRequest, background_tasks: BackgroundTasks):
    """Kick off a full autonomous run. Returns immediately with a task id;
    the frontend polls GET /tasks/{id} (or /history) for live progress."""
    task_id = str(uuid.uuid4())
    db.create_task(task_id, req.instruction, workflow="pending")
    background_tasks.add_task(orchestrator.run_task, task_id, req.instruction)
    task = db.get_task(task_id)
    return task


@router.get("/tasks/{task_id}", response_model=TaskDetailResponse)
def get_task(task_id: str):
    task = db.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task["logs"] = db.get_logs(task_id)
    return task


@router.get("/history")
def get_history(limit: int = 50):
    return db.list_tasks(limit=limit)


@router.delete("/history")
def clear_history():
    db.delete_all_tasks()
    return {"status": "cleared"}


@router.get("/reports")
def get_reports(limit: int = 50):
    return db.list_reports(limit=limit)


@router.get("/memory", response_model=MemorySnapshot)
def get_memory():
    return memory_agent.snapshot()
