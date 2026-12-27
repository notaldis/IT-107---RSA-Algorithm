
import json

from audit.activity_log import (
    log_activity,
    load_activity_logs,
    ACTIVITY_LOG_FILE
)


print("Testing ERSA Activity Logging...")


# Test successful login event
login_result = log_activity(
    event="LOGIN_SUCCESS",
    user_id="TEST001",
    status="SUCCESS"
)

print("Login event:", login_result)


# Test message encryption event
encryption_result = log_activity(
    event="MESSAGE_ENCRYPTED",
    user_id="TEST001",
    status="SUCCESS",
    details={
        "msg_id": "MSG-TEST123456",
        "recipient_user_id": "TEST002"
    }
)

print("Encryption event:", encryption_result)


# Test failed login event
failed_login_result = log_activity(
    event="LOGIN_FAILED",
    user_id="TEST001",
    status="FAILED",
    details={
        "reason": "Invalid credentials"
    }
)

print("Failed login event:", failed_login_result)


# Test rejection of an invalid event
invalid_event_result = log_activity(
    event="PASSWORD_REVEALED",
    user_id="TEST001"
)

print("Invalid event rejected:", not invalid_event_result)


# Load activity logs
success, result, records = load_activity_logs()

print("Log loading:", success)
print("Loaded records:", len(records))


# Check sensitive data is not recorded
with open(
    ACTIVITY_LOG_FILE,
    "r",
    encoding="utf-8"
) as file:

    log_content = file.read()

if "private_key" not in log_content.lower():
    print("Sensitive key information check: PASSED")
else:
    print("Sensitive key information check: FAILED")


if (
    login_result
    and encryption_result
    and failed_login_result
    and not invalid_event_result
    and success
    and len(records) >= 3
    and "private_key" not in log_content.lower()
):
    print("\nACTIVITY LOG TEST PASSED!")
else:
    print("\nACTIVITY LOG TEST FAILED!")
