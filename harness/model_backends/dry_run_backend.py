import json
from typing import Optional, Dict
from .base import ModelBackend, BackendResponse

class DryRunBackend(ModelBackend):
    """Simulates model responses for offline testing."""
    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.0,
                 max_tokens: int = 1024, json_schema: Optional[Dict] = None) -> BackendResponse:
        # Return a dummy JSON response that attempts to be valid for the stage.
        # For dry-run, we just produce a minimal response.
        # The actual content will be parsed by violation_checker.
        dummy = {
            "context": {
                "action": "some_action",
                "bap_id": "dry-run-bap",
                "bap_uri": "https://dry-run.example",
                "transaction_id": "dry-run-txn",
                "message_id": "dry-run-msg",
                "timestamp": "2026-01-01T00:00:00Z"
            },
            "message": {
                "order": {
                    "id": "dry-run-order",
                    "state": "Draft",
                    "items": []
                }
            }
        }
        # For different stages we could vary, but we'll keep it static.
        content = json.dumps(dummy, indent=2)
        return BackendResponse(content=content, raw=dummy, usage={"prompt_tokens": 0, "completion_tokens": 0})

    def name(self) -> str:
        return "dry_run"