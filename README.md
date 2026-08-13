# 🔐 SecureChat --- RSA-Based End-to-End Encrypted Chat

SecureChat is a small cybersecurity project I built to understand how
end-to-end encryption works in a real application.

Instead of sending normal plaintext messages through the server, the
sender encrypts the message using the recipient's public RSA key. The
server only acts as a relay and forwards the encrypted data. The
recipient then uses their private key to decrypt the message.

The project currently runs locally on the same computer and provides a
simple desktop GUI using Tkinter.

## How it works

The basic flow is:

``` text
Alice
  │
  │ "Hello Bob"
  ▼
Bob's Public Key
  │
  ▼
RSA-OAEP Encryption
  │
  ▼
Encrypted Message
  │
  ▼
WebSocket Server
  │
  │ forwards ciphertext only
  ▼
Bob
  │
  ▼
Bob's Private Key
  │
  ▼
"Hello Bob"
```

The important part is that the server doesn't need to decrypt the
message. It simply knows who the message is being sent to and forwards
the ciphertext.

## Features

-   RSA-2048 key pair generation
-   RSA-OAEP encryption and decryption
-   Public-key exchange through the WebSocket server
-   End-to-end encrypted messages
-   WebSocket-based communication
-   Simple Tkinter desktop GUI
-   Multiple local clients can connect to the same server
-   Server-side ciphertext logging for testing the encryption
-   Basic handling for offline/non-existent users

## Tech Stack

-   **Python**
-   **WebSockets** --- real-time client/server communication
-   **Cryptography** --- RSA and OAEP implementation
-   **Tkinter** --- desktop GUI
-   **JSON** --- message structure and communication

## Project Structure

``` text
rsa-end-to-end-encrypted-chat/
│
├── server.py          # WebSocket relay server
├── client.py          # Original command-line client
├── client_gui.py      # Tkinter GUI client
├── crypto.py          # Cryptography-related functions
├── key_manager.py     # RSA key generation/loading
├── test_keys.py       # Key generation tests
├── test_rsa.py        # RSA encryption/decryption tests
├── requirements.txt   # Python dependencies
├── .gitignore
└── README.md
```

## Running the Project

### 1. Clone the repository

``` bash
git clone https://github.com/Saketsingh711/rsa-end-to-end-encrypted-chat.git
cd rsa-end-to-end-encrypted-chat
```

### 2. Create a virtual environment

``` bash
python -m venv .venv
```

On Windows PowerShell:

``` powershell
.venv\Scripts\activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

### 4. Start the server

Open one terminal:

``` bash
python server.py
```

You should see:

``` text
Server running on ws://localhost:8765
```

### 5. Start the clients

Open two more terminals and run:

``` bash
python client_gui.py
```

Run it twice to create two chat windows.

For example:

``` text
Client 1 → Alice
Client 2 → Bob
```

Then enter the recipient, request their public key, and start chatting.

## How the Encryption Works

Each user has an RSA key pair:

``` text
Public Key
    ↓
Can be shared with other users

Private Key
    ↓
Stays with the owner
```

If Alice wants to send a message to Bob:

1.  Alice obtains Bob's public key.
2.  Alice encrypts the message using Bob's public key and RSA-OAEP.
3.  The encrypted ciphertext is sent to the WebSocket server.
4.  The server forwards the ciphertext to Bob.
5.  Bob decrypts it using his private key.

The server never needs Bob's private key.

### Why RSA-OAEP?

OAEP (Optimal Asymmetric Encryption Padding) adds randomized padding to
RSA encryption. This means encrypting the same plaintext multiple times
doesn't normally produce the same ciphertext.

For example:

``` text
"Hello Bob"
      ↓
RSA-OAEP
      ↓
8f71a2c9...
```

Sending `"Hello Bob"` again can produce different ciphertext.

## Testing the Encryption

One of the useful parts of this project is that the server can be used
to demonstrate what it actually receives.

Instead of seeing:

``` text
Hello Bob
```

the server receives something similar to:

``` text
Encrypted message: 91a7c3f8...
```

Meanwhile, Bob's client decrypts the ciphertext and displays:

``` text
Alice: Hello Bob
```

This provides a simple way to demonstrate the difference between the
plaintext visible to the users and the ciphertext handled by the relay
server.

## Security Considerations

This is an **educational cybersecurity project**, not a production-ready
replacement for applications such as Signal or other mature secure
messaging systems.

There are several security features that could be added in the future:

-   Authenticated public-key verification
-   Protection against man-in-the-middle attacks during key exchange
-   Hybrid encryption using RSA for key exchange and AES-GCM for message
    encryption
-   Forward secrecy
-   User authentication
-   Replay protection
-   Secure/encrypted private-key storage
-   Better message integrity and protocol design
-   Secure deployment using TLS/WSS

These limitations are intentional learning points for the project.

## What I Learned

Building this project helped me understand cryptography at a more
practical level instead of only reading about public and private keys.

Some of the main things I worked with were:

-   RSA public/private key cryptography
-   RSA-OAEP
-   Key generation and storage
-   WebSocket communication
-   Asynchronous Python programming
-   Client/server architecture
-   GUI development with Tkinter
-   The difference between plaintext and ciphertext
-   Why encryption alone isn't enough to make a messaging system fully
    secure

## Future Improvements

The next version could move toward a hybrid encryption model:

``` text
RSA
 ↓
Securely exchange AES session key
 ↓
AES-GCM
 ↓
Encrypt actual messages
```

Other possible improvements include user authentication, verified key
fingerprints, better session management, and eventually running the
server over a secure internet connection.

## Disclaimer

This project was created for learning and demonstration purposes. It
should not be used for transmitting sensitive information in its current
form.
