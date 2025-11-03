from enum import StrEnum
from typing import cast

from mirascope.llm import CallResponse

from sto_chatbot.utils.only_json import extract_json


class ParseError(Exception): ...


def parse_enum[E: StrEnum](
    response: CallResponse, *, enum: type[E], dict_key: str
) -> E:
    structured_response = cast(dict[str, str], extract_json(response))
    structured_response_with_lowercase_keys = {
        k.lower(): v for k, v in structured_response.items()
    }
    if dict_key not in structured_response_with_lowercase_keys:
        raise ParseError(f'Dictionary does not contain the key "{dict_key}"')

    detected_value = structured_response_with_lowercase_keys[dict_key].upper()

    if detected_value in enum:
        return enum(detected_value)
    else:
        raise ParseError(
            f"Invalid value for {dict_key}. Valid choices: {list(enum.__members__.values())}"
        )
