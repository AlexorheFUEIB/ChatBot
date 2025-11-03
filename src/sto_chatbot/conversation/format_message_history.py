from collections.abc import Iterable
from inspect import cleandoc
from itertools import chain

def format_messages(messages: Iterable[str]) -> str:
    message_delimiter = "\n====end of message====\n"

    return message_delimiter.join(
        chain((cleandoc(msg) for msg in messages), ("",))
    )
