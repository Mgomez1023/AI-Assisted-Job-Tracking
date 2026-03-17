from typing import Protocol

import httpx


class AIProvider(Protocol):
    mock_mode: bool

    async def chat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str: ...


class OpenAICompatibleProvider:
    def __init__(self, api_key: str, base_url: str, model: str):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.mock_mode = False

    async def chat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }

        async with httpx.AsyncClient(timeout=45.0) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()

        choices = data.get("choices") or []
        if not choices:
            return "I could not produce a response right now."
        message = choices[0].get("message", {})
        return message.get("content") or "I could not produce a response right now."


class MockProvider:
    mock_mode = True

    async def chat(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        last_user = ""
        for item in reversed(messages):
            if item.get("role") == "user":
                last_user = item.get("content", "")
                break

        snippet = (last_user[:200] + "...") if len(last_user) > 200 else last_user
        return f"Mock mode response. I read: {snippet}"
