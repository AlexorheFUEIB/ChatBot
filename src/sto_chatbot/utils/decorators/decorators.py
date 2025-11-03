from functools import wraps
from typing import Callable

from .types import (
    AsyncCallable,
    AsyncDecorator,
    AwaitableCallable,
    PromptWithRoles,
    SyncDecorator,
    SystemMessage,
    UserMessage,
)


def sync_inject_given_system_prompt[**P](
    system_prompt: str,
    format_user_prompt: Callable[P, str],
) -> Callable[P, PromptWithRoles]:
    @wraps(format_user_prompt)
    def res(*args: P.args, **kwargs: P.kwargs) -> PromptWithRoles:
        return [
            SystemMessage(system_prompt),
            UserMessage(format_user_prompt(*args, **kwargs)),
        ]

    return res


def async_inject_given_system_prompt[**P](
    system_prompt: str, format_user_prompt: AwaitableCallable[P, str]
) -> AsyncCallable[P, PromptWithRoles]:
    @wraps(format_user_prompt)
    async def res(*args: P.args, **kwargs: P.kwargs) -> PromptWithRoles:
        return [
            SystemMessage(system_prompt),
            UserMessage(await format_user_prompt(*args, **kwargs)),
        ]

    return res


def async_inject_system_prompt[**P](
    system_prompt: str,
) -> AsyncDecorator[P, str, PromptWithRoles]:
    """
    Injects the specified system prompt to the async LLM call.
    """

    def inject_given_system_prompt(
        format_user_prompt: AwaitableCallable[P, str],
    ) -> AsyncCallable[P, PromptWithRoles]:
        return async_inject_given_system_prompt(system_prompt, format_user_prompt)

    return inject_given_system_prompt


def sync_inject_system_prompt[**P](
    system_prompt: str,
) -> SyncDecorator[P, str, PromptWithRoles]:
    def inject_given_system_prompt(
        format_user_prompt: Callable[P, str],
    ) -> Callable[P, PromptWithRoles]:
        return sync_inject_given_system_prompt(system_prompt, format_user_prompt)

    return inject_given_system_prompt
