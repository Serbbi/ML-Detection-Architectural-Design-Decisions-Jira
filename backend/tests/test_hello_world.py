"""
Test cases for the hello endpoint.
"""

from fastapi.testclient import TestClient
from routers.hello_world import router

client = TestClient(router)

def test_read_hello():
    """
    Test the hello endpoint.
    """
    response = client.get("/hello/")
    assert response.status_code == 200
    assert response.json() == {"Hello": "World"}
