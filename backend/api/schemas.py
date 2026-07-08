from typing import Any, Optional

from pydantic import BaseModel


class ExecuteRequest(BaseModel):
    instruction: str


class PlanRequest(BaseModel):
    instruction: str


class TaskResponse(BaseModel):
    id: str
    instruction: str
    workflow: str
    status: str
    plan_json: Optional[str] = None
    result_json: Optional[str] = None
    error: Optional[str] = None
    created_at: str
    updated_at: str


class LogEntry(BaseModel):
    timestamp: str
    level: str
    message: str


class TaskDetailResponse(TaskResponse):
    logs: list[LogEntry] = []


class MemorySnapshot(BaseModel):
    recent_tasks: list[dict[str, Any]]
    frequent_searches: list[dict[str, Any]]
    favorite_websites: list[dict[str, Any]]
