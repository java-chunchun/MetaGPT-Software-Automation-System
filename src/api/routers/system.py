import logging
from typing import Dict, Any

from fastapi import APIRouter, Request

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/stats", summary="获取系统统计信息")
async def get_system_stats(request: Request):
    """获取系统的统计信息，包括缓存、历史项目等"""
    from ..deps import get_company

    company = get_company(request.app.state.config)
    stats = company.get_stats()
    return stats


@router.get("/config", summary="获取系统配置")
async def get_system_config(request: Request):
    """获取系统的配置信息（隐藏敏感信息）"""
    config = request.app.state.config
    return {
        "env": config.env,
        "debug": config.debug,
        "llm_provider": config.llm_provider,
        "llm_model": config.llm_model,
        "temperature": config.temperature,
        "enable_cache": config.enable_cache,
        "cache_ttl": config.cache_ttl,
        "output_dir": config.output_dir,
    }


@router.post("/cache/clear", summary="清除缓存")
async def clear_cache(request: Request):
    """清除所有LLM缓存"""
    from ..deps import get_company

    company = get_company(request.app.state.config)
    count = company.clear_cache()
    return {"message": f"已清除 {count} 个缓存文件", "cleared_count": count}


@router.get("/roles", summary="获取角色列表")
async def get_roles():
    """获取系统中的所有角色及其职责"""
    from src.roles import RoleType, RoleFactory

    roles = []
    for role_type in RoleType:
        roles.append({
            "key": role_type.value,
            "name": RoleFactory.get_role_name(role_type),
        })

    return {"roles": roles}
