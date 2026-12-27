
import shutil
import uuid
from pathlib import Path

from encryption.rsa import (
    generate_rsa_keys,
    load_private_key,
    load_public_key
)


PROJECT_DIRECTORY = Path(__file__).resolve().parent
KEY_DIRECTORY = PROJECT_DIRECTORY / "keys" / "users"

# Generate a temporary, unique test UserID.
user_id = "USER-" + uuid.uuid4().hex[:8].upper()
passphrase = "TemporaryTestPass123!"

user_directory = KEY_DIRECTORY / user_id

try:
    print("Generating temporary RSA keys...")

    generate_rsa_keys(user_id, passphrase)

    print("Loading private key...")
    private_key = load_private_key(user_id, passphrase)

    print("Loading public key...")
    public_key = load_public_key(user_id)

    assert private_key.key_size >= 2048
    assert public_key.key_size >= 2048

    print("Private key size:", private_key.key_size)
    print("Public key size:", public_key.key_size)

    print("RSA key generation and loading test successful!")

finally:
    # Remove only this test's temporary key directory.
    if user_directory.exists():
        shutil.rmtree(user_directory)

    print("Temporary RSA test keys cleaned up.")

