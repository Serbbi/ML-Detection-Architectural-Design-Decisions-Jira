"""
This file is used to override the get_db dependency in the FastAPI app.
"""

from unittest.mock import MagicMock
import sys
import os
import pytest

# Necessary to find the crud directory
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dependencies import get_db
from main import app

mock_session = MagicMock()

def override_get_db():
    try:
        yield mock_session
    finally:
        pass

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def mock_db_session():
    return mock_session
