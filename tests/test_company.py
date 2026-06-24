import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from software_company import SoftwareCompany


class TestSoftwareCompany:
    def test_company_init(self, mock_config):
        with pytest.raises(Exception):
            SoftwareCompany(mock_config)

    def test_development_flow(self, monkeypatch, temp_dir, mock_config):
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")

        from roles import RoleFactory
        original_create_role = RoleFactory.create_role

        mock_output = {
            "prd": "Mock PRD 内容",
            "design": "Mock 架构设计",
            "plan": "Mock 开发计划",
            "code": "Mock 代码",
            "review": "Mock 评审报告",
            "tests": "Mock 测试用例",
        }

        call_count = 0

        class MockRole:
            def __init__(self, role_type, llm, output_dir, config):
                nonlocal call_count
                self.role_type = role_type
                self.output_dir = output_dir
                self._output_file = None

            def execute(self, context):
                nonlocal call_count
                call_count += 1
                from roles.base_role import RoleResult

                key_map = {
                    "PRODUCT_MANAGER": "prd",
                    "ARCHITECT": "design",
                    "PROJECT_MANAGER": "plan",
                    "ENGINEER": "code",
                    "CODE_REVIEWER": "review",
                    "TEST_ENGINEER": "tests",
                }
                key = key_map.get(self.role_type.name, "output")
                content = mock_output.get(key, "mock content")

                output_path = self.output_dir / f"{key}.md"
                output_path.write_text(content, encoding="utf-8")

                return RoleResult(
                    content=content,
                    path=str(output_path),
                    metadata={"role": self.role_type.name},
                )

        def mock_create_role(self, role_type):
            return MockRole(role_type, self.llm, self.output_dir, self.config)

        monkeypatch.setattr(RoleFactory, "create_role", mock_create_role)

        from software_company import SoftwareCompany

        company = SoftwareCompany(mock_config)
        results = company.develop("开发一个测试系统")

        assert "project_id" in results
        assert "prd" in results
        assert "design" in results
        assert "plan" in results
        assert "code" in results
        assert "review" in results
        assert "tests" in results
        assert call_count == 6

    def test_list_projects(self, monkeypatch, temp_dir, mock_config):
        from utils.history import ProjectHistory

        history = ProjectHistory(str(temp_dir / "output"))
        history.save_project("测试需求1", {})
        history.save_project("测试需求2", {})

        monkeypatch.setenv("OPENAI_API_KEY", "test-key")

        from software_company import SoftwareCompany

        company = SoftwareCompany(mock_config)
        company.history = history

        projects = company.list_projects()
        assert len(projects) == 2

    def test_clear_cache(self, monkeypatch, temp_dir, mock_config):
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")

        from software_company import SoftwareCompany

        company = SoftwareCompany(mock_config)
        company.cache.set("sys", "user", "model", "content")

        stats = company.cache.get_stats()
        assert stats["total"] == 1

        cleared = company.clear_cache()
        assert cleared >= 1

        stats = company.cache.get_stats()
        assert stats["total"] == 0

    def test_get_stats(self, monkeypatch, temp_dir, mock_config):
        monkeypatch.setenv("OPENAI_API_KEY", "test-key")

        from software_company import SoftwareCompany

        company = SoftwareCompany(mock_config)
        stats = company.get_stats()

        assert "cache" in stats
        assert "history" in stats
        assert "config" in stats
