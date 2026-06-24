import logging
from typing import List, Dict, Any

from fastapi import APIRouter, HTTPException, Request

from ..deps import get_company

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("", summary="获取项目列表")
async def list_projects(request: Request, limit: int = 20):
    """获取历史项目列表"""
    company = get_company(request.app.state.config)
    projects = company.list_projects(limit)
    return {"projects": projects, "total": len(projects)}


@router.get("/{project_id}", summary="获取项目详情")
async def get_project(project_id: str, request: Request):
    """根据项目ID获取完整的项目详情和产出物"""
    company = get_company(request.app.state.config)
    project = company.get_project(project_id)

    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    return project.to_dict()


@router.get("/{project_id}/output/{output_type}", summary="获取项目产出物内容")
async def get_project_output(project_id: str, output_type: str, request: Request):
    """
    获取特定类型的产出物内容。

    - **output_type**: prd / design / plan / code / review / tests
    """
    company = get_company(request.app.state.config)
    project = company.get_project(project_id)

    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if output_type not in project.outputs:
        raise HTTPException(status_code=404, detail=f"产出物类型 {output_type} 不存在")

    output = project.outputs[output_type]
    return {"type": output_type, "content": output.get("content", ""), "path": output.get("path", "")}
