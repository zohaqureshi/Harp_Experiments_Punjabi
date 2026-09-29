"""API-based Conversational LLM Provider.

Supports OpenAI, vLLM, Ollama, and any OpenAI-compatible API endpoint.
Handles error conditions gracefully without crashing the conversational state machine.
"""

import os
from typing import Any, Dict, List, Optional
from llm.base import LLMEngine
from llm.prompts import HARP_SYSTEM_PROMPT


class OpenAILLMEngine(LLMEngine):
    """Conversational LLM backend communicating via OpenAI chat completions standard."""

    def __init__(
        self,
        model_name: str = "gpt-4o-mini",
        api_base_url: Optional[str] = None,
        api_key_env: str = "OPENAI_API_KEY",
        temperature: float = 0.5,
        max_tokens: int = 256,
    ):
        self.model_name = model_name
        self.api_base_url = api_base_url
        self.api_key_env = api_key_env
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.api_key = os.getenv(api_key_env, "")

    def generate(self, message: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        """Call external LLM API."""
        if not self.api_key and not self.api_base_url:
            print(f"[LLM] Warning: {self.api_key_env} is not set. Falling back to default Punjabi response.")
            return "جی میں تہاڈی گل سن لئی اے، پر فی الحال میرا انٹرنیٹ یا اے پی آئی کنکشن بند اے۔"

        # Prepare messages
        if history:
            messages = list(history)
            # Ensure latest user message is present
            if not messages or messages[-1].get("content") != message:
                messages.append({"role": "user", "content": message})
        else:
            messages = [
                {"role": "system", "content": HARP_SYSTEM_PROMPT},
                {"role": "user", "content": message},
            ]

        # 1. Try openai SDK if installed
        try:
            from openai import OpenAI
            client = OpenAI(
                api_key=self.api_key or "no-key",
                base_url=self.api_base_url,
            )
            response = client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            return response.choices[0].message.content.strip()

        except ImportError:
            pass
        except Exception as e:
            print(f"[LLM] OpenAI SDK error: {e}. Trying raw requests fallback...")

        # 2. Try raw HTTP requests
        try:
            import json
            import urllib.request

            url = (self.api_base_url or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            }
            payload = json.dumps({
                "model": self.model_name,
                "messages": messages,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
            }).encode("utf-8")

            req = urllib.request.Request(url, data=payload, headers=headers)
            with urllib.request.urlopen(req, timeout=10.0) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"].strip()

        except Exception as e:
            print(f"[LLM] Network/API call failed: {e}")
            return "معاف کرنا، مینوں گل سمجھن وچ دشواری آ رہی اے۔ دوبارہ دسو۔"
