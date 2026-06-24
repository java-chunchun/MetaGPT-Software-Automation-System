import os
import sys
import pytest
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from utils.history import ProjectHistory, ProjectRecord


class TestProjectRecord:
    def test_record_creation(self):
        record = ProjectRecord(
            project_id="test123",
            requirement="测试需求",
            outputs={"prd": {"path": "/tmp/prd.md"}},
            status="completed",
        )
        assert record.project_id == "test123"
        assert record.requirement == "测试需求"
        assert record.status == "completed"
        assert "prd" in record.outputs

    def test_record_to_dict(self):
        record = ProjectRecord(
            project_id="test123",
            requirement="测试需求",
            outputs={},
        )
        data = record.to_dict()
        assert data["project_id"] == "test123"
        assert data["requirement"] == "测试需求"
        assert "created_at_str" in data
        assert "status" in data

    def test_record_from_dict(self):
        data = {
            "project_id": "test456",
            "requirement": "从字典创建",
            "outputs": {"code": {"path": "/code.py"}},
            "created_at": time.time(),
            "status": "completed",
        }
        record = ProjectRecord.from_dict(data)
        assert record.project_id == "test456"
        assert record.requirement == "从字典创建"
        assert record.status == "completed"


class TestProjectHistory:
    def test_history_init(self, temp_dir):
        history = ProjectHistory(str(temp_dir / "history"), max_records=50)
        assert history.max_records == 50

    def test_save_project(self, temp_dir):
        history = ProjectHistory(str(temp_dir / "history"))

        project_id = history.save_project(
            "测试需求描述",
            {"prd": {"path": "/test/prd.md", "content": "test"}},
        )

        assert project_id is not None
        assert len(project_id) == 8

    def test_get_project(self, temp_dir):
        history = ProjectHistory(str(temp_dir / "history"))

        outputs = {"prd": {"path": "/test/prd.md", "content": "test content"}}
        project_id = history.save_project("测试需求", outputs)

        record = history.get_project(project_id)
        assert record is not None
        assert record.project_id == project_id
        assert record.requirement == "测试需求"
        assert "prd" in record.outputs

    def test_get_nonexistent_project(self, temp_dir):
        history = ProjectHistory(str(temp_dir / "history"))
        assert history.get_project("nonexistent") is None

    def test_list_projects(self, temp_dir):
        history = ProjectHistory(str(temp_dir / "history"))

        for i in range(5):
            history.save_project(f"需求{i}", {"output": f"content{i}"})

        projects = history.list_projects(limit=3)
        assert len(projects) == 3

        all_projects = history.list_projects(limit=20)
        assert len(all_projects) == 5

    def test_list_projects_order(self, temp_dir):
        history = ProjectHistory(str(temp_dir / "history"))

        history.save_project("第一个需求", {})
        time.sleep(0.01)
        history.save_project("第二个需求", {})
        time.sleep(0.01)
        history.save_project("第三个需求", {})

        projects = history.list_projects()
        assert len(projects) == 3
        assert "第三个需求" in projects[0]["requirement"]

    def test_delete_project(self, temp_dir):
        history = ProjectHistory(str(temp_dir / "history"))

        project_id = history.save_project("要删除的需求", {})
        assert history.get_project(project_id) is not None

        result = history.delete_project(project_id)
        assert result is True
        assert history.get_project(project_id) is None

    def test_max_records_limit(self, temp_dir):
        history = ProjectHistory(str(temp_dir / "history"), max_records=3)

        for i in range(5):
            history.save_project(f"需求{i}", {})

        projects = history.list_projects()
        assert len(projects) == 3

    def test_get_stats(self, temp_dir):
        history = ProjectHistory(str(temp_dir / "history"), max_records=100)

        for i in range(10):
            history.save_project(f"需求{i}", {})

        stats = history.get_stats()
        assert stats["total_projects"] == 10
        assert stats["max_records"] == 100
