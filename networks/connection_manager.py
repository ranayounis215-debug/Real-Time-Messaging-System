
from fastapi import WebSocket


class ConnectionManager:

    def __init__(self):
        self.active_connections = {}

    # Add a new connected client
    async def connect(self, client_id, websocket):
        await websocket.accept()
        self.active_connections[client_id] = websocket

    # Remove a disconnected client
    def disconnect(self, client_id):
        if client_id in self.active_connections:
            del self.active_connections[client_id]

    # Check if a client is online
    def is_online(self, client_id):
        return client_id in self.active_connections

    # Get all currently connected clients
    def get_online_clients(self):
        return list(self.active_connections.keys())

    # Send a message to a specific client
    async def send_message(self, client_id, message):
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            await websocket.send_text(message)
            return True

        return False
