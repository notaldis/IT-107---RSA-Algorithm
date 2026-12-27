  
import json
import os

from datetime import datetime, timezone
from pathlib import Path


PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]

LOG_DIRECTORY = PROJECT_DIRECTORY / "logs"
ACTIVITY_LOG_FILE = LOG_DIRECTORY / "activity.jsonl"


ALLOWED_EVENTS = {
    "ACCOUNT_REGISTERED",
    "LOGIN_SUCCESS",
    "LOGIN_FAILED",
    "LOGIN_LOCKED",
    "MESSAGE_ENCRYPTED",
    "MESSAGE_DECRYPTED",
    "MESSAGE_DECRYPTION_FAILED",
    "SIGNATURE_VERIFIED",
    "SIGNATURE_VERIFICATION_FAILED",
    "LOGOUT"
}

ALLOWED_STATUSES = {
    "SUCCESS",
    "FAILED",
    "WARNING"
}

ALLOWED_DETAILS = {
    "msg_id",
    "recipient_user_id",
    "signature_status",
    "reason"
}


def log_activity(
    event,
    user_id=None,
    status="SUCCESS",
    details=None
):

    if event not in ALLOWED_EVENTS:
        return False

    if status not in ALLOWED_STATUSES:
        return False

    try:

        LOG_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True
        )

        safe_details = {}

        if isinstance(details, dict):

            for key, value in details.items():

                if key in ALLOWED_DETAILS and value is not None:

                    safe_details[key] = str(value)[:256]

        record = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "event": event,
            "user_id": user_id,
            "status": status,
            "details": safe_details
        }

        log_data = (
            json.dumps(record, ensure_ascii=False) + "\n"
        ).encode("utf-8")

        file_descriptor = os.open(
            ACTIVITY_LOG_FILE,
            os.O_WRONLY | os.O_CREAT | os.O_APPEND,
            0o600
        )

        try:

            os.write(
                file_descriptor,
                log_data
            )

        finally:

            os.close(file_descriptor)

        os.chmod(
            ACTIVITY_LOG_FILE,
            0o600
        )

        return True

    except (OSError, TypeError, ValueError):
        return False


def load_activity_logs(limit=100):

    if not ACTIVITY_LOG_FILE.exists():
        return True, "No activity logs found.", []

    if not isinstance(limit, int) or limit < 1:
        return False, "Invalid log limit.", []

    try:

        records = []

        with open(
            ACTIVITY_LOG_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            for line in file:

                if not line.strip():
                    continue

                try:

                    record = json.loads(line)

                    if isinstance(record, dict):
                        records.append(record)

                except json.JSONDecodeError:
                    continue

        records.reverse()

        records = records[:limit]

        return True, "Activity logs loaded successfully.", records

    except OSError:
        return False, "Unable to load activity logs.", []
