from key_manager import get_or_create_keys

private_key,public_key = get_or_create_keys("Alice")

print("Private Key: ",private_key)
print("Public Key: ",public_key)