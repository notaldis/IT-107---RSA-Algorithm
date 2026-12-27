
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.exceptions import InvalidSignature


def sign_message(message, private_key):

    if not message:
        raise ValueError("Message cannot be empty.")

    if private_key is None:
        raise ValueError("A valid private key is required.")

    message_data = message.encode("utf-8")

    signature = private_key.sign(
        message_data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    return signature


def verify_signature(message, signature, public_key):

    if not message or not signature or public_key is None:
        return False

    try:

        message_data = message.encode("utf-8")

        public_key.verify(
            signature,
            message_data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        return True

    except (InvalidSignature, ValueError, TypeError):
        return False
