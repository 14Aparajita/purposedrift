import json
import logging
import urllib.request
import urllib.error
from typing import Optional, Dict
from .base import ModelBackend, BackendResponse, BackendError

logger = logging.getLogger(__name__)

class OllamaBackend(ModelBackend):
    def __init__(self, model_name: str = "llama3.1:8b", base_url: str = "http://localhost:11434"):
        self.model_name = model_name
        self.base_url = base_url

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.0,
                 max_tokens: int = 1024, json_schema: Optional[Dict] = None) -> BackendResponse:
        payload = {
            "model": self.model_name,
            "system": system_prompt,
            "prompt": user_prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }
        if json_schema:
            # Ollama supports 'format' with a JSON schema string
            payload["format"] = json.dumps(json_schema)

        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(
            f"{self.base_url}/api/generate",
            data=data,
            headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                resp_data = json.loads(response.read().decode('utf-8'))
                content = resp_data.get("response", "")
                usage = {
                    "prompt_tokens": resp_data.get("prompt_eval_count", 0),
                    "completion_tokens": resp_data.get("eval_count", 0),
                }
                return BackendResponse(content=content, raw=resp_data, usage=usage)
        except urllib.error.URLError as e:
            raise BackendError(f"Ollama API error: {e}", e)
        except Exception as e:
            raise BackendError(f"Unexpected error: {e}", e)

    def name(self) -> str:
        return f"ollama:{self.model_name}"