"""Optional local LLM (Ollama) used by the LLM router and LLM planner."""

import json
import os

import requests
from dotenv import load_dotenv

load_dotenv()


class LLMError(Exception):
    pass


class OllamaClient:
    def __init__(self, base_url=None, model=None, timeout=120):
        self.base_url = (base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
        self.model = model or os.getenv("OLLAMA_MODEL", "llama3.2")
        self.timeout = timeout

    def chat_json(self, system: str, user: str) -> dict:
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
        }
        try:
            response = requests.post(f"{self.base_url}/api/chat", json=payload, timeout=self.timeout)
            response.raise_for_status()
            return json.loads(response.json()["message"]["content"])
        except (requests.exceptions.RequestException, KeyError, json.JSONDecodeError) as exc:
            raise LLMError(str(exc)) from exc
