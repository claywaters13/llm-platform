from providers.base import BaseProvider
from providers.openai_adapter import OpenAIAdapter

_providers: dict[str, BaseProvider] = {}


def _ensure_providers():
    if not _providers:
        _providers["openai"] = OpenAIAdapter()


def get_provider(provider_name: str) -> BaseProvider | None:
    _ensure_providers()
    return _providers.get(provider_name)


def list_models() -> list[dict]:
    _ensure_providers()
    out = []
    for name, prov in _providers.items():
        for model in prov.list_models():
            out.append({"provider": name, "model": model})
    return out
