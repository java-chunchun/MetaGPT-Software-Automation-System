import asyncio
import logging
from typing import Dict, Any

from fastapi import APIRouter, HTTPException, BackgroundTasks, Request
from fastapi.responses import JSONResponse

from ..schemas import DevelopRequest, DevelopResponse
from ..deps import get_company

logger = logging.getLogger(__name__)

router = APIRouter()

_tasks: Dict[str, Dict[str, Any]] = {}


@router.post("", response_model=DevelopResponse, summary="启动开发流程")
async def start_development(request: DevelopRequest, req: Request):
    """
    启动完整的软件开发流程，从需求到代码和测试用例。

    - **requirement**: 产品需求描述
    - **enable_code_review**: 是否启用代码评审
    """
    company = get_company(req.app.state.config)

    try:
        results = company.develop(request.requirement)

        return DevelopResponse(
            project_id=results["project_id"],
            status="completed",
            requirement=request.requirement,
            outputs={
                "prd": results["prd"],
                "design": results["design"],
                "plan": results["plan"],
                "code": results["code"],
                "review": results.get("review"),
                "tests": results["tests"],
            },
        )
    except Exception as e:
        logger.error(f"开发流程失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"开发流程失败: {str(e)}")


@router.post("/async", summary="异步启动开发流程")
async def start_development_async(
    request: DevelopRequest, background_tasks: BackgroundTasks, req: Request
):
    """
    异步启动开发流程，返回任务ID后可通过查询接口获取进度。"""
    import uuid

    task_id = str(uuid.uuid4())[:8]

    _tasks[task_id] = {
        "status": "running",
        "current_step": "初始化",
        "current_step_index": 0,
        "progress": 0,
        "result": None,
        "error": None,
        "outputs": {},
    }

    def progress_callback(step: int, step_name: str, message: str = "", content: str = ""):
        task = _tasks.get(task_id)
        if task:
            task["current_step"] = step_name
            task["current_step_index"] = step
            task["progress"] = int((step / 6) * 100)
            step_keys = ["", "prd", "design", "plan", "code", "review", "tests"]
            step_key = step_keys[step] if step < len(step_keys) else ""
            if step_key and content:
                task["outputs"][step_key] = {"content": content, "path": ""}

    async def run_development():
        try:
            company = get_company(req.app.state.config)
            results = company.develop(request.requirement, progress_callback=progress_callback)
            _tasks[task_id]["status"] = "completed"
            _tasks[task_id]["result"] = results
            _tasks[task_id]["progress"] = 100
            _tasks[task_id]["outputs"] = {
                "prd": results["prd"],
                "design": results["design"],
                "plan": results["plan"],
                "code": results["code"],
                "review": results.get("review"),
                "tests": results["tests"],
            }
        except Exception as e:
            logger.error(f"异步开发失败: {e}", exc_info=True)
            _tasks[task_id]["status"] = "failed"
            _tasks[task_id]["error"] = str(e)

    background_tasks.add_task(run_development)

    return {"task_id": task_id, "status": "running", "message": "开发任务已启动"}


@router.get("/async/{task_id}", summary="查询异步开发进度")
async def get_development_status(task_id: str):
    """查询异步开发任务的进度和结果。"""
    task = _tasks.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    return {
        "task_id": task_id,
        "status": task["status"],
        "progress": task.get("progress", 0),
        "current_step": task.get("current_step", ""),
        "current_step_index": task.get("current_step_index", 0),
        "result": task.get("result"),
        "error": task.get("error"),
        "outputs": task.get("outputs", {}),
    }
