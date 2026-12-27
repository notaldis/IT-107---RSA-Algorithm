
import os
import re
import shutil
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization


PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]
KEY_DIRECTORY = PROJECT_DIRECTORY / "keys" / "users"

USER_ID_PATTERN = re.compile(r"USER-[A-F0-9]{8}\Z")
LEGACY_TEST_IDS = {"TEST001"}

ALLOWED_KEY_FILES = {
    "private_key.pem",
    "public_key.pem"
}


def validate_user_id(user_id):
    if not isinstance(user_id, str):
        raise ValueError("Invalid user ID.")

    if not (
        USER_ID_PATTERN.fullmatch(user_id)
        or user_id in LEGACY_TEST_IDS
    ):
        raise ValueError("Invalid user ID.")

    return user_id


def get_key_file_path(user_id, filename):
    validate_user_id(user_id)

    if filename not in ALLOWED_KEY_FILES:
        raise ValueError("Invalid key filename.")

    if KEY_DIRECTORY.is_symlink():
        raise ValueError("The key directory cannot be a symbolic link.")

    user_directory = KEY_DIRECTORY / user_id

    if user_directory.is_symlink():
        raise ValueError("The user key directory cannot be a symbolic link.")

    key_path = user_directory / filename

    if key_path.is_symlink():
        raise ValueError("Key files cannot be symbolic links.")

    if user_directory.exists():
        if user_directory.resolve().parent != KEY_DIRECTORY.resolve():
            raise ValueError("Invalid user key directory.")

    return key_path


def write_key_file(file_path, key_data, permissions):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL

    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW

    file_descriptor = os.open(
        file_path,
        flags,
        permissions
    )

    try:
        os.fchmod(file_descriptor, permissions)

        with os.fdopen(file_descriptor, "wb") as file:
            file_descriptor = None
            file.write(key_data)
            file.flush()
            os.fsync(file.fileno())

    except Exception:
        if file_descriptor is not None:
            os.close(file_descriptor)

        try:
            Path(file_path).unlink(missing_ok=True)
        except OSError:
            pass

        raise


def generate_rsa_keys(user_id, passphrase):
    validate_user_id(user_id)

    if not isinstance(passphrase, str) or not passphrase:
        raise ValueError("A valid passphrase is required.")

    (PROJECT_DIRECTORY / "keys").mkdir(
        parents=True,
        exist_ok=True,
        mode=0o700
    )

    KEY_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
        mode=0o700
    )

    os.chmod(PROJECT_DIRECTORY / "keys", 0o700)
    os.chmod(KEY_DIRECTORY, 0o700)

    user_directory = KEY_DIRECTORY / user_id

    # Exclusive directory creation prevents reuse of an existing UserID.
    user_directory.mkdir(mode=0o700)

    try:
        os.chmod(user_directory, 0o700)

        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )

        public_key = private_key.public_key()

        encrypted_private_key = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.BestAvailableEncryption(
                passphrase.encode("utf-8")
            )
        )

        public_key_data = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        write_key_file(
            get_key_file_path(user_id, "private_key.pem"),
            encrypted_private_key,
            0o600
        )

        write_key_file(
            get_key_file_path(user_id, "public_key.pem"),
            public_key_data,
            0o644
        )

        return True

    except Exception:
        # This directory was created exclusively by this invocation.
        shutil.rmtree(user_directory)
        raise


def load_private_key(user_id, passphrase):
    validate_user_id(user_id)

    if not isinstance(passphrase, str) or not passphrase:
        raise ValueError("A valid passphrase is required.")

    private_key_path = get_key_file_path(
        user_id,
        "private_key.pem"
    )

    with open(private_key_path, "rb") as file:
        private_key_data = file.read()

    private_key = serialization.load_pem_private_key(
        private_key_data,
        password=passphrase.encode("utf-8")
    )

    if not isinstance(private_key, rsa.RSAPrivateKey):
        raise ValueError("The private key is not an RSA key.")

    if private_key.key_size < 2048:
        raise ValueError("RSA private key must be at least 2048 bits.")

    return private_key


def load_public_key(user_id):
    validate_user_id(user_id)

    public_key_path = get_key_file_path(
        user_id,
        "public_key.pem"
    )

    with open(public_key_path, "rb") as file:
        public_key_data = file.read()

    public_key = serialization.load_pem_public_key(
        public_key_data
    )

    if not isinstance(public_key, rsa.RSAPublicKey):
        raise ValueError("The public key is not an RSA key.")

    if public_key.key_size < 2048:
        raise ValueError("RSA public key must be at least 2048 bits.")

    return public_key
