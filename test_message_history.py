
import json

from messaging.message_history import (
    load_message_history,
    search_message
)


with open("database/users.json", "r", encoding="utf-8") as file:
    users = json.load(file)

account = next(
    user for user in users
    if user.get("status") == "active"
)

print("ERSA MESSAGE HISTORY TEST")
print("=========================")

success, result, messages = load_message_history(account)

print("\nHistory result:", result)

if success:

    print("Total messages:", len(messages))

    for message in messages:
        print("\nMsgID:", message["msg_id"])
        print("Direction:", message["direction"])
        print("Message:", message["message"])

    search_id = input("\nEnter a MsgID to search: ").strip()

    found, search_result, data = search_message(
        account,
        search_id
    )

    print("\nSearch result:", search_result)

    if found:
        print("TEST PASSED")
        print("Found MsgID:", data["msg_id"])
        print("Message:", data["message"])
    else:
        print("SEARCH NOT PASSED")

else:
    print("TEST FAILED:", result)
