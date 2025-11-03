import pytest
from dotenv import load_dotenv

@pytest.fixture(
    scope="session",
    autouse=True
)
def load_env_for_tests():
    """Load environment variables from .env file for the entire test session."""
    _ = load_dotenv()
