import os
import sys
import pytest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from config import Config


class TestConfig:
    def test_config_defaults(self):
        config = Config()
        assert config.env == "development"
        assert config.debug is False
        assert config.llm_provider == "openai"
        assert config.llm_model == "gpt-4-turbo-preview"
        assert config.temperature == 0.2
        assert config.max_retries == 3
        assert config.enable_cache is True
        assert config.cache_ttl == 3600

    def test_config_from_env(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "test-api-key-123")
        monkeypatch.setenv("ENV", "production")
        monkeypatch.setenv("DEBUG", "true")
        monkeypatch.setenv("TEMPERATURE", "0.5")
        monkeypatch.setenv("MAX_RETRIES", "5")

        config = Config.from_env()

        assert config.openai_api_key == "test-api-key-123"
        assert config.env == "production"
        assert config.debug is True
        assert config.temperature == 0.5
        assert config.max_retries == 5

    def test_config_validation_valid(self):
        config = Config(openai_api_key="sk-valid-key-123")
        assert config.validate() is True

    def test_config_validation_invalid_key(self):
        config = Config(openai_api_key="")
        assert config.validate() is False

        config2 = Config(openai_api_key="your-api-key-here")
        assert config2.validate() is False

    def test_config_validation_temperature(self):
        config = Config(openai_api_key="sk-test", temperature=-1)
        assert config.validate() is False

        config2 = Config(openai_api_key="sk-test", temperature=3)
        assert config2.validate() is False

        config3 = Config(openai_api_key="sk-test", temperature=1.0)
        assert config3.validate() is True

    def test_config_to_dict(self, mock_config):
        data = mock_config.to_dict()
        assert isinstance(data, dict)
        assert data["env"] == "test"
        assert data["debug"] is True
        assert data["llm_model"] == "gpt-3.5-turbo"
        assert "openai_api_key" not in data

    def test_config_path_resolution(self, temp_dir):
        config = Config(
            openai_api_key="test",
            output_dir="./test_output",
            cache_dir="./test_cache",
            log_dir="./test_logs",
        )

        assert Path(config.output_dir).is_absolute()
        assert Path(config.cache_dir).is_absolute()
        assert Path(config.log_dir).is_absolute()

    def test_config_ensure_dirs(self, temp_dir):
        output_dir = str(temp_dir / "output_test")
        cache_dir = str(temp_dir / "cache_test")
        log_dir = str(temp_dir / "logs_test")

        Config(
            openai_api_key="test",
            output_dir=output_dir,
            cache_dir=cache_dir,
            log_dir=log_dir,
        )

        assert Path(output_dir).exists()
        assert Path(cache_dir).exists()
        assert Path(log_dir).exists()
