import asyncio
import json
import websockets


# Stores connected users
#
# connected_users = {
#     "Alice": {
#         "websocket": Alice_websocket,
#         "public_key": Alice_public_key
#     }
# }

connected_users = {}


async def register_user(websocket):
    """
    Receives username and public key from the client.
    """

    data = await websocket.recv()
    message = json.loads(data)

    username = message["username"]
    public_key = message["public_key"]

    connected_users[username] = {
        "websocket": websocket,
        "public_key": public_key
    }

    print(f"{username} connected.")
    print(f"{username}'s public key received.")

    return username


async def unregister_user(username):
    """
    Removes the user when they disconnect.
    """

    if username in connected_users:
        del connected_users[username]

    print(f"{username} disconnected.")


async def send_public_key(websocket, username):
    """
    Sends a user's public key to another user.
    """

    if username in connected_users:

        public_key = connected_users[username]["public_key"]

        await websocket.send(
            json.dumps({
                "type": "public_key",
                "username": username,
                "public_key": public_key
            })
        )

    else:

        await websocket.send(
            json.dumps({
                "type": "error",
                "message": f"User '{username}' is not online."
            })
        )


async def forward_message(message):
    """
    Forwards an encrypted message to the receiver.
    """

    receiver = message["to"]

    print("\n--- SERVER RECEIVED ---")
    print("From:", message["from"])
    print("To:", receiver)
    print("Encrypted message:", message["message"])
    print("----------------------")

    if receiver in connected_users:

        receiver_socket = connected_users[receiver]["websocket"]

        await receiver_socket.send(
            json.dumps(message)
        )

    else:

        print(f"{receiver} is not online.")


async def handle_client(websocket):
    """
    Handles one connected client.
    """

    username = await register_user(websocket)

    try:

        async for data in websocket:

            message = json.loads(data)

            if message.get("type") == "get_public_key":

                requested_user = message["username"]

                await send_public_key(
                    websocket,
                    requested_user
                )

            else:

                await forward_message(message)

    except websockets.ConnectionClosed:

        print(f"{username} connection closed.")

    except Exception:

        import traceback
        traceback.print_exc()

    finally:

        await unregister_user(username)


async def main():
    """
    Starts the WebSocket server.
    """

    server = await websockets.serve(
        handle_client,
        "localhost",
        8765
    )

    print("Server running on ws://localhost:8765")

    await server.wait_closed()


if __name__ == "__main__":
    asyncio.run(main())