"""OpenRouter chat-completions client (OpenAI-compatible API)."""

from __future__ import annotations

import time
from typing import Callable

import httpx

from game.llm import LLMError

from ._http import MAX_RETRY_WAIT, post_json

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


class OpenRouterClient:
    name = "openrouter"

    def __init__(
        self,
        api_key: str,
        model: str,
        *,
        temperature: float = 0.7,
        max_tokens: int = 400,
        timeout: float = 60.0,
        retries: int = 2,
        backoff: float = 1.5,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        reasoning_effort: str | None = None,
    ):
        if not api_key:
            raise ValueError("OpenRouter API key is missing")
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        # None = model default; "none" switches thinking off (faster, cheaper, and thinking tokens
        # would otherwise count against max_tokens and cut NPC replies short).
        self.reasoning_effort = reasoning_effort
        self.retries = retries
        self.max_retry_wait = MAX_RETRY_WAIT  # tools may raise it (leak_probe, playthrough)
        self.backoff = backoff
        self._sleep = sleep
        self._api_key = api_key
        self._http = httpx.Client(timeout=timeout, transport=transport)

    def chat(self, system_prompt: str, messages: list[dict]) -> str:
        try:
            return self._chat(system_prompt, messages)
        except LLMError as exc:
            # Some models can't switch thinking off (HTTP 400 "Reasoning is mandatory for this
            # endpoint", e.g. meta/muse-ember-1.1:free). Fall back to the smallest effort for good.
            if self.reasoning_effort != "none" or "reasoning is mandatory" not in str(exc).lower():
                raise
            self.reasoning_effort = "minimal"
            return self._chat(system_prompt, messages)

    def _chat(self, system_prompt: str, messages: list[dict]) -> str:
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system_prompt}, *messages],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if self.reasoning_effort:
            payload["reasoning"] = {"effort": self.reasoning_effort}
        headers = {"Authorization": f"Bearer {self._api_key}", "X-Title": "Beneath the Surface"}
        data = post_json(
            self._http, OPENROUTER_URL, payload, headers,
            provider="OpenRouter", retries=self.retries, backoff=self.backoff, sleep=self._sleep,
            max_wait=self.max_retry_wait,
        )
        if "error" in data:
            raise LLMError(f"OpenRouter error: {data['error']}")
        try:
            return data["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMError(f"Unexpected OpenRouter response: {str(data)[:200]}") from exc
