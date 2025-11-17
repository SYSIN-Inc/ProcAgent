from __future__ import annotations

import asyncio
import json
from typing import Any, Protocol

from app.core.config import settings


class LLMClient(Protocol):
    async def generate(self, prompt: str, **kwargs: Any) -> str:
        ...


class BedrockLLMClient:
    def __init__(self, region: str, model_id: str) -> None:
        try:
            import boto3  # type: ignore
        except ImportError as exc:  # pragma: no cover - optional dependency
            raise RuntimeError("boto3 is required for Bedrock integration") from exc

        self._model_id = model_id
        self._client = boto3.client("bedrock-runtime", region_name=region)

    async def generate(self, prompt: str, **_: Any) -> str:
        def _invoke() -> str:
            response = self._client.invoke_model(
                modelId=self._model_id,
                body=json.dumps(
                    {
                        "inputText": prompt,
                        "textGenerationConfig": {
                            "temperature": 0.2,
                            "maxTokenCount": 800,
                            "topP": 0.9,
                        },
                    }
                ),
                contentType="application/json",
                accept="application/json",
            )
            payload = json.loads(response["body"].read())
            return payload.get("outputText", "")

        return await asyncio.to_thread(_invoke)


class MockLLMClient:
    async def generate(self, prompt: str, **_: Any) -> str:
        # Deterministic fallback useful for local development and testing
        guidance = [
            "I reviewed the latest requests and supplier insights.",
            "Here is a suggested path forward with associated risks.",
        ]
        return "\n".join(guidance + [prompt.splitlines()[-1]])


def build_llm_client() -> LLMClient:
    if settings.bedrock_model_id:
        try:
            return BedrockLLMClient(region=settings.aws_region, model_id=settings.bedrock_model_id)
        except RuntimeError:
            pass
    return MockLLMClient()

