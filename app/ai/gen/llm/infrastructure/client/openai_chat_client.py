import httpx
from openai import APIConnectionError, APIStatusError, AsyncOpenAI
from openai.types.chat import ChatCompletionAssistantMessageParam, ChatCompletionSystemMessageParam, ChatCompletionUserMessageParam

from app.ai.gen.conversation.domain.models import AIAssistantResponse, AIMessage, Role, Usage
from app.ai.gen.llm.domain.exceptions.llm_exceptions import LLMClientError


class OpenAIChatClient:
    def __init__(self):
        self._proxy_url: str | None = None
        self._http_client: httpx.AsyncClient | None = None
        self._client: AsyncOpenAI | None = None

    async def _client_for(self, api_key: str, proxy_url: str | None) -> AsyncOpenAI:
        if self._http_client is None or proxy_url != self._proxy_url:
            if self._http_client is not None:
                await self._http_client.aclose()
            self._proxy_url = proxy_url
            self._http_client = httpx.AsyncClient(proxies=proxy_url) if proxy_url else httpx.AsyncClient()
            self._client = None
        if self._client is None:
            self._client = AsyncOpenAI(api_key=api_key, http_client=self._http_client)
            return self._client
        return self._client.with_options(api_key=api_key)

    async def generate(self, messages: list[AIMessage], api_key: str, model: str, proxy_url: str | None) -> AIAssistantResponse:
        payload = [self._to_chat_message(message) for message in messages]
        try:
            completion = await (await self._client_for(api_key, proxy_url)).chat.completions.create(
                model=model, messages=payload, reasoning_effort="none"
            )
        except (APIConnectionError, APIStatusError) as exc:
            raise LLMClientError(f"OpenAI недоступен: {exc}") from exc

        content = completion.choices[0].message.content or ""
        usage = completion.usage
        return AIAssistantResponse(
            message=content,
            usage=Usage(
                prompt_tokens=int(usage.prompt_tokens if usage else 0),
                completion_tokens=int(usage.completion_tokens if usage else 0),
                total_tokens=int(usage.total_tokens if usage else 0),
            ),
        )

    @staticmethod
    def _to_chat_message(
        message: AIMessage,
    ) -> ChatCompletionSystemMessageParam | ChatCompletionUserMessageParam | ChatCompletionAssistantMessageParam:
        if message.role == Role.SYSTEM:
            return ChatCompletionSystemMessageParam(role="system", content=message.content)
        if message.role == Role.ASSISTANT:
            return ChatCompletionAssistantMessageParam(role="assistant", content=message.content)
        return ChatCompletionUserMessageParam(role="user", content=message.content)
