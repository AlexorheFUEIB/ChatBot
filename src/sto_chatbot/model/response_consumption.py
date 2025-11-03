from typing import Self

from mirascope import llm
from pydantic import BaseModel


class TokenUsage(BaseModel):
    input: int
    output: int


class LLMCallLog(BaseModel):
    model: str
    provider: str
    latency_ms: float
    token_usage: TokenUsage | None


class LLMCallsLog(BaseModel):
    call_consumptions: list[LLMCallLog]

    def __add__(self, other: Self) -> "LLMCallsLog":
        return LLMCallsLog(
            call_consumptions=self.call_consumptions + other.call_consumptions
        )


def compute_token_usage(response: llm.CallResponse) -> TokenUsage | None:
    in_tokens = response.input_tokens
    out_tokens = response.output_tokens
    if in_tokens is None or out_tokens is None:
        return None

    return TokenUsage(input=int(in_tokens), output=int(out_tokens))


def compute_call_statistics(response: llm.CallResponse) -> LLMCallLog:
    latency_ms = response.end_time - response.start_time
    token_usage = compute_token_usage(response)

    return LLMCallLog(
        model=response.model or "Unknown",
        provider=response.provider or "Unknown",
        latency_ms=latency_ms,
        token_usage=token_usage,
    )
