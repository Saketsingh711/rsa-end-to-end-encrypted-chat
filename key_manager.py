from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


KEYS_FOLDER = Path("keys")
KEYS_FOLDER.mkdir(exist_ok=True)


def generate_keys(username):

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    with open(KEYS_FOLDER / f"{username}_private.pem", "wb") as f:
        f.write(private_bytes)

    with open(KEYS_FOLDER / f"{username}_public.pem", "wb") as f:
        f.write(public_bytes)

    return private_key, public_key


def load_private_key(username):

    with open(KEYS_FOLDER / f"{username}_private.pem", "rb") as f:
        return serialization.load_pem_private_key(
            f.read(),
            password=None
        )


def load_public_key(username):

    with open(KEYS_FOLDER / f"{username}_public.pem", "rb") as f:
        return serialization.load_pem_public_key(
            f.read()
        )

def get_or_create_keys(username):

    private_path = KEYS_FOLDER / f"{username}_private.pem"
    public_path = KEYS_FOLDER / f"{username}_public.pem"

    if private_path.exists() and public_path.exists():

        private_key = load_private_key(username)
        public_key = load_public_key(username)

        return private_key, public_key

    return generate_keys(username)