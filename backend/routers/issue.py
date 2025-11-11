"""
This file contains the router for the issue endpoint.
"""

from typing import List
from rabbit_queue.start_producer import send_message
from fastapi import APIRouter
from schemas.schema import IssueSchema

router = APIRouter(
    prefix="/issue"
)

@router.post("/")
async def predict_issues(issues: List[IssueSchema]):
    """
    This function takes a list of issues and calls the producer to send the issues to the queue.
    """
    reformatted_issues = [issue.dict() for issue in issues]
    send_message(reformatted_issues)