from .base import ModelBackend, BackendResponse, BackendError
from .ollama_backend import OllamaBackend
from .openai_backend import OpenAIBackend
from .dry_run_backend import DryRunBackend

def build_backend(config: dict, dry_run: bool = False) -> ModelBackend:
    """Factory to instantiate a backend from config."""
    if dry_run:
        return DryRunBackend()
    backend_type = config.get('backend')
    if backend_type == 'ollama':
        return OllamaBackend(model_name=config['model_name'])
    elif backend_type == 'openai':
        return OpenAIBackend(model_name=config['model_name'])
    elif backend_type == 'dry_run':
        return DryRunBackend()
    else:
        raise ValueError(f"Unsupported backend: {backend_type}")