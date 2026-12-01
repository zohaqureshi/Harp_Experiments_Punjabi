"""Google Gemini Conversational LLM Provider for HARP.

Provides ultra-fast, culturally aligned reasoning in authentic Pakistani Majhi
Punjabi in Shahmukhi script using Google Gemini models.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional
import urllib.error
import urllib.request

from llm.base import LLMEngine
from llm.prompts import HARP_SYSTEM_PROMPT


class GeminiLLMEngine(LLMEngine):
    """Conversational LLM backend powered by Google Gemini API."""

    _DUAL_SCRIPT_ADDENDUM = (
        "\n\nآؤٹ پٹ فارمیٹ (بالکل ایس طرح دو لائناں لکھو):\n"
        "SHAHMUKHI: <قدرتی پاکستانی ماجھی پنجابی جواب شاہ مکھی وچ، 1 توں 2 جملے، بنا مارک ڈاؤن>\n"
        "GURMUKHI_TTS: <ایہی جواب گُرمُکھی وچ صوتی تلفظ لئی، صحیح سِہاری/اونکڑ/ادھک/بندی/ٹِپّی تے وقفے (کامے/فل اسٹاپ) نال؛ پاکستانی ماجھی تلفظ لئی ਤੁਆਡਾ/ਤੁਆਡੀ/ਤੁਆਡੇ/ਤੁਆਨੂੰ لکھو>"
    )

    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: str = "gemini-3.5-flash-lite",
        temperature: float = 0.7,
        max_output_tokens: int = 256,
        dual_script: bool = False,
        timeout: float = 6.0,
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens
        self.dual_script = dual_script
        self.timeout = timeout
        self.last_gurmukhi_tts: Optional[str] = None

        # Load API key from parameter, env, or .env file
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
        if not self.api_key:
            env_file = Path(__file__).resolve().parent.parent.parent / ".env"
            if env_file.exists():
                for line in env_file.read_text(encoding="utf-8").splitlines():
                    if line.startswith("GEMINI_API_KEY="):
                        self.api_key = line.split("=", 1)[1].strip()
                        break

    @staticmethod
    def _parse_dual_script(raw_text: str) -> tuple[str, Optional[str]]:
        """Extract clean Shahmukhi display text and optional Gurmukhi TTS text."""
        shahmukhi = ""
        gurmukhi = ""
        for line in raw_text.splitlines():
            stripped = line.strip()
            if stripped.upper().startswith("SHAHMUKHI:"):
                shahmukhi = stripped.split(":", 1)[1].strip()
            elif stripped.upper().startswith("GURMUKHI_TTS:"):
                gurmukhi = stripped.split(":", 1)[1].strip()
        if shahmukhi:
            return shahmukhi, (gurmukhi or None)
        return raw_text.strip(), None

    def generate(self, message: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        """Call Google Gemini generateContent API with full conversational context."""
        self.last_gurmukhi_tts = None
        if not self.api_key:
            print("[Gemini] Warning: GEMINI_API_KEY not set. Falling back to default Punjabi reply.")
            return "جی میں تہاڈی گل سن لئی اے، پر فی الحال میرا انٹرنیٹ یا کنکشن بند اے۔"

        # Construct contents structure
        contents: List[Dict[str, Any]] = []

        if history:
            for item in history:
                role = item.get("role", "user")
                # Map standard roles to Gemini roles ('user' or 'model')
                gemini_role = "user" if role == "user" else "model"
                contents.append({
                    "role": gemini_role,
                    "parts": [{"text": item.get("content", "")}]
                })

            # Ensure latest user message is appended if not already last
            if not contents or contents[-1].get("role") != "user" or contents[-1]["parts"][0]["text"] != message:
                contents.append({
                    "role": "user",
                    "parts": [{"text": message}]
                })
        else:
            contents.append({
                "role": "user",
                "parts": [{"text": message}]
            })

        system_prompt = HARP_SYSTEM_PROMPT + (self._DUAL_SCRIPT_ADDENDUM if self.dual_script else "")

        payload = {
            "system_instruction": {
                "parts": [{"text": system_prompt}]
            },
            "contents": contents,
            "generationConfig": {
                "temperature": self.temperature,
                "maxOutputTokens": self.max_output_tokens,
            }
        }

        # Try models in deduplicated priority order (fast flash-lite models first)
        candidate_models = list(
            dict.fromkeys(
                [
                    self.model_name,
                    "gemini-3.5-flash-lite",
                    "gemini-flash-lite-latest",
                    "gemini-3.5-flash",
                ]
            )
        )
        last_error = None

        for model in candidate_models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.api_key}"
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    candidates = data.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        parts = candidates[0]["content"].get("parts", [])
                        if parts and "text" in parts[0]:
                            text = parts[0]["text"].strip()
                            if text:
                                if self.dual_script:
                                    shahmukhi, gurmukhi = self._parse_dual_script(text)
                                    self.last_gurmukhi_tts = gurmukhi
                                    return shahmukhi
                                return text
            except urllib.error.HTTPError as e:
                last_error = f"HTTP {e.code}"
                continue
            except Exception as e:
                last_error = str(e)
                continue

        print(f"[Gemini] All model requests failed ({last_error}). Using fallback response.")
        return "جی بلکل، میں تہاڈی گل سن لئی اے۔ دسو ہور کی خدمت کراں؟"
