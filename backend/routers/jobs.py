"""
This module contains the FastAPI router for the WebSocket connection to the frontend.
"""

import asyncio
import json
from utils.jobs import JobWSManager
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(
    prefix="/ws/jobs"
)

wsManager = JobWSManager()

@router.websocket("")
async def websocket_jobs(ws: WebSocket):
    """
    This function is called when a WebSocket connection is established.
    """
    try:
        await wsManager.connect(ws)
        while True:
            await asyncio.sleep(15)
    except WebSocketDisconnect:
        wsManager.disconnect()
        print("WebSocket connection terminated by client.")

async def process_message_and_respond(consumer_messages: dict):
    """
    This function ensures the response is in the correct format and sends it to the frontend.
    """
    for issue in consumer_messages:
        response = {
            "id": issue.get("id"),
            "hasADDs": issue.get("hasADDs"),
            "status": issue.get("status"),
        }
        await wsManager.sendMessage(json.dumps([response]))