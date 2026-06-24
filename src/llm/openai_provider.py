import logging
from typing import AsyncIterator

from langchain_openai import ChatOpenAI

try:
    from langchain_core.messages import HumanMessage, SystemMessage
except ImportError:
    try:
        from langchain.schema import HumanMessage, SystemMessage
    except ImportError:
        from langchain.schema.messages import HumanMessage, SystemMessage

from .base_provider import BaseLLMProvider, retry

logger = logging.getLogger(__name__)


class OpenAIProvider(BaseLLMProvider):
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4-turbo-preview",
        temperature: float = 0.2,
        max_retries: int = 3,
        base_url: str = None,
        timeout: int = 300,
    ):
        super().__init__(model=model, temperature=temperature, max_retries=max_retries)
        self.api_key = api_key
        self.base_url = base_url
        self.timeout = timeout

        self._llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=0,
        )
        self._stream_llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=api_key,
            base_url=base_url,
            streaming=True,
            timeout=timeout,
        )

    @retry(max_retries=3, delay=5.0, backoff=2.0)
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        self._validate_input(system_prompt, user_prompt)

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        logger.info(f"调用 OpenAI API，模型: {self.model}，超时: {self.timeout}秒")
        response = self._llm.invoke(messages)
        logger.info("OpenAI API 调用成功")

        return response.content

    async def agenerate(self, system_prompt: str, user_prompt: str) -> str:
        self._validate_input(system_prompt, user_prompt)

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        logger.info(f"异步调用 OpenAI API，模型: {self.model}")
        response = await self._llm.ainvoke(messages)
        logger.info("OpenAI API 异步调用成功")

        return response.content

    async def stream_generate(
        self, system_prompt: str, user_prompt: str
    ) -> AsyncIterator[str]:
        self._validate_input(system_prompt, user_prompt)

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        logger.info(f"流式调用 OpenAI API，模型: {self.model}")

        async for chunk in self._stream_llm.astream(messages):
            if chunk.content:
                yield chunk.content
