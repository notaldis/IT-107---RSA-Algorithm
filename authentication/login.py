import json
import secrets

from pathlib import Path

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.exceptions import InvalidSignature

from encryption.rsa import (
    validate_user_id,
    load_private_key,
    load_public_key
)
from audit.activity_log import log_activity
from authentication.lockout import (
    MAX_FAILED_ATTEMPTS,
    get_lockout_status,
    record_failed_attempt,
    reset_login_attempts
)


PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]
DATABASE_FILE = PROJECT_DIRECTORY / "database" / "users.json"
KEY_DIRECTORY = PROJECT_DIRECTORY / "keys" / "users"


def record_login_failure(user_id=None, reason="Authentication failed"):
    log_activity(
        event="LOGIN_FAILED",
        user_id=user_id,
        status="FAILED",
        details={"reason": reason}
    )


def authenticate_user(username, passphrase):

    if not isinstance(username, str):
        return False, "Please enter your username and passphrase.", None

    username = username.strip()

    if not username or not passphrase:
        return False, "Please enter your username and passphrase.", None

    try:
        locked, remaining = get_lockout_status(username)

        if locked:
            minutes = (remaining + 59) // 60
            log_activity(
                event="LOGIN_LOCKED",
                status="WARNING",
                details={"reason": "Login attempted during temporary lockout"}
            )
            return (
                False,
                f"Too many failed attempts. Try again in approximately {minutes} minute(s).",
                None
            )

        if not DATABASE_FILE.exists():
            record_login_failure(reason="User database not found")
            return False, "No registered accounts were found.", None

        with open(DATABASE_FILE, "r", encoding="utf-8") as file:
            users = json.load(file)

        if not isinstance(users, list):
            record_login_failure(reason="Invalid user database")
            return False, "The user database is invalid.", None

        account = None

        for user in users:
            if (
                isinstance(user, dict)
                and isinstance(user.get("username"), str)
                and user["username"].casefold() == username.casefold()
            ):
                account = user
                break

        if account is None:
            failed_attempts, lock_seconds = record_failed_attempt(username)
            record_login_failure(reason="Invalid username or passphrase")

            if lock_seconds > 0:
                return (
                    False,
                    "Too many failed attempts. This username is temporarily locked for 15 minutes.",
                    None
                )

            remaining_attempts = MAX_FAILED_ATTEMPTS - failed_attempts
            return (
                False,
                f"Invalid username or passphrase. Attempts remaining: {remaining_attempts}.",
                None
            )

        user_id = account.get("user_id")

        try:
            validate_user_id(user_id)
        except ValueError:
            record_login_failure(reason="Invalid account identifier")
            return False, "Invalid username or passphrase.", None

        if account.get("status") != "active":
            failed_attempts, lock_seconds = record_failed_attempt(username)
            record_login_failure(user_id, "Account is inactive")

            if lock_seconds > 0:
                return (
                    False,
                    "Too many failed attempts. This account is temporarily locked for 15 minutes.",
                    None
                )

            remaining_attempts = MAX_FAILED_ATTEMPTS - failed_attempts
            return (
                False,
                f"This account is not active. Attempts remaining: {remaining_attempts}.",
                None
            )

        private_key = load_private_key(user_id, passphrase)
        public_key = load_public_key(user_id)

        challenge = secrets.token_bytes(32)

        signature = private_key.sign(
            challenge,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        public_key.verify(
            signature,
            challenge,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        authenticated_account = {
            "user_id": user_id,
            "username": account["username"],
            "status": account["status"]
        }

        reset_login_attempts(username)

        log_activity(
            event="LOGIN_SUCCESS",
            user_id=user_id,
            status="SUCCESS"
        )

        return True, "Authentication successful.", authenticated_account

    except InvalidSignature:
        failed_attempts, lock_seconds = record_failed_attempt(username)
        record_login_failure(
            locals().get("user_id"),
            "Authentication challenge verification failed"
        )

        if lock_seconds > 0:
            return False, "Too many failed attempts. This account is temporarily locked for 15 minutes.", None

        return (
            False,
            f"Invalid username or passphrase. Attempts remaining: {MAX_FAILED_ATTEMPTS - failed_attempts}.",
            None
        )

    except (ValueError, TypeError, OSError, KeyError):
        failed_attempts, lock_seconds = record_failed_attempt(username)
        record_login_failure(
            locals().get("user_id"),
            "Invalid credentials or account key"
        )

        if lock_seconds > 0:
            return False, "Too many failed attempts. This account is temporarily locked for 15 minutes.", None

        return (
            False,
            f"Invalid username or passphrase. Attempts remaining: {MAX_FAILED_ATTEMPTS - failed_attempts}.",
            None
        )

    except Exception:
        record_login_failure(
            locals().get("user_id"),
            "Unexpected authentication error"
        )
        return False, "Authentication could not be completed.", None
