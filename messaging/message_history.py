
import json
from pathlib import Path


PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]

PLAINTEXT_FILE = (
    PROJECT_DIRECTORY
    / "messages"
    / "plaintext_messages.jsonl"
)


def load_message_history(account):

    if not account:
        return False, "You must be logged in to view message history.", []

    user_id = account.get("user_id")

    if not user_id:
        return False, "Invalid account information.", []

    if not PLAINTEXT_FILE.exists():
        return True, "No message history found.", []

    messages = []

    try:
        with open(PLAINTEXT_FILE, "r", encoding="utf-8") as file:

            for line in file:

                if not line.strip():
                    continue

                record = json.loads(line)

                sender_id = record.get("sender_user_id")
                recipient_id = record.get("recipient_user_id")

                # Only show messages belonging to this account.
                if (
                    sender_id == user_id
                    or recipient_id == user_id
                ):
                    messages.append({
                        "msg_id": record.get("msg_id", "Unknown"),
                        "sender_user_id": sender_id,
                        "sender_username": record.get(
                            "sender_username",
                            "Unknown"
                        ),
                        "recipient_user_id": recipient_id,
                        "message": record.get("message", ""),
                        "direction": (
                            "Sent"
                            if sender_id == user_id
                            else "Received"
                        )
                    })

        messages.reverse()

        return True, "Message history loaded successfully.", messages

    except (OSError, json.JSONDecodeError, TypeError):
        return False, "Unable to load message history.", []


def search_message(account, message_id):

    if not account:
        return False, "You must be logged in to search messages.", None

    if not message_id or not message_id.strip():
        return False, "Please enter a Message ID.", None

    success, result, messages = load_message_history(account)

    if not success:
        return False, result, None

    for message in messages:

        if message["msg_id"] == message_id.strip():
            return True, "Message found.", message

    return False, "Message ID was not found in your history.", None
