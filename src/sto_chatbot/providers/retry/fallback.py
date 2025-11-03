from mirascope.retries import fallback
from tenacity import RetryError

from sto_chatbot.providers.providers import fallback_provider
from sto_chatbot.utils.decorators.types import AsyncCallable, AsyncDecorator, AwaitableCallable


def async_fallback_default[**P, T](model: str) -> AsyncDecorator[P, T, T]:
    def decorator(call: AwaitableCallable[P, T]) -> AsyncCallable[P, T]:
        async def call_coro(*args: P.args, **kwargs: P.kwargs) -> T:
            return await call(*args, **kwargs)

        # I don't know why mirascope does this.
        call_coro._original_fn = call  # pyright: ignore[reportFunctionMemberAccess]

        return fallback(
            RetryError,
            [{"catch": RetryError, "provider": fallback_provider(), "model": model}]
        )(call_coro)

    return decorator
