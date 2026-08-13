import asyncio
import json
import threading
import tkinter as tk
from tkinter import messagebox

import websockets

from key_manager import get_or_create_keys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes


# Stores public keys received from other users
received_public_keys = {}


class ChatApp:

    def __init__(self, root):

        self.root = root

        self.root.title("SecureChat")
        self.root.geometry("750x700")
        self.root.minsize(650, 600)

        # ==================================================
        # COLORS
        # ==================================================

        self.bg = "#111827"
        self.panel = "#1F2937"
        self.input_bg = "#374151"
        self.text_color = "#F9FAFB"
        self.secondary = "#9CA3AF"
        self.accent = "#3B82F6"
        self.accent_hover = "#2563EB"
        self.success = "#22C55E"
        self.error = "#EF4444"

        self.root.configure(bg=self.bg)

        # ==================================================
        # VARIABLES
        # ==================================================

        self.username = None
        self.private_key = None
        self.public_key = None
        self.websocket = None
        self.connected = False

        # ==================================================
        # MAIN GRID
        # ==================================================

        self.root.grid_rowconfigure(0, weight=0)   # Header
        self.root.grid_rowconfigure(1, weight=0)   # Username
        self.root.grid_rowconfigure(2, weight=1)   # Chat area
        self.root.grid_rowconfigure(3, weight=0)   # Recipient
        self.root.grid_rowconfigure(4, weight=0)   # Message

        self.root.grid_columnconfigure(0, weight=1)

        # ==================================================
        # HEADER
        # ==================================================

        header = tk.Frame(
            root,
            bg=self.panel,
            height=70
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew"
        )

        header.grid_propagate(False)

        title = tk.Label(
            header,
            text="🔐 SecureChat",
            font=("Segoe UI", 20, "bold"),
            bg=self.panel,
            fg=self.text_color
        )

        title.pack(
            side="left",
            padx=20
        )

        self.status_label = tk.Label(
            header,
            text="● Disconnected",
            font=("Segoe UI", 10),
            bg=self.panel,
            fg=self.secondary
        )

        self.status_label.pack(
            side="right",
            padx=20
        )

        # ==================================================
        # USERNAME SECTION
        # ==================================================

        login_frame = tk.Frame(
            root,
            bg=self.bg
        )

        login_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=20,
            pady=(15, 10)
        )

        login_frame.grid_columnconfigure(
            0,
            weight=1
        )

        tk.Label(
            login_frame,
            text="Username",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg,
            fg=self.secondary
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w"
        )

        self.username_entry = tk.Entry(
            login_frame,
            font=("Segoe UI", 11),
            bg=self.input_bg,
            fg=self.text_color,
            insertbackground=self.text_color,
            relief="flat"
        )

        self.username_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            ipady=8,
            pady=(5, 0)
        )

        self.connect_button = tk.Button(
            login_frame,
            text="Connect",
            command=self.start_connection,
            font=("Segoe UI", 10, "bold"),
            bg=self.accent,
            fg="white",
            activebackground=self.accent_hover,
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=20
        )

        self.connect_button.grid(
            row=1,
            column=1,
            padx=(10, 0),
            pady=(5, 0),
            ipady=5
        )

        # ENTER = CONNECT
        self.username_entry.bind(
            "<Return>",
            lambda event: self.start_connection()
        )

        # ==================================================
        # CHAT AREA
        # ==================================================

        chat_frame = tk.Frame(
            root,
            bg=self.panel
        )

        chat_frame.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=20,
            pady=5
        )

        chat_frame.grid_rowconfigure(
            0,
            weight=1
        )

        chat_frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.chat_area = tk.Text(
            chat_frame,
            font=("Segoe UI", 11),
            bg=self.panel,
            fg=self.text_color,
            insertbackground=self.text_color,
            relief="flat",
            wrap="word",
            state="disabled",
            padx=15,
            pady=15
        )

        self.chat_area.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        # Message styles

        self.chat_area.tag_config(
            "normal",
            foreground=self.text_color
        )

        self.chat_area.tag_config(
            "system",
            foreground=self.secondary
        )

        self.chat_area.tag_config(
            "success",
            foreground=self.success
        )

        self.chat_area.tag_config(
            "error",
            foreground=self.error
        )

        self.chat_area.tag_config(
            "you",
            foreground="#60A5FA"
        )

        # ==================================================
        # RECIPIENT SECTION
        # ==================================================

        recipient_frame = tk.Frame(
            root,
            bg=self.bg
        )

        recipient_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=20,
            pady=(10, 5)
        )

        recipient_frame.grid_columnconfigure(
            0,
            weight=1
        )

        tk.Label(
            recipient_frame,
            text="Recipient",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg,
            fg=self.secondary
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w"
        )

        self.receiver_entry = tk.Entry(
            recipient_frame,
            font=("Segoe UI", 11),
            bg=self.input_bg,
            fg=self.text_color,
            insertbackground=self.text_color,
            relief="flat"
        )

        self.receiver_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            ipady=8,
            pady=(5, 0)
        )

        self.key_button = tk.Button(
            recipient_frame,
            text="Get Public Key",
            command=self.request_key,
            font=("Segoe UI", 10),
            bg=self.input_bg,
            fg=self.text_color,
            activebackground="#4B5563",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=15
        )

        self.key_button.grid(
            row=1,
            column=1,
            padx=(10, 0),
            pady=(5, 0),
            ipady=5
        )

        # ENTER = GET PUBLIC KEY
        self.receiver_entry.bind(
            "<Return>",
            lambda event: self.request_key()
        )

        # ==================================================
        # MESSAGE SECTION
        # ==================================================

        message_frame = tk.Frame(
            root,
            bg=self.bg
        )

        message_frame.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=20,
            pady=(5, 20)
        )

        message_frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.message_entry = tk.Entry(
            message_frame,
            font=("Segoe UI", 11),
            bg=self.input_bg,
            fg=self.text_color,
            insertbackground=self.text_color,
            relief="flat"
        )

        self.message_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            ipady=9
        )

        self.send_button = tk.Button(
            message_frame,
            text="Send",
            command=self.send_message,
            font=("Segoe UI", 10, "bold"),
            bg=self.accent,
            fg="white",
            activebackground=self.accent_hover,
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=22
        )

        self.send_button.grid(
            row=0,
            column=1,
            padx=(10, 0),
            ipady=6
        )

        # ENTER = SEND
        self.message_entry.bind(
            "<Return>",
            lambda event: self.send_message()
        )

    # ==================================================
    # DISPLAY MESSAGE
    # ==================================================

    def display_message(self, text, tag="normal"):

        self.root.after(
            0,
            self._display_message,
            text,
            tag
        )

    def _display_message(self, text, tag):

        self.chat_area.config(
            state="normal"
        )

        self.chat_area.insert(
            tk.END,
            text + "\n",
            tag
        )

        self.chat_area.config(
            state="disabled"
        )

        self.chat_area.see(
            tk.END
        )

    # ==================================================
    # CONNECT
    # ==================================================

    def start_connection(self):

        if self.connected:
            return

        username = self.username_entry.get().strip()

        if not username:

            messagebox.showerror(
                "Invalid Username",
                "Please enter a username."
            )

            return

        self.username = username

        self.private_key, self.public_key = get_or_create_keys(
            username
        )

        self.display_message(
            f"Connecting as {username}...",
            "system"
        )

        self.connect_button.config(
            state="disabled"
        )

        threading.Thread(
            target=self.run_async_loop,
            daemon=True
        ).start()

    # ==================================================
    # ASYNCIO
    # ==================================================

    def run_async_loop(self):

        asyncio.run(
            self.connect_to_server()
        )

    # ==================================================
    # CONNECT TO SERVER
    # ==================================================

    async def connect_to_server(self):

        try:

            self.websocket = await websockets.connect(
                "ws://localhost:8765"
            )

            public_key_bytes = self.public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )

            public_key_string = public_key_bytes.decode(
                "utf-8"
            )

            await self.websocket.send(
                json.dumps({
                    "username": self.username,
                    "public_key": public_key_string
                })
            )

            self.connected = True

            self.root.after(
                0,
                self.update_connected_status
            )

            self.display_message(
                "✓ Connected securely to server.",
                "success"
            )

            await self.receive_messages()

        except Exception as e:

            self.connected = False

            self.root.after(
                0,
                lambda: self.connect_button.config(
                    state="normal"
                )
            )

            self.display_message(
                f"Connection error: {e}",
                "error"
            )

    def update_connected_status(self):

        self.status_label.config(
            text="● Connected",
            fg=self.success
        )

        self.connect_button.config(
            text="Connected",
            state="disabled"
        )

    # ==================================================
    # RECEIVE MESSAGES
    # ==================================================

    async def receive_messages(self):

        try:

            while True:

                data = await self.websocket.recv()

                message = json.loads(data)

                # -------------------------
                # Public key
                # -------------------------

                if message.get("type") == "public_key":

                    username = message["username"]

                    public_key_string = message["public_key"]

                    public_key = serialization.load_pem_public_key(
                        public_key_string.encode("utf-8")
                    )

                    received_public_keys[username] = public_key

                    self.display_message(
                        f"✓ Public key received for {username}",
                        "success"
                    )

                # -------------------------
                # Server error
                # -------------------------

                elif message.get("type") == "error":

                    self.display_message(
                        f"⚠ {message['message']}",
                        "error"
                    )

                # -------------------------
                # Encrypted message
                # -------------------------

                else:

                    encrypted_message = bytes.fromhex(
                        message["message"]
                    )

                    decrypted_message = self.private_key.decrypt(
                        encrypted_message,

                        padding.OAEP(
                            mgf=padding.MGF1(
                                algorithm=hashes.SHA256()
                            ),

                            algorithm=hashes.SHA256(),

                            label=None
                        )
                    )

                    decrypted_message = decrypted_message.decode(
                        "utf-8"
                    )

                    self.display_message(
                        f"{message['from']}: {decrypted_message}"
                    )

        except websockets.ConnectionClosed:

            self.connected = False

            self.root.after(
                0,
                lambda: self.status_label.config(
                    text="● Disconnected",
                    fg=self.secondary
                )
            )

            self.display_message(
                "Connection closed.",
                "error"
            )

    # ==================================================
    # REQUEST PUBLIC KEY
    # ==================================================

    def request_key(self):

        receiver = self.receiver_entry.get().strip()

        if not receiver:

            messagebox.showwarning(
                "Missing Recipient",
                "Please enter a username."
            )

            return

        if not self.connected:

            messagebox.showwarning(
                "Not Connected",
                "Connect to the server first."
            )

            return

        if receiver == self.username:

            messagebox.showwarning(
                "Invalid Recipient",
                "You cannot send a message to yourself."
            )

            return

        # Already have the key
        if receiver in received_public_keys:

            self.display_message(
                f"✓ Public key for {receiver} is already available.",
                "success"
            )

            return

        threading.Thread(
            target=self.run_request_key,
            args=(receiver,),
            daemon=True
        ).start()

    def run_request_key(self, receiver):

        asyncio.run(
            self.request_public_key(receiver)
        )

    async def request_public_key(self, receiver):

        await self.websocket.send(
            json.dumps({
                "type": "get_public_key",
                "username": receiver
            })
        )

    # ==================================================
    # SEND MESSAGE
    # ==================================================

    def send_message(self):

        receiver = self.receiver_entry.get().strip()

        text = self.message_entry.get().strip()

        if not receiver:

            messagebox.showwarning(
                "Missing Recipient",
                "Enter the recipient's username."
            )

            return

        if not text:
            return

        if not self.connected:

            messagebox.showwarning(
                "Not Connected",
                "Connect to the server first."
            )

            return

        if receiver not in received_public_keys:

            messagebox.showwarning(
                "Public Key Required",
                f"Public key for '{receiver}' is not available.\n\n"
                f"Press Enter in the Recipient field first."
            )

            return

        public_key = received_public_keys[receiver]

        # Convert message to bytes
        message_bytes = text.encode("utf-8")

        # RSA-OAEP encryption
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

        # Convert encrypted bytes to hexadecimal
        encrypted_message_string = encrypted_message.hex()

        message = {
            "from": self.username,
            "to": receiver,
            "message": encrypted_message_string
        }

        threading.Thread(
            target=self.run_send_message,
            args=(message,),
            daemon=True
        ).start()

        self.display_message(
            f"You: {text}",
            "you"
        )

        self.message_entry.delete(
            0,
            tk.END
        )

    def run_send_message(self, message):

        asyncio.run(
            self.send_encrypted_message(message)
        )

    async def send_encrypted_message(self, message):

        await self.websocket.send(
            json.dumps(message)
        )


# ======================================================
# START APPLICATION
# ======================================================

root = tk.Tk()

app = ChatApp(root)

root.mainloop()