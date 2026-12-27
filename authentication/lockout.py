import hashlib
import json
import os
import tempfile

from pathlib import Path
import time


PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]
ATTEMPTS_FILE = PROJECT_DIRECTORY / "database" / "login_attempts.json"

MAX_FAILED_ATTEMPTS = 5
LOCKOUT_SECONDS = 15 * 60


def _username_key(username):
    normalized = username.strip().casefold()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _load_attempts():
    if not ATTEMPTS_FILE.exists():
        return {}

    with open(ATTEMPTS_FILE, "r", encoding="utf-8") as file:
        attempts = json.load(file)

    if not isinstance(attempts, dict):
        raise ValueError("Invalid login-attempt database.")

    return attempts


def _save_attempts(attempts):
    ATTEMPTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
        mode=0o700
    )
    os.chmod(ATTEMPTS_FILE.parent, 0o700)

    descriptor = None
    temporary_path = None

    try:
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=".login-attempts-",
            suffix=".tmp",
            dir=ATTEMPTS_FILE.parent
        )

        temporary_path = Path(temporary_name)
        os.fchmod(descriptor, 0o600)

        with os.fdopen(descriptor, "w", encoding="utf-8") as file:
            descriptor = None
            json.dump(attempts, file, indent=4)
            file.flush()
            os.fsync(file.fileno())

        os.replace(temporary_path, ATTEMPTS_FILE)
        os.chmod(ATTEMPTS_FILE, 0o600)

    finally:
        if descriptor is not None:
            os.close(descriptor)

        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def get_lockout_status(username, now=None):
    if not isinstance(username, str) or not username.strip():
        return False, 0

    current_time = time.time() if now is None else now
    attempts = _load_attempts()
    key = _username_key(username)

    record = attempts.get(key)

    if not isinstance(record, dict):
        return False, 0

    locked_until = record.get("locked_until", 0)

    if not isinstance(locked_until, (int, float)):
        raise ValueError("Invalid lockout timestamp.")

    remaining = max(0, int(locked_until - current_time + 0.999))

    if remaining > 0:
        return True, remaining

    return False, 0


def record_failed_attempt(username, now=None):
    if not isinstance(username, str) or not username.strip():
        raise ValueError("A valid username is required.")

    current_time = time.time() if now is None else now
    attempts = _load_attempts()
    key = _username_key(username)

    record = attempts.get(key, {
        "failed_attempts": 0,
        "locked_until": 0,
        "last_attempt": current_time
    })

    if not isinstance(record, dict):
        record = {
            "failed_attempts": 0,
            "locked_until": 0,
            "last_attempt": current_time
        }

    locked_until = record.get("locked_until", 0)

    if isinstance(locked_until, (int, float)) and locked_until > current_time:
        remaining = int(locked_until - current_time + 0.999)
        return MAX_FAILED_ATTEMPTS, remaining

    # Start a fresh attempt counter after an expired lockout.
    if isinstance(locked_until, (int, float)) and locked_until > 0:
        record["failed_attempts"] = 0
        record["locked_until"] = 0

    failed_attempts = record.get("failed_attempts", 0)

    if not isinstance(failed_attempts, int) or failed_attempts < 0:
        failed_attempts = 0

    failed_attempts += 1

    if failed_attempts >= MAX_FAILED_ATTEMPTS:
        locked_until = current_time + LOCKOUT_SECONDS
        failed_attempts = MAX_FAILED_ATTEMPTS
    else:
        locked_until = 0

    attempts[key] = {
        "failed_attempts": failed_attempts,
        "locked_until": locked_until,
        "last_attempt": current_time
    }

    # Remove old, expired records to prevent unlimited growth.
    one_day_ago = current_time - 86400

    attempts = {
        saved_key: saved_record
        for saved_key, saved_record in attempts.items()
        if isinstance(saved_record, dict)
        and (
            saved_record.get("locked_until", 0) > current_time
            or saved_record.get("last_attempt", current_time) >= one_day_ago
        )
    }

    _save_attempts(attempts)

    remaining = max(0, int(locked_until - current_time + 0.999))
    return failed_attempts, remaining


def reset_login_attempts(username):
    if not isinstance(username, str) or not username.strip():
        return

    attempts = _load_attempts()
    key = _username_key(username)

    if key in attempts:
        del attempts[key]
        _save_attempts(attempts)
