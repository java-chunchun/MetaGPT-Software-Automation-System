from enum import Enum
from typing import Dict, Type

from .base_provider import BaseLLMProvider
from .openai_provider import OpenAIProvider
from ..config import Config


class LLMProviderType(Enum):
    OPENAI = "openai"


_PROVIDER_MAP: Dict[LLMProviderType, Type[BaseLLMProvider]] = {
    LLMProviderType.OPENAI: OpenAIProvider,
}


class LLMProviderFactory:
    @staticmethod
    def create(config: Config) -> BaseLLMProvider:
        provider_type = LLMProviderType(config.llm_provider)
        provider_class = _PROVIDER_MAP.get(provider_type)

        if not provider_class:
            raise ValueError(f"不支持的LLM提供商: {provider_type}")

        if provider_type == LLMProviderType.OPENAI:
            return OpenAIProvider(
                api_key=config.openai_api_key,
                model=config.llm_model,
                temperature=config.temperature,
                max_retries=config.max_retries,
                base_url=config.openai_base_url,
            )

        raise ValueError(f"无法创建LLM提供商: {provider_type}")
