from __future__ import annotations

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class DevelopRequest(BaseModel):
    requirement: str = Field(..., description="产品需求描述", min_length=10, max_length=5000)
    enable_code_review: bool = Field(default=True, description="是否启用代码评审")


class DevelopResponse(BaseModel):
    project_id: str
    status: str
    requirement: str
    outputs: Dict[str, Any]


class DevelopProgress(BaseModel):
    project_id: str
    current_step: str
    total_steps: int
    current_step_index: int
    message: str
