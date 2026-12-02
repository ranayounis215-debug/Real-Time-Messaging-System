
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

from networks.connection_manager import ConnectionManager
from networks.acknowledgments import AcknowledgmentManager
from networks.duplicate_handler import DuplicateHandler
from networks.offline_queue import OfflineQueue


# Create the server
app = FastAPI()

manager = ConnectionManager()
ack_manager = AcknowledgmentManager()
duplicate_handler = DuplicateHandler()
offline_queue = OfflineQueue()

# Store messages waiting for read confirmation
pending_read_messages = {}


# Home page
@app.get("/")
def home():
    return {"message": "Messaging server is running!"}


# Check server status
@app.get("/health")
def health():
    return {"status": "OK"}


# Handle client connections
@app.websocket("/ws/{client_id}")
async def chat(websocket: WebSocket, client_id: str):

    # Connect the client
    await manager.connect(client_id, websocket)

    try:

        # Get all currently connected clients
        online_clients = manager.get_online_clients()

        # Send online status information
        for online_client in online_clients:

            await manager.send_message(
                client_id,
                "STATUS|" + online_client + "|ONLINE"
            )

            # Inform existing clients about the new connection
            if online_client != client_id:

                await manager.send_message(
                    online_client,
                    "STATUS|" + client_id + "|ONLINE"
                )

        # Send messages saved while the client was offline
        saved_messages = offline_queue.get_messages(client_id)

        for saved in saved_messages:

            ack_manager.add_message(saved["id"], saved["sender"])

            pending_read_messages[saved["id"]] = saved["sender"]

            await manager.send_message(
                client_id,
                "MESSAGE|" + saved["sender"] + "|" +
                saved["id"] + "|" + saved["text"]
            )

        while True:

            # Receive a message
            message = await websocket.receive_text()

            # Handle READ messages
            if message.startswith("READ|"):

                message_id = message.split("|", 1)[1]

                sender_id = pending_read_messages.pop(
                    message_id, None
                )

                if sender_id is not None:

                    # Inform the original sender that the message was read
                    await manager.send_message(
                        sender_id,
                        "READ|" + message_id
                    )

                continue

            # Handle ACK messages
            if message.startswith("ACK|"):

                print("ACK received:", message)

                message_id = message.split("|", 1)[1]

                sender_id = ack_manager.confirm_message(message_id)

                if sender_id is not None:

                    # Remove the saved message after confirmation
                    offline_queue.remove_message(
                        client_id,
                        message_id
                    )

                    # Inform the original sender
                    await manager.send_message(
                        sender_id,
                        "DELIVERED|" + message_id
                    )

                continue

            # Separate recipient, message ID and message content
            parts = message.split("|", 2)

            if len(parts) != 3:

                await manager.send_message(
                    client_id,
                    "Use: recipient|message_id|message"
                )

                continue

            recipient_id = parts[0]
            message_id = parts[1]
            actual_message = parts[2]

            # Check for duplicate messages
            if duplicate_handler.is_duplicate(client_id, message_id):

                await manager.send_message(
                    client_id,
                    "DUPLICATE|" + message_id
                )

                continue

            # Check if the recipient is online
            if manager.is_online(recipient_id):

                # Wait for the recipient's ACK
                ack_manager.add_message(message_id, client_id)

                # Wait for the recipient's READ confirmation
                pending_read_messages[message_id] = client_id

                # Send the message
                await manager.send_message(
                    recipient_id,
                    "MESSAGE|" + client_id + "|" +
                    message_id + "|" + actual_message
                )

            else:

                # Save a message for an offline client
                offline_queue.add_message(
                    recipient_id,
                    client_id,
                    message_id,
                    actual_message
                )

                await manager.send_message(
                    client_id,
                    "QUEUED|" + message_id
                )

    except WebSocketDisconnect:

        # Remove the disconnected client
        manager.disconnect(client_id)

        # Inform remaining clients that this client is offline
        for online_client in manager.get_online_clients():

            await manager.send_message(
                online_client,
                "STATUS|" + client_id + "|OFFLINE"
            )


# Browser page for testing
@app.get("/test", response_class=HTMLResponse)
def test_page():

    return """
    <html>

    <head>
        <title>Messaging System</title>
    </head>

    <body>

        <h2>Messaging System Test</h2>

        <p id="status">Connecting...</p>

        <h3>Online Clients</h3>
        <ul id="onlineClients"></ul>

        <input id="message"
               placeholder="recipient|message_id|message">

        <button onclick="sendMessage()">Send</button>

        <h3>Received Messages:</h3>
        <ul id="messages"></ul>

        <script>

            const params = new URLSearchParams(window.location.search);
            const clientId = params.get("client_id") || "phoneA";

            const socket = new WebSocket(
                "ws://" + window.location.host + "/ws/" + clientId
            );

            const status = document.getElementById("status");
            const messages = document.getElementById("messages");
            const onlineClients = document.getElementById("onlineClients");

            // Store online clients
            const onlineUsers = new Set();

            // Update the online clients list
            function updateOnlineClients() {

                onlineClients.innerHTML = "";

                onlineUsers.forEach(function(user) {

                    const item = document.createElement("li");
                    item.textContent = user + " - ONLINE";

                    onlineClients.appendChild(item);
                });
            }

            socket.onopen = function() {

                status.textContent = "Connected as " + clientId;
            };

            socket.onmessage = function(event) {

                const item = document.createElement("li");

                item.textContent = event.data;

                messages.appendChild(item);

                const parts = event.data.split("|");

                // Handle online/offline status updates
                if (parts[0] === "STATUS") {

                    const userId = parts[1];
                    const userStatus = parts[2];

                    if (userStatus === "ONLINE") {
                        onlineUsers.add(userId);
                    }

                    else if (userStatus === "OFFLINE") {
                        onlineUsers.delete(userId);
                    }

                    updateOnlineClients();
                }

                // Handle received messages
                if (parts[0] === "MESSAGE") {

                    const messageId = parts[2];

                    // Automatically confirm delivery
                    socket.send("ACK|" + messageId);

                    // Add a Mark as Read button
                    const readButton = document.createElement("button");

                    readButton.textContent = "Mark as Read";

                    readButton.onclick = function() {

                        socket.send("READ|" + messageId);

                        readButton.textContent = "Read";
                        readButton.disabled = true;
                    };

                    item.appendChild(document.createTextNode(" "));
                    item.appendChild(readButton);
                }
            };

            socket.onclose = function() {

                status.textContent = "Disconnected";
            };

            function sendMessage() {

                const input = document.getElementById("message");

                if (socket.readyState === WebSocket.OPEN
                    && input.value.trim() !== "") {

                    socket.send(input.value);
                    input.value = "";
                }
            }

        </script>

    </body>
    </html>
    """
