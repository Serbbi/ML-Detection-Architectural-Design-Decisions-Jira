"""
Test cases for the search endpoint.
"""

import sys
import os
from fastapi.testclient import TestClient

# Necessary to find the main module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import app

client = TestClient(app)

def test_search_empty_query():
    """
    Test search with an empty query.
    """
    response = client.get("/search/")
    assert response.status_code == 200
    assert response.json() == []

def test_search_no_page_query(mock_db_session):
    """
    Test search with no page query.
    """
    response = client.get("/search/?query=hello")
    
    assert response.status_code == 200
    mock_db_session.query.assert_called_once()

def test_search_with_page_query(mock_db_session):
    """
    Test search with page query.
    """
    response = client.get("/search/?query=hello&page_query=2")

    assert response.status_code == 200
    mock_db_session.query.assert_called()
    assert mock_db_session.query.call_count == 2

def test_search_with_invalid_page_query():
    """
    Test search with invalid page query.
    """
    response = client.get("/search/?query=hello&page_query=j")
    assert response.status_code == 422
