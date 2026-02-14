from openai import AsyncOpenAI
from config import get_settings

from providers.base import BaseProvider


class OpenAIAdapter(BaseProvider):
    def __init__(self):
        self._client: AsyncOpenAI | None = None

    def _get_client(self) -> AsyncOpenAI:
        if self._client is None:
            key = get_settings().openai_api_key
            self._client = AsyncOpenAI(api_key=key)
        return self._client

    async def chat_completion(
        self,
        messages: list[dict],
        model: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> dict:
        client = self._get_client()
        kwargs = {"model": model, "messages": messages}
        if temperature is not None:
            kwargs["temperature"] = temperature
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        resp = await client.chat.completions.create(**kwargs)
        choice = resp.choices[0] if resp.choices else None
        message = choice.message if choice else None
        return {
            "id": resp.id,
            "model": resp.model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": message.role, "content": message.content or ""} if message else {"role": "assistant", "content": ""},
                    "finish_reason": choice.finish_reason if choice else "stop",
                }
            ],
            "usage": {
                "prompt_tokens": resp.usage.prompt_tokens if resp.usage else 0,
                "completion_tokens": resp.usage.completion_tokens if resp.usage else 0,
                "total_tokens": resp.usage.total_tokens if resp.usage else 0,
            },
        }

    def list_models(self) -> list[str]:
        return ["gpt-4o", "gpt-4o-mini", "gpt-3.5-turbo"]
