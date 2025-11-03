from typing import Any, cast
import orjson
from mirascope import llm

def extract_json(response: llm.CallResponse) -> dict[str, Any]: # pyright: ignore[reportExplicitAny]
    json_start = response.content.index("{") 
    json_end = response.content.rfind("}") 
    json_str = response.content[json_start : json_end + 1]

    res = orjson.loads(json_str) # pyright: ignore[reportAny]

    if not isinstance(res, dict):
        raise orjson.JSONDecodeError("Model does not contain valid JSON or it is empty.", response.content, json_start)

    if not res:
        raise orjson.JSONDecodeError("Received JSON is empty.", response.content, json_start)

    return cast(dict[str, Any], res) # pyright: ignore[reportExplicitAny]
