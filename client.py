import asyncio
import json
import websockets

from key_manager import get_or_create_keys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes


# Stores public keys received from other users
received_public_keys = {}


async def receive_messages(websocket, private_key):

    while True:

        data = await websocket.recv()
        message = json.loads(data)

        if message.get("type") == "public_key":

            username = message["username"]
            public_key_string = message["public_key"]

            public_key = serialization.load_pem_public_key(
                public_key_string.encode("utf-8")
            )

            received_public_keys[username] = public_key

            print(f"\nReceived public key for {username}")

        else:

            encrypted_message = bytes.fromhex(
                message["message"]
            )

            decrypted_message = private_key.decrypt(
                encrypted_message,

                padding.OAEP(
                    mgf=padding.MGF1(
                        algorithm=hashes.SHA256()
                    ),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )

            decrypted_message = decrypted_message.decode("utf-8")

            print(
                f"\n{message['from']}: "
                f"{decrypted_message}"
            )

        print("Send to: ", end="", flush=True)


async def request_public_key(websocket, username):

    await websocket.send(
        json.dumps({
            "type": "get_public_key",
            "username": username
        })
    )


async def send_messages(websocket, username):

    while True:

        receiver = await asyncio.to_thread(
            input,
            "Send to: "
        )

        text = await asyncio.to_thread(
            input,
            "Message: "
        )

        # Check whether we have the receiver's public key
        if receiver not in received_public_keys:

            print(
                f"{receiver}'s public key is not available."
            )

            await request_public_key(
                websocket,
                receiver
            )

            continue

        # Get receiver's public key
        public_key = received_public_keys[receiver]

        # Convert message into bytes
        message_bytes = text.encode("utf-8")

        # Encrypt message using receiver's public key
        encrypted_message = public_key.encrypt(
            message_bytes,

            padding.OAEP(
                mgf=padding.MGF1(
                    algorithm=hashes.SHA256()
                ),

                algorithm=hashes.SHA256(),

                label=None
            )
        )

        # Convert encrypted bytes into text
        encrypted_message_string = encrypted_message.hex()

        message = {
            "from": username,
            "to": receiver,
            "message": encrypted_message_string
        }

        # Send encrypted message to server
        await websocket.send(
            json.dumps(message)
        )


async def chat():

    try:

        username = input("Enter username: ")

        # Load existing keys or create new ones
        private_key, public_key = get_or_create_keys(
            username
        )

        # Convert public key to PEM
        public_key_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        public_key_string = public_key_bytes.decode("utf-8")

        # Connect to server
        async with websockets.connect(
            "ws://localhost:8765"
        ) as websocket:

            # Register with server
            await websocket.send(
                json.dumps({
                    "username": username,
                    "public_key": public_key_string
                })
            )

            await asyncio.gather(
                receive_messages(websocket, private_key),
                send_messages(websocket, username)
            )

    except Exception:

        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(chat())