import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def encrypt_with_aes(message):
    aes_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)

    aes = AESGCM(aes_key)

    encrypted_message = aes.encrypt(
        nonce,
        message.encode("utf-8"),
        None
    )

    return aes_key, nonce, encrypted_message


def decrypt_with_aes(aes_key, nonce, encrypted_message):
    aes = AESGCM(aes_key)

    decrypted_message = aes.decrypt(
        nonce,
        encrypted_message,
        None
    )

    return decrypted_message.decode("utf-8")
