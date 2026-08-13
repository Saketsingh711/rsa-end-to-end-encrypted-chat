from key_manager import get_or_create_keys
from crypto import encrypt_message, decrypt_message


private_key, public_key = get_or_create_keys("Alice")

message = "Hello Alice"

encrypted = encrypt_message(message, public_key)

print("Encrypted:", encrypted)

decrypted = decrypt_message(encrypted, private_key)

print("Decrypted:", decrypted)