from typing import NamedTuple

import groq
import openai
from mirascope import Provider


def default_provider() -> Provider:
    return "groq"


def fallback_provider() -> Provider:
    return "azure"


def default_conversational_model() -> str:
    """Get a model that is 'smart' i.e. good with forming the final response."""
    return "openai/gpt-oss-120b"


def fallback_conversational_model() -> str:
    # return "DeepSeek-R1-0528"
    return "gpt-5-mini"


def default_structured_model() -> str:
    """Get a model that is good for answering with structured outputs."""
    return "llama-3.3-70b-versatile"


def fallback_structured_model() -> str:
    return "gpt-5-mini"


def default_small_structured_model() -> str:
    """Get a small model for very simple tasks that can answer with structured outputs."""
    return "llama-3.1-8b-instant"


def fallback_small_structured_model() -> str:
    return "gpt-5-mini"


def provider_request_errors() -> tuple[type[Exception], ...]:
    return (groq.BadRequestError, openai.BadRequestError)


class ProviderSpec(NamedTuple):
    default: Provider
    fallback: Provider


class ModelSpec(NamedTuple):
    default: str
    fallback: str

def get_usual_providers() -> ProviderSpec:
    return ProviderSpec(
        default=default_provider(),
        fallback=fallback_provider()
    )

def get_usual_small_structured_models() -> ModelSpec:
    return ModelSpec(
        default=default_small_structured_model(),
        fallback=fallback_small_structured_model(),
    )


def get_usual_structured_models() -> ModelSpec:
    return ModelSpec(
        default=default_structured_model(), fallback=fallback_structured_model()
    )


def get_usual_conversational_models() -> ModelSpec:
    return ModelSpec(
        default=default_conversational_model(), fallback=fallback_conversational_model()
    )
