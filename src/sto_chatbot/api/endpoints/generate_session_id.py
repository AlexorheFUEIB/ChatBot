from fastapi import Request
from .app import app, limiter
from time import time
from sto_chatbot.api.logic.session_id import generate_session_id_from_time


@app.get("/generate_session_id")
@limiter.limit("10/hour")  # pyright: ignore[reportUntypedFunctionDecorator, reportUnknownMemberType]
def generate_session_id(request: Request) -> str:  # pyright: ignore[reportUnusedParameter]
    now_in_seconds = int(time())

    return generate_session_id_from_time(now_in_seconds)

