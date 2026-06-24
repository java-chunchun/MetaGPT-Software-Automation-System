import os
import sys
import pytest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from roles.base_role import BaseRole, RoleResult
from roles.product_manager import ProductManager
from roles.architect import Architect
from roles.project_manager import ProjectManager
from roles.engineer import Engineer
from roles.test_engineer import TestEngineer
from roles.code_reviewer import CodeReviewer
from roles.role_factory import RoleFactory, RoleType


class TestBaseRole:
    def test_role_result(self):
        result = RoleResult(content="test content", path="/tmp/test.md")
        assert result.content == "test content"
        assert result.path == "/tmp/test.md"
        assert result.metadata == {}

        data = result.to_dict()
        assert data["content"] == "test content"
        assert data["path"] == "/tmp/test.md"

    def test_role_result_with_metadata(self):
        result = RoleResult(
            content="test",
            path="/test.md",
            metadata={"role": "pm", "time": 123},
        )
        assert result.metadata["role"] == "pm"
        assert result.to_dict()["metadata"]["time"] == 123


class TestProductManager:
    def test_product_manager_init(self, mock_llm, temp_dir, mock_config):
        pm = ProductManager(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        assert pm.role_name == "产品经理"
        assert pm.output_filename == "PRD.md"

    def test_product_manager_validate_input(self, mock_llm, temp_dir, mock_config):
        pm = ProductManager(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        assert pm.validate_input({"requirement": "test"}) is True
        assert pm.validate_input({}) is False
        assert pm.validate_input({"requirement": ""}) is False

    def test_product_manager_execute(self, mock_llm, temp_dir, mock_config):
        pm = ProductManager(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        result = pm.execute({"requirement": "开发一个图书管理系统"})
        assert isinstance(result, RoleResult)
        assert len(result.content) > 0
        assert Path(result.path).exists()
        assert result.metadata["role"] == "产品经理"

    def test_product_manager_prompt_content(self, mock_llm, temp_dir, mock_config):
        pm = ProductManager(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        system_prompt = pm.get_system_prompt()
        user_prompt = pm.get_user_prompt({"requirement": "test需求"})

        assert "产品经理" in system_prompt
        assert "PRD" in system_prompt
        assert "test需求" in user_prompt
        assert "功能需求" in user_prompt
        assert "验收标准" in user_prompt


class TestArchitect:
    def test_architect_init(self, mock_llm, temp_dir, mock_config):
        arch = Architect(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        assert arch.role_name == "架构师"
        assert arch.output_filename == "架构设计.md"

    def test_architect_validate_input(self, mock_llm, temp_dir, mock_config):
        arch = Architect(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        assert arch.validate_input({"prd": "test prd"}) is True
        assert arch.validate_input({}) is False

    def test_architect_execute(self, mock_llm, temp_dir, mock_config):
        arch = Architect(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        result = arch.execute({"prd": "测试PRD文档内容"})
        assert isinstance(result, RoleResult)
        assert Path(result.path).exists()


class TestRoleFactory:
    def test_create_product_manager(self, mock_llm, temp_dir, mock_config):
        factory = RoleFactory(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        role = factory.create_role(RoleType.PRODUCT_MANAGER)
        assert isinstance(role, ProductManager)
        assert role.role_name == "产品经理"

    def test_create_architect(self, mock_llm, temp_dir, mock_config):
        factory = RoleFactory(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        role = factory.create_role(RoleType.ARCHITECT)
        assert isinstance(role, Architect)
        assert role.role_name == "架构师"

    def test_create_all_roles(self, mock_llm, temp_dir, mock_config):
        factory = RoleFactory(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        roles = factory.create_all_roles()
        assert len(roles) == len(RoleType)
        for role_type in RoleType:
            assert role_type in roles

    def test_invalid_role_type(self, mock_llm, temp_dir, mock_config):
        factory = RoleFactory(
            llm=mock_llm,
            output_dir=temp_dir,
            config=mock_config,
        )
        with pytest.raises(ValueError):
            factory.create_role("invalid_type")

    def test_get_role_name(self):
        assert RoleFactory.get_role_name(RoleType.PRODUCT_MANAGER) == "产品经理"
        assert RoleFactory.get_role_name(RoleType.ARCHITECT) == "架构师"
        assert RoleFactory.get_role_name(RoleType.ENGINEER) == "开发工程师"
