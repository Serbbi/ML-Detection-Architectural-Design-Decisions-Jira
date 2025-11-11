"""
This file contains the router for the hello world endpoint, meant to be a simple test endpoint to ensure the backend is working.
"""

from fastapi import APIRouter, Depends

router = APIRouter(
    prefix="/hello"
)

@router.get("/")
def read_hello():
    return {"Hello": "World"}