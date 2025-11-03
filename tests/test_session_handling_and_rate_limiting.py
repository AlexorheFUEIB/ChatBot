from typing import Callable
import pytest
from sto_chatbot.api.logic.session_id import BadSessionID, SessionIDStatus, generate_session_id_from_time, hash_time_in_seconds_str, _SESSION_EXPIRATION_TIME_IN_SECONDS  # pyright: ignore[reportPrivateUsage]
from time import time

valid_time_deltas = [
    - 5 * 60, # 5 min ago,
    - 30 * 60, # half an hour ago
    0
]

invalid_time_deltas = [
    - 7 * 24 * 3600, # 1 week ago
    - 24 * 3600, # yesterday
    3600, # 1 hour in the future,
    - _SESSION_EXPIRATION_TIME_IN_SECONDS - 5 * 60 # expired 5 minutes ago
]

time_deltas = valid_time_deltas + invalid_time_deltas

@pytest.mark.parametrize("delta", time_deltas)
def test_generate_session_id_from_time(delta: float):
    now = time()
    int_input_time = int(now + delta)
    session_id = generate_session_id_from_time(int_input_time)

    (time_, session_hash) = session_id.split(".", 1)

    assert int(time_) == int_input_time
    assert str(hash_time_in_seconds_str(str(int_input_time))) == session_hash

@pytest.mark.parametrize("delta", valid_time_deltas)
def test_valid_session_ids(delta: float):
    now = time()
    session_id = generate_session_id_from_time(int(now + delta))
    SessionIDStatus.from_str(session_id).assert_ok()

@pytest.mark.parametrize("delta", invalid_time_deltas)
def test_invalid_session_ids(delta: float):
    now = time()
    session_id = generate_session_id_from_time(int(now + delta))
    assert not SessionIDStatus.from_str(session_id).is_valid()

def _tamper_hash_keep_length(session_id: str) -> str:
    time_part, hash_part = session_id.split(".", 1)
    last = hash_part[-1]
    replacement = "a" if last != "a" else "b"
    return f"{time_part}.{hash_part[:-1]}{replacement}"


def test_status_future_is_invalid():
    ts_future = int(time()) + 60
    session_id = generate_session_id_from_time(ts_future)
    assert SessionIDStatus.from_str(session_id) == SessionIDStatus.Invalid


def test_status_expired_is_expired():
    ts_past = int(time()) - (_SESSION_EXPIRATION_TIME_IN_SECONDS + 1)
    session_id = generate_session_id_from_time(ts_past)
    assert SessionIDStatus.from_str(session_id) == SessionIDStatus.Expired


def test_status_invalid_when_signature_mismatch():
    ts_now = int(time())
    session_id = generate_session_id_from_time(ts_now)
    tampered = _tamper_hash_keep_length(session_id)
    assert SessionIDStatus.from_str(tampered) == SessionIDStatus.Invalid


def test_status_malformed_when_wrong_length():
    ts_now = int(time())
    session_id = generate_session_id_from_time(ts_now)
    malformed = session_id[:-1]  # remove one char to break fixed-length check
    assert SessionIDStatus.from_str(malformed) == SessionIDStatus.Malformed


def test_status_malformed_when_no_dot_separator():
    ts_now = int(time())
    session_id = generate_session_id_from_time(ts_now)
    assert "." in session_id
    malformed = session_id.replace(".", "-", 1)
    assert SessionIDStatus.from_str(malformed) == SessionIDStatus.Malformed


def test_status_malformed_when_time_not_integer_but_length_ok():
    ts_now = int(time())
    session_id = generate_session_id_from_time(ts_now)
    time_part, hash_part = session_id.split(".", 1)
    malformed = f"{'x'*len(time_part)}.{hash_part}"
    assert len(malformed) == len(session_id)  # ensure length check passes
    assert SessionIDStatus.from_str(malformed) == SessionIDStatus.Malformed

# NOTE: Cannot do this with the values directly due to pytest-xdist (parallel test execution)
#       breaking whenever inputs (i.e. the current time) change.
@pytest.mark.parametrize("session_id_builder", [ 
    # Future -> Invalid
    lambda: generate_session_id_from_time(int(time()) + 60),
    # Expired -> Expired
    lambda: generate_session_id_from_time(int(time()) - (_SESSION_EXPIRATION_TIME_IN_SECONDS + 1)),
    # Bad signature -> Invalid
    lambda: _tamper_hash_keep_length(generate_session_id_from_time(int(time()))),
    # Malformed (length) -> Malformed
    lambda: generate_session_id_from_time(int(time()))[:-1],
])
def test_assert_ok_raises_bad_session_id_and_is_valueerror(session_id_builder: Callable[[], str]):
    session_id = session_id_builder()
    with pytest.raises(BadSessionID) as exc:
        SessionIDStatus.from_str(session_id).assert_ok()
    assert isinstance(exc.value, ValueError)


def test_bad_session_id_is_valueerror_subclass():
    assert issubclass(BadSessionID, ValueError)
