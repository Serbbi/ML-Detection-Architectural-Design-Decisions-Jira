from typing import List
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends

# Only set up to handle 1 ws connection at a time.
class JobWSManager:
    def __init__(self):
        self.ws_open: WebSocket | None = None

    async def connect(self, ws: WebSocket):
        print('test')
        if self.ws_open:
            await self.ws_open.close()
        await ws.accept()
        self.ws_open = ws

    def disconnect(self):
        self.ws_open = None

    async def sendMessage(self, message: str):
        if self.ws_open:
            await self.ws_open.send_text(message)
        else:
            raise ValueError("No active WebSocket found.")