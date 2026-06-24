from enum import Enum
from typing import Dict, Type
from pathlib import Path
from typing import TYPE_CHECKING

from .base_role import BaseRole
from .product_manager import ProductManager
from .architect import Architect
from .project_manager import ProjectManager
from .engineer import Engineer
from .test_engineer import TestEngineer
from .code_reviewer import CodeReviewer

if TYPE_CHECKING:
    from ..llm import BaseLLMProvider
    from ..config import Config


class RoleType(Enum):
    PRODUCT_MANAGER = "product_manager"
    ARCHITECT = "architect"
    PROJECT_MANAGER = "project_manager"
    ENGINEER = "engineer"
    TEST_ENGINEER = "test_engineer"
    CODE_REVIEWER = "code_reviewer"


_ROLE_MAP: Dict[RoleType, Type[BaseRole]] = {
    RoleType.PRODUCT_MANAGER: ProductManager,
    RoleType.ARCHITECT: Architect,
    RoleType.PROJECT_MANAGER: ProjectManager,
    RoleType.ENGINEER: Engineer,
    RoleType.TEST_ENGINEER: TestEngineer,
    RoleType.CODE_REVIEWER: CodeReviewer,
}


class RoleFactory:
    def __init__(self, llm, output_dir: Path, config):
        self.llm = llm
        self.output_dir = output_dir
        self.config = config

    def create_role(self, role_type: RoleType) -> BaseRole:
        role_class = _ROLE_MAP.get(role_type)
        if not role_class:
            raise ValueError(f"未知角色类型: {role_type}")
        return role_class(
            llm=self.llm,
            output_dir=self.output_dir,
            config=self.config,
        )

    def create_all_roles(self) -> Dict[RoleType, BaseRole]:
        return {
            role_type: self.create_role(role_type)
            for role_type in RoleType
        }

    @staticmethod
    def get_role_name(role_type: RoleType) -> str:
        role_class = _ROLE_MAP.get(role_type)
        if role_class:
            return role_class.role_name
        return str(role_type)
