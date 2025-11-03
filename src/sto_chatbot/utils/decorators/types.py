from collections.abc import Awaitable, Coroutine
from typing import Any, Callable, cast

from mirascope import BaseMessageParam, Messages

type AsyncCallable[**P, U] = Callable[P, Coroutine[Any, Any, U]]  # pyright: ignore[reportExplicitAny]
type PromptWithRoles = list[BaseMessageParam]

SystemMessage = cast(Callable[[str], BaseMessageParam], Messages.System)
AssistantMessage = cast(Callable[[str], BaseMessageParam], Messages.Assistant)
UserMessage = cast(Callable[[str], BaseMessageParam], Messages.User)


type AwaitableCallable[**P, ReturnT] = Callable[P, Awaitable[ReturnT]]
type SyncDecorator[**P, WrappedReturnT, WrapperReturnT] = Callable[
    [Callable[P, WrappedReturnT]], Callable[P, WrapperReturnT]
]
type AsyncDecorator[**P, WrappedReturnT, WrapperReturnT] = Callable[
    [AwaitableCallable[P, WrappedReturnT]], AsyncCallable[P, WrapperReturnT]
]
