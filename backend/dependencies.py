"""
This file contains the dependencies that are used in the FastAPI application.
"""

from database import SessionLocal

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()