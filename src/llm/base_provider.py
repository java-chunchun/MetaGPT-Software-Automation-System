from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional
import time
import logging
from functools import wraps

logger = logging.getLogger(__name__)


def retry(max_retries: int = 3, delay: float = 1.0, backoff: float = 2.0):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        logger.warning(
                            f"LLM调用失败 (尝试 {attempt + 1}/{max_retries}): {e}, "
                            f"{current_delay}秒后重试..."
                        )
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        logger.error(f"LLM调用失败，已达最大重试次数: {e}")
            raise last_exception
        return wrapper
    return decorator


class BaseLLMProvider(ABC):
    def __init__(self, model: str, temperature: float = 0.2, max_retries: int = 3):
        self.model = model
        self.temperature = temperature
        self.max_retries = max_retries

    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        pass

    @abstractmethod
    async def agenerate(self, system_prompt: str, user_prompt: str) -> str:
        pass

    @abstractmethod
    async def stream_generate(
        self, system_prompt: str, user_prompt: str
    ) -> AsyncIterator[str]:
        pass

    def _validate_input(self, system_prompt: str, user_prompt: str) -> bool:
        if not system_prompt or not isinstance(system_prompt, str):
            raise ValueError("system_prompt 必须是非空字符串")
        if not user_prompt or not isinstance(user_prompt, str):
            raise ValueError("user_prompt 必须是非空字符串")
        return True
