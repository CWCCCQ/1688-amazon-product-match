from __future__ import annotations

from fastapi import FastAPI, HTTPException

from .db import get_report, init_db, log_event, new_task
from .models import TaskRequest
from .runner import run_task

app = FastAPI(title="ETL Game API", version="0.1.0")


@app.on_event("startup")
def _startup() -> None:
    init_db()


@app.post("/tasks")
def create_task(req: TaskRequest):
    task_id = new_task(req.model_dump())
    log_event(task_id, "TaskCreated", req.model_dump())
    report = run_task(req, task_id=task_id)
    return report


@app.get("/reports/{task_id}")
def read_report(task_id: str):
    rep = get_report(task_id)
    if not rep:
        raise HTTPException(status_code=404, detail="report not found")
    return rep
