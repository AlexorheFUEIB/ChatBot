import os
from enum import IntEnum, auto
from time import time
from typing import final
from uuid import UUID, uuid5

from pydantic import UUID5

def _load_session_hashing_key() -> UUID:
    raw = os.getenv("SESSION_HASHING_KEY")
    if not raw:
        raise RuntimeError(
            "SESSION_HASHING_KEY is not set. Provide a valid UUID to enable session ID signing."
        )
    try:
        return UUID(raw)
    except ValueError as e:
        raise RuntimeError("SESSION_HASHING_KEY must be a valid UUID string.") from e


_SESSION_HASHING_KEY = _load_session_hashing_key()
# len(time_in_seconds) + len(".") + len(uuid5_string_length) = 10 + 1 + 37 = 47
_SESSION_ID_LENGTH = 47 # This length check will break in about 250 years
_HOUR_IN_SECONDS = 3600
_SESSION_EXPIRATION_TIME_IN_SECONDS = _HOUR_IN_SECONDS


@final
class SessionIDStatus(IntEnum):
    Malformed = auto()
    Invalid = auto()
    Expired = auto()
    Ok = auto()

    @classmethod
    def from_str(cls, session_id: str) -> "SessionIDStatus":
        # expected format: "<unix_seconds>.<uuid5>"
        if len(session_id) != _SESSION_ID_LENGTH:
            return cls.Malformed

        match session_id.split(".", 1):
            case (creation_time, hashed_creation_time):
                now_in_seconds = int(time())
                try:
                    creation_time_seconds = int(creation_time)
                except Exception:
                    return cls.Malformed

                if creation_time_seconds > now_in_seconds:
                    return cls.Invalid
                elif now_in_seconds > creation_time_seconds + _SESSION_EXPIRATION_TIME_IN_SECONDS:
                    return cls.Expired

                return (
                    cls.Ok
                    if str(hash_time_in_seconds_str(creation_time))
                    == hashed_creation_time
                    else cls.Invalid
                )
            case _:
                return cls.Malformed

    def is_valid(self) -> bool:
        return self is SessionIDStatus.Ok

    def assert_ok(self) -> None:
        if not self.is_valid():
            raise BadSessionID(self)


def generate_session_id_from_time(time_in_seconds: int) -> str:
    session_hash = hash_time_in_seconds_str(str(time_in_seconds))

    return f"{time_in_seconds}.{str(session_hash)}"


def hash_time_in_seconds_str(time_in_seconds: str) -> UUID5:
    return uuid5(namespace=_SESSION_HASHING_KEY, name=time_in_seconds)


@final
class BadSessionID(ValueError):
    def __init__(self, status: SessionIDStatus):
        errmsg = f"Invalid session ID. Reason: {status.name}"
        super().__init__(self, errmsg)


__all__ = ["hash_time_in_seconds_str", "generate_session_id_from_time", "BadSessionID"]
