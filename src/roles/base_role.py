from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, TYPE_CHECKING
from pathlib import Path
import logging

if TYPE_CHECKING:
    from ..llm import BaseLLMProvider
    from ..config import Config

logger = logging.getLogger(__name__)


class RoleResult:
    def __init__(self, content: str, path: str, metadata: Optional[Dict[str, Any]] = None):
        self.content = content
        self.path = path
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "path": self.path,
            "metadata": self.metadata,
        }


class BaseRole(ABC):
    role_name: str = "BaseRole"
    output_filename: str = "output.md"

    def __init__(self, llm, output_dir: Path, config):
        self.llm = llm
        self.output_dir = output_dir
        self.config = config
        self.output_dir.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def get_system_prompt(self) -> str:
        pass

    @abstractmethod
    def get_user_prompt(self, context: Dict[str, Any]) -> str:
        pass

    @abstractmethod
    def validate_input(self, context: Dict[str, Any]) -> bool:
        pass

    def pre_process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return context

    def post_process(self, content: str, context: Dict[str, Any]) -> str:
        return content

    def save_output(self, content: str) -> Path:
        output_path = self.output_dir / self.output_filename
        output_path.write_text(content, encoding="utf-8")
        logger.info(f"[{self.role_name}] 输出已保存: {output_path}")
        return output_path

    def execute(self, context: Dict[str, Any]) -> RoleResult:
        logger.info("=" * 60)
        logger.info(f"【{self.role_name}】开始执行")
        logger.info("=" * 60)

        if not self.validate_input(context):
            raise ValueError(f"[{self.role_name}] 输入验证失败")

        context = self.pre_process(context)

        system_prompt = self.get_system_prompt()
        user_prompt = self.get_user_prompt(context)

        content = self.llm.generate(system_prompt, user_prompt)

        content = self.post_process(content, context)

        output_path = self.save_output(content)

        logger.info(f"【{self.role_name}】执行完成")

        return RoleResult(
            content=content,
            path=str(output_path),
            metadata={"role": self.role_name},
        )
