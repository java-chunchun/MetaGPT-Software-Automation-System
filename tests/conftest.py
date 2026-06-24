import sys
import os
import pytest
from pathlib import Path
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


@pytest.fixture
def temp_dir():
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def mock_config(temp_dir):
    from config import Config

    config = Config(
        env="test",
        debug=True,
        openai_api_key="test-key",
        llm_provider="openai",
        llm_model="gpt-3.5-turbo",
        temperature=0.7,
        max_retries=2,
        output_dir=str(temp_dir / "output"),
        cache_dir=str(temp_dir / "cache"),
        log_dir=str(temp_dir / "logs"),
        enable_cache=True,
        cache_ttl=3600,
    )
    return config


class MockLLMProvider:
    def __init__(self, model="test-model", temperature=0.2, **kwargs):
        self.model = model
        self.temperature = temperature
        self._responses = {}

    def set_response(self, system_prompt: str, user_prompt: str, response: str):
        key = system_prompt + user_prompt
        self._responses[key] = response

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        key = system_prompt + user_prompt
        if key in self._responses:
            return self._responses[key]
        return f"Mock response for: {user_prompt[:50]}..."

    async def agenerate(self, system_prompt: str, user_prompt: str) -> str:
        return self.generate(system_prompt, user_prompt)

    async def stream_generate(self, system_prompt: str, user_prompt: str):
        yield self.generate(system_prompt, user_prompt)


@pytest.fixture
def mock_llm():
    return MockLLMProvider()
