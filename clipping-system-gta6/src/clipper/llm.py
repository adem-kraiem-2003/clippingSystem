import time
from typing import Any, NamedTuple, Protocol
from urllib.parse import urlparse

import httpx

from clipper.config import LlmConfig

LOCAL_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


class LlmError(Exception):
    pass


class LlmReply(NamedTuple):
    content: str
    prompt_tokens: int | None
    output_tokens: int | None
    seconds: float


class LlmClient(Protocol):
    model: str

    def chat(self, messages: list[dict[str, str]], schema: dict[str, Any], max_tokens: int) -> LlmReply: ...


def is_local(url: str) -> bool:
    return (urlparse(url).hostname or "") in LOCAL_HOSTS


class OllamaClient:
    def __init__(self, config: LlmConfig) -> None:
        if not is_local(config.base_url) and not config.allow_remote:
            raise LlmError(f"adresse non locale refusée : {config.base_url} (mode local seulement, "
                           "allow_remote: false dans config/pipeline.yaml)")
        self.model = config.model
        self._config = config
        self._http = httpx.Client(base_url=config.base_url, timeout=config.timeout_s)

    def chat(self, messages: list[dict[str, str]], schema: dict[str, Any], max_tokens: int) -> LlmReply:
        config = self._config
        payload = {"model": config.model, "messages": messages, "stream": False, "format": schema,
                   "keep_alive": config.keep_alive,
                   "options": {"temperature": config.temperature, "seed": config.seed, "num_ctx": config.num_ctx,
                               "num_predict": max_tokens}}
        started = time.perf_counter()
        try:
            response = self._http.post("/api/chat", json=payload)
        except httpx.HTTPError as exc:
            raise LlmError(f"Ollama injoignable à {config.base_url} : {exc}") from exc
        if response.status_code != 200:
            raise LlmError(f"Ollama a répondu {response.status_code} : {response.text[:300]}")
        data = response.json()
        return LlmReply(data.get("message", {}).get("content", ""), data.get("prompt_eval_count"),
                        data.get("eval_count"), time.perf_counter() - started)

    def loaded_models(self) -> list[dict[str, Any]]:
        try:
            return self._http.get("/api/ps").json().get("models", [])
        except (httpx.HTTPError, ValueError):
            return []

    def installed_models(self) -> list[str]:
        try:
            return [m["name"] for m in self._http.get("/api/tags").json().get("models", [])]
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            raise LlmError(f"Ollama injoignable à {self._config.base_url} : {exc}") from exc
