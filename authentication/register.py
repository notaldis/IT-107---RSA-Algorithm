
import json
import os
import shutil
import tempfile
import uuid
from pathlib import Path

from encryption.rsa import generate_rsa_keys
from audit.activity_log import log_activity


PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]
DATABASE_DIRECTORY = PROJECT_DIRECTORY / "database"
DATABASE_FILE = DATABASE_DIRECTORY / "users.json"
KEYS_DIRECTORY = PROJECT_DIRECTORY / "keys" / "users"


def load_users():
    if not DATABASE_FILE.exists():
        return []

    with open(DATABASE_FILE, "r", encoding="utf-8") as file:
        users = json.load(file)

    if not isinstance(users, list):
        raise ValueError("The user database has an invalid format.")

    for user in users:
        if not isinstance(user, dict):
            raise ValueError("The user database contains an invalid account.")

        if not isinstance(user.get("username"), str):
            raise ValueError("An account has an invalid username.")

    return users


def save_users(users):
    if not isinstance(users, list):
        raise ValueError("Invalid user database data.")

    DATABASE_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
        mode=0o700
    )

    os.chmod(DATABASE_DIRECTORY, 0o700)

    file_descriptor = None
    temporary_path = None

    try:
        file_descriptor, temporary_name = tempfile.mkstemp(
            prefix=".users-",
            suffix=".tmp",
            dir=DATABASE_DIRECTORY
        )

        temporary_path = Path(temporary_name)

        os.fchmod(file_descriptor, 0o600)

        with os.fdopen(
            file_descriptor,
            "w",
            encoding="utf-8"
        ) as file:
            file_descriptor = None

            json.dump(
                users,
                file,
                indent=4
            )

            file.flush()
            os.fsync(file.fileno())

        os.replace(
            temporary_path,
            DATABASE_FILE
        )

    finally:
        if file_descriptor is not None:
            os.close(file_descriptor)

        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def register_user(username, passphrase):
    if not isinstance(username, str):
        return False, "Invalid username.", None

    if not isinstance(passphrase, str):
        return False, "Invalid passphrase.", None

    username = username.strip()

    if not username:
        return False, "Username cannot be empty.", None

    if len(passphrase) < 8:
        return False, "Passphrase must contain at least 8 characters.", None

    users = load_users()

    for user in users:
        if user["username"].casefold() == username.casefold():
            return False, "Username already exists.", None

    user_id = "USER-" + uuid.uuid4().hex[:8].upper()
    user_directory = KEYS_DIRECTORY / user_id

    if user_directory.exists() or user_directory.is_symlink():
        raise FileExistsError("Generated user ID already exists.")

    keys_generated = False
    account_saved = False

    try:
        generate_rsa_keys(user_id, passphrase)
        keys_generated = True

        account = {
            "user_id": user_id,
            "username": username,
            "public_key": f"keys/users/{user_id}/public_key.pem",
            "private_key": f"keys/users/{user_id}/private_key.pem",
            "status": "active"
        }

        users.append(account)

        save_users(users)
        account_saved = True

    except Exception:
        # Never remove keys after the account has been saved.
        if keys_generated and not account_saved:
            if user_directory.exists() and not user_directory.is_symlink():
                shutil.rmtree(user_directory)

        raise

    # Activity logging is separate from account creation.
    # A logging failure must not invalidate a successfully saved account.
    try:
        log_saved = log_activity(
            event="ACCOUNT_REGISTERED",
            user_id=user_id,
            status="SUCCESS"
        )
    except Exception:
        log_saved = False

    if not log_saved:
        return (
            True,
            "Registration successful, but the activity log could not be saved.",
            user_id
        )

    return True, "Registration successful!", user_id
