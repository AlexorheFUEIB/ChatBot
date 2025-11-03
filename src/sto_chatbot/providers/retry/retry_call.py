from collections.abc import Sequence
from typing import Callable, NamedTuple

import orjson
import tenacity
from mirascope import llm
from mirascope.retries import FallbackError, fallback
from mirascope.retries.tenacity import collect_errors

from sto_chatbot.conversation.generic import ParseError
from sto_chatbot.conversation.prompts.prompt_manipulation import Prompt
from sto_chatbot.model.response_consumption import LLMCallsLog, compute_call_statistics
from sto_chatbot.providers.providers import (
    ModelSpec,
    ProviderSpec,
    get_usual_providers,
    provider_request_errors,
)
from sto_chatbot.utils.decorators.types import (
    AsyncCallable,
    AsyncDecorator,
    AwaitableCallable,
)

type ExceptionClass = type[Exception]


class MeasuredLLMCallResult[T](NamedTuple):
    result: T
    measures: LLMCallsLog


class ResponseProcessingSpec[ReturnT](NamedTuple):
    result_parser: Callable[[llm.CallResponse], ReturnT]
    json_mode: bool


class RetryingSpec(NamedTuple):
    exceptions_to_retry: Sequence[ExceptionClass]
    max_retries: int


default_provider_spec = get_usual_providers()

default_retrying_spec = RetryingSpec(
    exceptions_to_retry=(
        *provider_request_errors(),
        orjson.JSONDecodeError,
        ParseError,
    ),
    max_retries=3,
)

def _add_measuring_and_retrying_to_llm_call[**P, ReturnT](
    llm_call: AwaitableCallable[P, llm.CallResponse],
    result_parser: Callable[[llm.CallResponse], ReturnT],
    exceptions_to_reinsert: Sequence[ExceptionClass],
    max_retries: int,
) -> AsyncCallable[P, MeasuredLLMCallResult[ReturnT]]:
    async def measured_llm_call(*args: P.args, **kwargs: P.kwargs) -> MeasuredLLMCallResult[ReturnT]:
        result = await llm_call(*args, **kwargs)
        stats = compute_call_statistics(result)
        return MeasuredLLMCallResult(
            result=result_parser(result),
            measures=LLMCallsLog(call_consumptions=[stats])
        )

    return tenacity.retry(
        stop=tenacity.stop_after_attempt(max_retries + 1),
        after=collect_errors(*exceptions_to_reinsert) # This performs the error reinsertion
    )(measured_llm_call)

def generate_llm_call[**P, ReturnT](
    response_processing: ResponseProcessingSpec[ReturnT],
    models: ModelSpec,
    providers: ProviderSpec = default_provider_spec,
    retrying: RetryingSpec = default_retrying_spec,
) -> AsyncDecorator[P, Prompt, MeasuredLLMCallResult[ReturnT]]:
    def retry_call(
        prompt_generator: AwaitableCallable[P, Prompt],
    ) -> AsyncCallable[P, MeasuredLLMCallResult[ReturnT]]:
        llm_default_call = llm.call(  # pyright: ignore[reportUnknownMemberType]
            provider=providers.default,
            model=models.default,
            json_mode=response_processing.json_mode,
        )(prompt_generator)

        retried_default_call = _add_measuring_and_retrying_to_llm_call(
            llm_default_call,
            response_processing.result_parser,
            retrying.exceptions_to_retry,
            retrying.max_retries
        )

        llm_fallback_call = llm.call(  # pyright: ignore[reportUnknownMemberType]
            provider=providers.fallback,
            model=models.fallback,
            json_mode=response_processing.json_mode,
        )(prompt_generator)

        retried_fallback_call = _add_measuring_and_retrying_to_llm_call(
            llm_fallback_call,
            response_processing.result_parser,
            retrying.exceptions_to_retry,
            retrying.max_retries
        )

        async def final_function(*args: P.args, **kwargs: P.kwargs) -> MeasuredLLMCallResult[ReturnT]:
            try:
                return await retried_default_call(*args, **kwargs)
            except Exception as e1:
                try:
                    return await retried_fallback_call(*args, **kwargs)
                except Exception as e2:
                    raise FallbackError(f"Default failed with error {e1} and fallback failed with error {e2}")

        return final_function

    return retry_call
