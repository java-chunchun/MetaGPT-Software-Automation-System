import os
from typing import Optional
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv


def _get_env_bool(key: str, default: bool = False) -> bool:
    value = os.getenv(key, str(default)).lower()
    return value in ("true", "1", "yes", "on")


def _get_env_int(key: str, default: int = 0) -> int:
    try:
        return int(os.getenv(key, str(default)))
    except (ValueError, TypeError):
        return default


def _get_env_float(key: str, default: float = 0.0) -> float:
    try:
        return float(os.getenv(key, str(default)))
    except (ValueError, TypeError):
        return default


@dataclass
class Config:
    env: str = "development"
    debug: bool = False

    openai_api_key: str = ""
    openai_base_url: Optional[str] = None
    llm_provider: str = "openai"
    llm_model: str = "gpt-4-turbo-preview"
    temperature: float = 0.2
    max_retries: int = 3

    output_dir: str = "./output"
    cache_dir: str = "./cache"
    log_dir: str = "./logs"
    log_level: str = "INFO"

    enable_cache: bool = True
    cache_ttl: int = 3600

    enable_streaming: bool = False

    server_host: str = "0.0.0.0"
    server_port: int = 8000

    project_root: Path = field(default_factory=lambda: Path(__file__).parent.parent)

    def __post_init__(self):
        self._resolve_paths()
        self._ensure_dirs()

    def _resolve_paths(self):
        if not Path(self.output_dir).is_absolute():
            self.output_dir = str(self.project_root / self.output_dir)
        if not Path(self.cache_dir).is_absolute():
            self.cache_dir = str(self.project_root / self.cache_dir)
        if not Path(self.log_dir).is_absolute():
            self.log_dir = str(self.project_root / self.log_dir)

    def _ensure_dirs(self):
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
        Path(self.cache_dir).mkdir(parents=True, exist_ok=True)
        Path(self.log_dir).mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_env(cls, env_file: Optional[str] = None) -> "Config":
        if env_file:
            load_dotenv(env_file, override=True)
        else:
            load_dotenv(override=True)

        return cls(
            env=os.getenv("ENV", "development"),
            debug=_get_env_bool("DEBUG", False),

            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            openai_base_url=os.getenv("OPENAI_BASE_URL", None),
            llm_provider=os.getenv("LLM_PROVIDER", "openai"),
            llm_model=os.getenv("LLM_MODEL", "gpt-4-turbo-preview"),
            temperature=_get_env_float("TEMPERATURE", 0.2),
            max_retries=_get_env_int("MAX_RETRIES", 3),

            output_dir=os.getenv("OUTPUT_DIR", "./output"),
            cache_dir=os.getenv("CACHE_DIR", "./cache"),
            log_dir=os.getenv("LOG_DIR", "./logs"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),

            enable_cache=_get_env_bool("ENABLE_CACHE", True),
            cache_ttl=_get_env_int("CACHE_TTL", 3600),

            enable_streaming=_get_env_bool("ENABLE_STREAMING", False),

            server_host=os.getenv("SERVER_HOST", "0.0.0.0"),
            server_port=_get_env_int("SERVER_PORT", 8000),
        )

    def validate(self) -> bool:
        if not self.openai_api_key or self.openai_api_key == "your-api-key-here":
            return False
        if self.temperature < 0 or self.temperature > 2:
            return False
        if self.max_retries < 0 or self.max_retries > 10:
            return False
        return True

    def to_dict(self) -> dict:
        return {
            "env": self.env,
            "debug": self.debug,
            "llm_provider": self.llm_provider,
            "llm_model": self.llm_model,
            "temperature": self.temperature,
            "output_dir": self.output_dir,
            "enable_cache": self.enable_cache,
            "server_host": self.server_host,
            "server_port": self.server_port,
        }
