
from cryptography.hazmat.primitives.asymmetric import rsa

from encryption.signatures import (
    sign_message,
    verify_signature
)


# Generate temporary RSA keys for testing
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

public_key = private_key.public_key()


# Original message
message = "This is an ERSA digital signature test."


# Generate digital signature
signature = sign_message(
    message,
    private_key
)

print("Digital signature generated successfully.")


# Verify original message
valid_signature = verify_signature(
    message,
    signature,
    public_key
)

print("Original message verification:", valid_signature)


# Test modified message
modified_message = "This message has been modified."

modified_signature = verify_signature(
    modified_message,
    signature,
    public_key
)

print("Modified message verification:", modified_signature)


# Check results
if valid_signature and not modified_signature:
    print("\nDIGITAL SIGNATURE TEST PASSED!")
else:
    print("\nDIGITAL SIGNATURE TEST FAILED!")
