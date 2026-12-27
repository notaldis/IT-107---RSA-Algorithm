import json
import getpass

from messaging.decrypt_message import decrypt_message


with open("database/users.json", "r", encoding="utf-8") as file:
    users = json.load(file)

account = next(
    user for user in users
    if user.get("status") == "active"
)

print("ERSA MESSAGE DECRYPTION TEST")
print("============================")

message_id = input("Enter the Phase 6 MsgID: ").strip()

passphrase = getpass.getpass(
    "Enter your private-key passphrase: "
)

success, result, data = decrypt_message(
    account,
    passphrase,
    message_id=message_id
)

print("\nResult:", result)

if success:
    print("\nTEST PASSED")
    print("MsgID:", data["msg_id"])
    print("Sender UserID:", data["sender_user_id"])
    print("Decrypted message:", data["message"])
else:
    print("\nTEST FAILED")
