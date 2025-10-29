from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List

router = APIRouter()

# Store connected WebSocket clients
clients: List[WebSocket] = []

@router.websocket("/ws/metrics")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.append(websocket)
    try:
        while True:
            # Wait for a message from the client
            data = await websocket.receive_text()
            # Here you can process the received data or send messages back
            await websocket.send_text(f"Message received: {data}")
    except WebSocketDisconnect:
        clients.remove(websocket)
        await websocket.close()