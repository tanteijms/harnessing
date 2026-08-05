from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-5.4"


@dataclass(frozen=True)
class BackboneConfig:
    base_url: str
    api_key: str
    model: str = DEFAULT_MODEL
    timeout_s: int = 60

    @property
    def chat_completions_url(self) -> str:
        return self.base_url.rstrip("/") + "/chat/completions"

    def redacted(self) -> Dict[str, Any]:
        return {
            "base_url": self.base_url,
            "api_key": redact_secret(self.api_key),
            "model": self.model,
            "timeout_s": self.timeout_s,
        }


def redact_secret(secret: str) -> str:
    if not secret:
        return ""
    if len(secret) <= 8:
        return "*" * len(secret)
    return secret[:4] + "..." + secret[-4:]


def load_backbone_config_from_env() -> BackboneConfig:
    api_key = os.environ.get("HARNESS_OPENAI_API_KEY", "")
    if not api_key:
        raise ValueError("HARNESS_OPENAI_API_KEY is required")
    timeout_raw = os.environ.get("HARNESS_OPENAI_TIMEOUT_S", "60")
    try:
        timeout_s = int(timeout_raw)
    except ValueError as exc:
        raise ValueError("HARNESS_OPENAI_TIMEOUT_S must be an integer") from exc
    return BackboneConfig(
        base_url=os.environ.get("HARNESS_OPENAI_BASE_URL", DEFAULT_BASE_URL),
        api_key=api_key,
        model=os.environ.get("HARNESS_OPENAI_MODEL", DEFAULT_MODEL),
        timeout_s=timeout_s,
    )


def build_chat_payload(
    messages: List[Dict[str, str]],
    model: str,
    temperature: float = 0.0,
    max_tokens: int = 512,
) -> Dict[str, Any]:
    return {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }


class OpenAICompatibleBackbone:
    def __init__(self, config: BackboneConfig) -> None:
        self.config = config

    def complete(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int = 512,
    ) -> Dict[str, Any]:
        payload = build_chat_payload(
            messages=messages,
            model=self.config.model,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.config.chat_completions_url,
            data=data,
            method="POST",
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.config.timeout_s) as response:
                body = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"backbone HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"backbone request failed: {exc.reason}") from exc
        return json.loads(body)

    def complete_text(self, prompt: str, system: Optional[str] = None) -> str:
        messages: List[Dict[str, str]] = []
        if system is not None:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        result = self.complete(messages=messages)
        choices = result.get("choices", [])
        if not choices:
            return ""
        message = choices[0].get("message", {})
        return str(message.get("content", ""))
