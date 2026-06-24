import json
import uuid
import time
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class ProjectRecord:
    def __init__(
        self,
        project_id: str,
        requirement: str,
        outputs: Dict[str, Any],
        created_at: float = None,
        status: str = "completed",
    ):
        self.project_id = project_id
        self.requirement = requirement
        self.outputs = outputs
        self.created_at = created_at or time.time()
        self.status = status

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "requirement": self.requirement,
            "outputs": self.outputs,
            "created_at": self.created_at,
            "created_at_str": datetime.fromtimestamp(self.created_at).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProjectRecord":
        return cls(
            project_id=data["project_id"],
            requirement=data["requirement"],
            outputs=data.get("outputs", {}),
            created_at=data.get("created_at", time.time()),
            status=data.get("status", "completed"),
        )


class ProjectHistory:
    def __init__(self, history_dir: str, max_records: int = 100):
        self.history_dir = Path(history_dir)
        self.history_dir.mkdir(parents=True, exist_ok=True)
        self.max_records = max_records
        self.index_file = self.history_dir / "index.json"

    def _load_index(self) -> List[Dict[str, Any]]:
        if not self.index_file.exists():
            return []
        try:
            with open(self.index_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    def _save_index(self, index: List[Dict[str, Any]]):
        with open(self.index_file, "w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False, indent=2)

    def save_project(self, requirement: str, outputs: Dict[str, Any]) -> str:
        project_id = str(uuid.uuid4())[:8]

        record = ProjectRecord(
            project_id=project_id,
            requirement=requirement,
            outputs=outputs,
            status="completed",
        )

        project_file = self.history_dir / f"{project_id}.json"
        with open(project_file, "w", encoding="utf-8") as f:
            json.dump(record.to_dict(), f, ensure_ascii=False, indent=2)

        index = self._load_index()
        index.insert(0, {
            "project_id": project_id,
            "requirement": requirement[:100] + "..." if len(requirement) > 100 else requirement,
            "created_at": record.created_at,
            "created_at_str": datetime.fromtimestamp(record.created_at).strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "status": "completed",
        })

        if len(index) > self.max_records:
            old_index = index[self.max_records:]
            for item in old_index:
                old_file = self.history_dir / f"{item['project_id']}.json"
                if old_file.exists():
                    old_file.unlink()
            index = index[:self.max_records]

        self._save_index(index)
        logger.info(f"项目已保存: {project_id}")

        return project_id

    def get_project(self, project_id: str) -> Optional[ProjectRecord]:
        project_file = self.history_dir / f"{project_id}.json"
        if not project_file.exists():
            return None
        try:
            with open(project_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            return ProjectRecord.from_dict(data)
        except (json.JSONDecodeError, IOError):
            return None

    def list_projects(self, limit: int = 20) -> List[Dict[str, Any]]:
        index = self._load_index()
        return index[:limit]

    def delete_project(self, project_id: str) -> bool:
        project_file = self.history_dir / f"{project_id}.json"
        if project_file.exists():
            project_file.unlink()

        index = self._load_index()
        new_index = [item for item in index if item["project_id"] != project_id]
        self._save_index(new_index)

        logger.info(f"项目已删除: {project_id}")
        return True

    def get_stats(self) -> Dict[str, Any]:
        index = self._load_index()
        return {
            "total_projects": len(index),
            "max_records": self.max_records,
        }
