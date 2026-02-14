from abc import ABC, abstractmethod


class BaseProvider(ABC):
    @abstractmethod
    async def chat_completion(
        self,
        messages: list[dict],
        model: str,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> dict:
        """Return OpenAI-compatible response dict with choices, usage, etc."""
        pass

    @abstractmethod
    def list_models(self) -> list[str]:
        """Return list of model identifiers this provider supports."""
        pass
