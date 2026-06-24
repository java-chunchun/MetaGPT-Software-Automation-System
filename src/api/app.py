from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from .routers import develop_router, project_router, system_router
from ..config import Config


def create_app(config: Config) -> FastAPI:
    app = FastAPI(
        title="MetaGPT 软件开发自动化系统",
        description="基于MetaGPT理念构建的软件开发自动化系统，模拟完整软件公司开发流程",
        version="2.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.state.config = config

    app.include_router(develop_router, prefix="/api/develop", tags=["开发流程"])
    app.include_router(project_router, prefix="/api/projects", tags=["项目管理"])
    app.include_router(system_router, prefix="/api/system", tags=["系统管理"])

    static_dir = Path(__file__).parent.parent.parent / "web" / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    examples_dir = Path(__file__).parent.parent.parent / "examples"
    if examples_dir.exists():
        app.mount("/static/examples", StaticFiles(directory=str(examples_dir)), name="examples")

    @app.get("/", tags=["首页"])
    async def root():
        return {
            "name": "MetaGPT 软件开发自动化系统",
            "version": "2.0.0",
            "docs": "/docs",
            "demo": "/static/index.html",
            "status": "running",
        }

    @app.get("/health", tags=["健康检查"])
    async def health_check():
        return {"status": "healthy"}

    return app
