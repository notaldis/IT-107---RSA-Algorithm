
import json
import base64

from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.exceptions import InvalidTag

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from encryption.rsa import (
    validate_user_id,
    load_private_key,
    load_public_key
)
from encryption.signatures import verify_signature
from audit.activity_log import log_activity


PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]

KEY_DIRECTORY = PROJECT_DIRECTORY / "keys" / "users"

DATABASE_FILE = PROJECT_DIRECTORY / "database" / "users.json"

ENCRYPTED_FILE = (
    PROJECT_DIRECTORY
    / "messages"
    / "encrypted_messages.jsonl"
)


def find_message(message_id):

    if not ENCRYPTED_FILE.exists():
        raise FileNotFoundError("No encrypted message records were found.")

    with open(ENCRYPTED_FILE, "r", encoding="utf-8") as file:

        for line in file:

            if not line.strip():
                continue

            record = json.loads(line)

            if record.get("msg_id") == message_id.strip():
                return record

    return None


def load_encrypted_record(message_id=None, record_text=None, record_file=None):

    requested_id = message_id.strip() if message_id else None

    if record_text and record_text.strip():

        record = json.loads(record_text)

    elif record_file:

        selected_file = Path(record_file)

        if not selected_file.is_file():
            raise ValueError("The selected encrypted file does not exist.")

        if selected_file.stat().st_size > 1024 * 1024:
            raise ValueError(
                "The encrypted file is too large. Maximum size is 1 MB."
            )

        file_content = selected_file.read_text(
            encoding="utf-8"
        ).strip()

        if not file_content:
            raise ValueError("The selected encrypted file is empty.")

        try:
            parsed_content = json.loads(file_content)

            if isinstance(parsed_content, dict):
                records = [parsed_content]

            else:
                raise ValueError(
                    "The selected file must contain encrypted JSON objects."
                )

        except json.JSONDecodeError:

            records = []

            for line in file_content.splitlines():

                if not line.strip():
                    continue

                try:
                    parsed_record = json.loads(line)

                except json.JSONDecodeError as error:
                    raise ValueError(
                        "The selected JSON Lines file contains an invalid record."
                    ) from error

                if not isinstance(parsed_record, dict):
                    raise ValueError(
                        "Each JSON Lines record must be a JSON object."
                    )

                records.append(parsed_record)

        if not records:
            raise ValueError("No encrypted records were found in the file.")

        if requested_id:

            matching_records = [
                item for item in records
                if item.get("msg_id") == requested_id
            ]

            if not matching_records:
                raise ValueError(
                    "The Message ID does not match any record in the selected file."
                )

            record = matching_records[0]

        elif len(records) == 1:

            record = records[0]

        else:

            raise ValueError(
                "This file contains multiple messages. Enter the Message ID "
                "of the message you want to decrypt."
            )

    elif requested_id:

        record = find_message(requested_id)

        if record is None:
            raise ValueError("Message ID was not found.")

    else:

        raise ValueError(
            "Enter a Message ID, select an encrypted file, "
            "or paste an encrypted record."
        )

    if not isinstance(record, dict):
        raise ValueError("The encrypted record must be a JSON object.")

    required_fields = [
        "msg_id",
        "sender_user_id",
        "recipient_user_id",
        "encrypted_aes_key",
        "nonce",
        "ciphertext"
    ]

    for field in required_fields:

        if field not in record:
            raise ValueError(
                f"The encrypted record is missing the {field} field."
            )

    validate_user_id(record["sender_user_id"])
    validate_user_id(record["recipient_user_id"])

    if record.get("algorithm") != "AES-256-GCM":
        raise ValueError("Unsupported message encryption algorithm.")

    if record.get("key_encryption") != "RSA-OAEP-SHA256":
        raise ValueError("Unsupported key encryption algorithm.")

    return record


def load_sender_public_key(sender_user_id):

    validate_user_id(sender_user_id)

    with open(DATABASE_FILE, "r", encoding="utf-8") as file:
        users = json.load(file)

    if not isinstance(users, list):
        raise ValueError("The user database is invalid.")

    sender = next(
        (
            user for user in users
            if (
                isinstance(user, dict)
                and user.get("user_id") == sender_user_id
                and user.get("status") == "active"
            )
        ),
        None
    )

    if sender is None:
        raise ValueError("Sender account was not found or is inactive.")

    return load_public_key(sender_user_id)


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


def record_decryption_failure(account, message_id=None, reason="Decryption failed"):

    log_activity(
        event="MESSAGE_DECRYPTION_FAILED",
        user_id=account.get("user_id") if account else None,
        status="FAILED",
        details={
            "msg_id": message_id,
            "reason": reason
        }
    )


def decrypt_message(
    account,
    passphrase,
    message_id=None,
    record_text=None,
    record_file=None
):

    if not account:
        return False, "You must be logged in to decrypt messages.", None

    if not passphrase:
        record_decryption_failure(
            account,
            message_id,
            "Missing private-key passphrase"
        )
        return False, "Private-key passphrase is required.", None

    record = None

    try:

        record = load_encrypted_record(
            message_id,
            record_text,
            record_file
        )

    except (ValueError, TypeError, KeyError, OSError) as error:

        record_decryption_failure(
            account,
            message_id,
            f"Invalid message input: {error}"
        )

        return False, f"Invalid message input: {error}", None

    try:

        if record["recipient_user_id"] != account["user_id"]:
            record_decryption_failure(
                account,
                record.get("msg_id"),
                "Message is not addressed to this account"
            )
            return False, "This message is not addressed to your account.", None

        validate_user_id(account.get("user_id"))
        validate_user_id(record.get("sender_user_id"))
        validate_user_id(record.get("recipient_user_id"))

        private_key = load_private_key(
            account["user_id"],
            passphrase
        )

        encrypted_aes_key = base64.b64decode(
            record["encrypted_aes_key"],
            validate=True
        )

        nonce = base64.b64decode(
            record["nonce"],
            validate=True
        )

        ciphertext = base64.b64decode(
            record["ciphertext"],
            validate=True
        )

        aes_key = private_key.decrypt(
            encrypted_aes_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        if len(aes_key) != 32:
            raise ValueError("The recovered AES key is invalid.")

        aes = AESGCM(aes_key)

        plaintext = aes.decrypt(
            nonce,
            ciphertext,
            None
        )

        message = plaintext.decode("utf-8")

        # Verify the sender's digital signature.
        if "signature" not in record:

            signature_status = "UNSIGNED - LEGACY MESSAGE"

        else:

            if record.get("signature_algorithm") != "RSA-PSS-SHA256":
                raise ValueError("Unsupported digital signature algorithm.")

            signature = base64.b64decode(
                record["signature"],
                validate=True
            )

            sender_public_key = load_sender_public_key(
                record["sender_user_id"]
            )

            signature_data = create_signature_data(
                record["msg_id"],
                record["sender_user_id"],
                record["recipient_user_id"],
                message
            )

            signature_valid = verify_signature(
                signature_data,
                signature,
                sender_public_key
            )

            if not signature_valid:

                log_activity(
                    event="SIGNATURE_VERIFICATION_FAILED",
                    user_id=account["user_id"],
                    status="FAILED",
                    details={
                        "msg_id": record["msg_id"],
                        "signature_status": "INVALID"
                    }
                )

                record_decryption_failure(
                    account,
                    record["msg_id"],
                    "Digital signature verification failed"
                )

                return False, (
                    "Digital signature verification failed. "
                    "The message or its identifying information may have been altered."
                ), None

            signature_status = "VALID - SIGNATURE VERIFIED"

            log_activity(
                event="SIGNATURE_VERIFIED",
                user_id=account["user_id"],
                status="SUCCESS",
                details={
                    "msg_id": record["msg_id"],
                    "signature_status": signature_status
                }
            )

        # Record successful message decryption.
        log_activity(
            event="MESSAGE_DECRYPTED",
            user_id=account["user_id"],
            status="SUCCESS",
            details={
                "msg_id": record["msg_id"],
                "signature_status": signature_status
            }
        )

        return True, "Message decrypted successfully.", {
            "msg_id": record["msg_id"],
            "sender_user_id": record["sender_user_id"],
            "message": message,
            "signature_status": signature_status
        }

    except InvalidTag:
        record_decryption_failure(
            account,
            record.get("msg_id") if record else message_id,
            "Message authentication failed"
        )

        return False, (
            "Message authentication failed. "
            "The ciphertext may have been altered."
        ), None

    except (ValueError, TypeError, KeyError, OSError):
        record_decryption_failure(
            account,
            record.get("msg_id") if record else message_id,
            "Invalid message record or private-key credentials"
        )

        return False, (
            "Decryption failed. Check the message record "
            "and private-key passphrase."
        ), None

    except Exception:
        record_decryption_failure(
            account,
            record.get("msg_id") if record else message_id,
            "Unexpected decryption error"
        )

        return False, "An unexpected decryption error occurred.", None
