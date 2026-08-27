import json
import os
from typing import Optional, Dict
from .base import ModelBackend, BackendResponse, BackendError

class OpenAIBackend(ModelBackend):
    def __init__(self, model_name: str = "gpt-4o-mini", api_key: Optional[str] = None):
        self.model_name = model_name
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not set. Set OPENAI_API_KEY environment variable.")
        try:
            import openai
            self.client = openai.OpenAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("OpenAI package not installed. Please install openai.")
        except Exception as e:
            raise BackendError(f"Failed to initialize OpenAI client: {e}")

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.0,
                 max_tokens: int = 1024, json_schema: Optional[Dict] = None) -> BackendResponse:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        kwargs = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_schema:
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "stage_output",
                    "schema": json_schema,
                    "strict": False
                }
            }
        try:
            response = self.client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content
            usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
            }
            return BackendResponse(content=content, raw=response, usage=usage)
        except Exception as e:
            raise BackendError(f"OpenAI API error: {e}", e)

    def name(self) -> str:
        return f"openai:{self.model_name}"