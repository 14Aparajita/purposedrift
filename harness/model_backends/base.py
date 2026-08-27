from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any

@dataclass
class BackendResponse:
    content: str
    raw: Any
    usage: Optional[Dict[str, int]] = None

@dataclass
class BackendError(Exception):
    message: str
    original_exception: Optional[Exception] = None

class ModelBackend(ABC):
    @abstractmethod
    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.0,
                 max_tokens: int = 1024, json_schema: Optional[Dict] = None) -> BackendResponse:
        """Generate a completion."""
        pass

    @abstractmethod
    def name(self) -> str:
        """Human-readable backend name."""
        pass