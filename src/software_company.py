import logging
from typing import Dict, Any
from pathlib import Path

from .roles import RoleFactory, RoleType
from .llm import LLMProviderFactory, BaseLLMProvider
from .config import Config
from .utils.cache import LLMCache
from .utils.history import ProjectHistory

logger = logging.getLogger(__name__)


class SoftwareCompany:
    def __init__(self, config: Config = None):
        self.config = config or Config.from_env()

        self.llm: BaseLLMProvider = LLMProviderFactory.create(self.config)

        self.cache = LLMCache(
            cache_dir=self.config.cache_dir,
            ttl=self.config.cache_ttl,
            enabled=self.config.enable_cache,
        )

        self.history = ProjectHistory(self.config.output_dir)

        self.output_dir = Path(self.config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.role_factory = RoleFactory(
            llm=self.llm,
            output_dir=self.output_dir,
            config=self.config,
        )

        self._setup_cached_llm()

        logger.info("软件公司初始化完成")

    def _setup_cached_llm(self):
        original_generate = self.llm.generate

        def cached_generate(system_prompt: str, user_prompt: str) -> str:
            if not self.config.enable_cache:
                return original_generate(system_prompt, user_prompt)

            cached = self.cache.get(
                system_prompt, user_prompt, self.config.llm_model
            )
            if cached is not None:
                return cached

            result = original_generate(system_prompt, user_prompt)

            self.cache.set(
                system_prompt, user_prompt, self.config.llm_model, result
            )

            return result

        self.llm.generate = cached_generate

    def develop(self, requirement: str, progress_callback=None) -> Dict[str, Any]:
        logger.info("\n" + "=" * 60)
        logger.info("启动软件开发流程")
        logger.info("=" * 60)
        logger.info(f"需求: {requirement[:100]}...")

        def _update_progress(step: int, step_name: str, message: str = "", content: str = ""):
            if progress_callback:
                try:
                    progress_callback(step, step_name, message, content)
                except Exception as e:
                    logger.warning(f"进度回调失败: {e}")

        context = {"requirement": requirement}

        _update_progress(1, "产品经理", "正在分析需求，生成PRD文档...")
        pm = self.role_factory.create_role(RoleType.PRODUCT_MANAGER)
        prd_result = pm.execute(context)
        context["prd"] = prd_result.content

        _update_progress(2, "架构师", "正在设计系统架构...", prd_result.content)
        architect = self.role_factory.create_role(RoleType.ARCHITECT)
        design_result = architect.execute(context)
        context["design"] = design_result.content

        _update_progress(3, "项目经理", "正在制定开发计划...", design_result.content)
        pm_role = self.role_factory.create_role(RoleType.PROJECT_MANAGER)
        plan_result = pm_role.execute(context)
        context["plan"] = plan_result.content

        _update_progress(4, "开发工程师", "正在编写核心代码...", plan_result.content)
        engineer = self.role_factory.create_role(RoleType.ENGINEER)
        code_result = engineer.execute(context)
        context["code"] = code_result.content

        _update_progress(5, "代码评审", "正在进行代码评审...", code_result.content)
        reviewer = self.role_factory.create_role(RoleType.CODE_REVIEWER)
        review_result = reviewer.execute(context)
        context["review"] = review_result.content

        _update_progress(6, "测试工程师", "正在编写测试用例...", review_result.content)
        test_engineer = self.role_factory.create_role(RoleType.TEST_ENGINEER)
        test_result = test_engineer.execute(context)
        context["tests"] = test_result.content

        results = {
            "requirement": requirement,
            "prd": prd_result.to_dict(),
            "design": design_result.to_dict(),
            "plan": plan_result.to_dict(),
            "code": code_result.to_dict(),
            "review": review_result.to_dict(),
            "tests": test_result.to_dict(),
            "output_dir": str(self.output_dir),
        }

        project_id = self.history.save_project(requirement, results)
        results["project_id"] = project_id

        _update_progress(7, "完成", "开发流程完成！", test_result.content)

        logger.info("\n" + "=" * 60)
        logger.info("软件开发流程完成")
        logger.info("=" * 60)
        logger.info(f"项目ID: {project_id}")
        logger.info(f"产出物保存在: {self.output_dir}")

        return results

    def get_project(self, project_id: str):
        return self.history.get_project(project_id)

    def list_projects(self, limit: int = 20):
        return self.history.list_projects(limit)

    def clear_cache(self) -> int:
        return self.cache.clear()

    def get_stats(self) -> Dict[str, Any]:
        return {
            "cache": self.cache.get_stats(),
            "history": self.history.get_stats(),
            "config": self.config.to_dict(),
        }
