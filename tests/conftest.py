import pytest
from dotenv import load_dotenv

@pytest.fixture
def local_env():
    load_dotenv(override=True)
