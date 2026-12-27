import stat
import secrets
import json
import base64
import os

if os.name == "nt":
    import msvcrt
else:
    import fcntl

from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

from encryption.rsa import load_private_key, load_public_key
from encryption.aes import encrypt_with_aes
from encryption.signatures import sign_message
from audit.activity_log import log_activity


PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]

DATABASE_FILE = PROJECT_DIRECTORY / "database" / "users.json"
KEY_DIRECTORY = PROJECT_DIRECTORY / "keys" / "users"

MESSAGE_DIRECTORY = PROJECT_DIRECTORY / "messages"

PLAINTEXT_FILE = MESSAGE_DIRECTORY / "plaintext_messages.jsonl"
ENCRYPTED_FILE = MESSAGE_DIRECTORY / "encrypted_messages.jsonl"



def secure_append_message_pair(
    plaintext_path,
    plaintext_record,
    encrypted_path,
    encrypted_record
):
    """
    Append both message records under exclusive file locks.

    Uses Windows byte-range locking or Linux flock.
    Restores original archive sizes if a write fails.
    """

    paths = (Path(plaintext_path), Path(encrypted_path))

    if (
        paths[0] == paths[1]
        or paths[0].parent != MESSAGE_DIRECTORY
        or paths[1].parent != MESSAGE_DIRECTORY
        or set(paths) != {PLAINTEXT_FILE, ENCRYPTED_FILE}
    ):
        raise ValueError("Invalid message archive paths.")

    MESSAGE_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
        mode=0o700
    )

    if (
        MESSAGE_DIRECTORY.is_symlink()
        or (
            hasattr(MESSAGE_DIRECTORY, "is_junction")
            and MESSAGE_DIRECTORY.is_junction()
        )
        or not MESSAGE_DIRECTORY.is_dir()
    ):
        raise OSError("Invalid message storage directory.")

    if os.name != "nt":
        os.chmod(MESSAGE_DIRECTORY, 0o700)

    records = {
        paths[0]: (
            json.dumps(plaintext_record, ensure_ascii=False) + "\n"
        ).encode("utf-8"),
        paths[1]: (
            json.dumps(encrypted_record, ensure_ascii=False) + "\n"
        ).encode("utf-8")
    }

    descriptors = {}
    original_sizes = {}
    locked_descriptors = []

    flags = (
        os.O_RDWR
        | os.O_CREAT
        | os.O_APPEND
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
        | getattr(os, "O_CLOEXEC", 0)
        | getattr(os, "O_BINARY", 0)
    )

    def lock_file(descriptor):
        if os.name == "nt":
            os.lseek(descriptor, 0, os.SEEK_SET)
            msvcrt.locking(
                descriptor,
                msvcrt.LK_LOCK,
                1
            )
        else:
            fcntl.flock(
                descriptor,
                fcntl.LOCK_EX
            )

    def unlock_file(descriptor):
        if os.name == "nt":
            os.lseek(descriptor, 0, os.SEEK_SET)
            msvcrt.locking(
                descriptor,
                msvcrt.LK_UNLCK,
                1
            )
        else:
            fcntl.flock(
                descriptor,
                fcntl.LOCK_UN
            )

    try:
        # Open both archives in a consistent order.
        for path in sorted(paths, key=str):

            if path.is_symlink() or (
                hasattr(path, "is_junction") and path.is_junction()
            ):
                raise OSError("Message archive cannot be a symbolic link.")

            descriptor = os.open(path, flags, 0o600)
            descriptors[path] = descriptor

            file_info = os.fstat(descriptor)

            if not stat.S_ISREG(file_info.st_mode):
                raise OSError("Message archive must be a regular file.")

            # Reject Windows reparse-point files.
            if (
                os.name == "nt"
                and getattr(file_info, "st_file_attributes", 0) & 0x400
            ):
                raise OSError("Message archive cannot be a reparse point.")

            if os.name != "nt":
                os.fchmod(descriptor, 0o600)

        # Lock both files before checking their original sizes.
        for path in sorted(paths, key=str):
            descriptor = descriptors[path]
            lock_file(descriptor)
            locked_descriptors.append(descriptor)

        for path in paths:
            original_sizes[path] = os.fstat(
                descriptors[path]
            ).st_size

        # Append both complete records.
        for path in paths:

            descriptor = descriptors[path]
            record_data = records[path]
            bytes_written = 0

            while bytes_written < len(record_data):

                written = os.write(
                    descriptor,
                    record_data[bytes_written:]
                )

                if written <= 0:
                    raise OSError("Unable to write message record.")

                bytes_written += written

            os.fsync(descriptor)

    except Exception as original_error:

        rollback_failed = False

        for path, original_size in original_sizes.items():
            try:
                descriptor = descriptors[path]

                os.ftruncate(
                    descriptor,
                    original_size
                )

                os.fsync(descriptor)

            except OSError:
                rollback_failed = True

        if rollback_failed:
            raise OSError(
                "Message storage failed and rollback was incomplete. "
                "Do not retry until the archives have been inspected."
            ) from original_error

        raise

    finally:
        # Release locks and close every opened descriptor.
        # Closing a descriptor also releases its operating-system lock.
        for descriptor in reversed(locked_descriptors):
            try:
                unlock_file(descriptor)
            except OSError:
                pass

        for descriptor in descriptors.values():
            try:
                os.close(descriptor)
            except OSError:
                pass



def load_users():

    with open(DATABASE_FILE, "r", encoding="utf-8") as file:
        users = json.load(file)

    if not isinstance(users, list):
        raise ValueError("The user database is invalid.")

    return users


def get_recipient(recipient_user_id):

    users = load_users()

    for user in users:

        if (
            user.get("user_id") == recipient_user_id
            and user.get("status") == "active"
        ):
            return user

    return None


def load_recipient_public_key(recipient_user_id):

    return load_public_key(recipient_user_id)


def load_sender_private_key(sender_user_id, passphrase):

    return load_private_key(sender_user_id, passphrase)


def create_signature_data(
    message_id,
    sender_user_id,
    recipient_user_id,
    message
):

    return json.dumps(
        {
            "msg_id": message_id,
            "sender_user_id": sender_user_id,
            "recipient_user_id": recipient_user_id,
            "message": message
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    )


def encrypt_message(
    sender_account,
    recipient_user_id,
    message,
    passphrase
):

    if not sender_account:
        return False, "You must be logged in to send a message.", None

    if not recipient_user_id:
        return False, "Please select a recipient.", None

    if not message or not message.strip():
        return False, "Message cannot be empty.", None

    if not passphrase:
        return False, "Your private-key passphrase is required.", None

    try:

        sender_user_id = sender_account["user_id"]

        recipient = get_recipient(recipient_user_id)

        if recipient is None:
            return False, "Recipient account was not found or is inactive.", None

        sender = next(
            (
                user for user in load_users()
                if (
                    user.get("user_id") == sender_user_id
                    and user.get("status") == "active"
                )
            ),
            None
        )

        if sender is None:
            return False, "Sender account was not found or is inactive.", None

        recipient_public_key = load_recipient_public_key(
            recipient_user_id
        )

        sender_private_key = load_sender_private_key(
            sender_user_id,
            passphrase
        )

        message_id = "MSG-" + secrets.token_hex(16).upper()

        # Create data that will be digitally signed.
        signature_data = create_signature_data(
            message_id,
            sender_user_id,
            recipient_user_id,
            message
        )

        # Sign the message and its identifying information.
        signature = sign_message(
            signature_data,
            sender_private_key
        )

        # Encrypt the message using AES-256-GCM.
        aes_key, nonce, encrypted_message = encrypt_with_aes(message)

        # Encrypt the AES key using the recipient's RSA public key.
        encrypted_aes_key = recipient_public_key.encrypt(
            aes_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        plaintext_record = {
            "msg_id": message_id,
            "sender_user_id": sender_user_id,
            "sender_username": sender_account["username"],
            "recipient_user_id": recipient_user_id,
            "message": message
        }

        encrypted_record = {
            "msg_id": message_id,
            "sender_user_id": sender_user_id,
            "recipient_user_id": recipient_user_id,
            "algorithm": "AES-256-GCM",
            "key_encryption": "RSA-OAEP-SHA256",
            "signature_algorithm": "RSA-PSS-SHA256",
            "signature": base64.b64encode(
                signature
            ).decode("utf-8"),
            "encrypted_aes_key": base64.b64encode(
                encrypted_aes_key
            ).decode("utf-8"),
            "nonce": base64.b64encode(
                nonce
            ).decode("utf-8"),
            "ciphertext": base64.b64encode(
                encrypted_message
            ).decode("utf-8")
        }

        # Save the message records with restricted permissions.
        secure_append_message_pair(
            PLAINTEXT_FILE,
            plaintext_record,
            ENCRYPTED_FILE,
            encrypted_record
        )
        # Record successful message encryption.
        try:
            activity_logged = log_activity(
                event="MESSAGE_ENCRYPTED",
                user_id=sender_user_id,
                status="SUCCESS",
                details={
                    "msg_id": message_id,
                    "recipient_user_id": recipient_user_id
                }
            )
        except Exception:
            activity_logged = False

        if activity_logged:
            return (
                True,
                "Message encrypted and digitally signed successfully.",
                message_id
            )

        return (
            True,
            "Message encrypted and stored successfully, but the activity log could not be saved.",
            message_id
        )

    except (OSError, ValueError, TypeError, KeyError) as error:

        return False, f"Encryption failed: {error}", None

    except Exception:

        return False, "An unexpected encryption error occurred.", None
