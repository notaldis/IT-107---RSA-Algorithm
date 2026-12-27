import tempfile
from pathlib import Path

from authentication import lockout


def run_tests():
    original_file = lockout.ATTEMPTS_FILE

    try:
        with tempfile.TemporaryDirectory() as temporary_directory:
            lockout.ATTEMPTS_FILE = Path(temporary_directory) / "test_attempts.json"

            username = "lockout_test_user"
            test_time = 1000000

            locked, remaining = lockout.get_lockout_status(username, test_time)
            assert locked is False
            assert remaining == 0

            for attempt in range(1, 5):
                count, remaining = lockout.record_failed_attempt(
                    username,
                    test_time + attempt
                )
                assert count == attempt
                assert remaining == 0

            count, remaining = lockout.record_failed_attempt(
                username,
                test_time + 5
            )
            assert count == 5
            assert remaining == 900

            locked, remaining = lockout.get_lockout_status(
                username,
                test_time + 6
            )
            assert locked is True
            assert remaining > 0

            locked, remaining = lockout.get_lockout_status(
                username,
                test_time + 906
            )
            assert locked is False
            assert remaining == 0

            # The first failure after expiration must start at one.
            count, remaining = lockout.record_failed_attempt(
                username,
                test_time + 907
            )
            assert count == 1
            assert remaining == 0

            lockout.reset_login_attempts(username)

            locked, remaining = lockout.get_lockout_status(
                username,
                test_time + 907
            )
            assert locked is False
            assert remaining == 0

            print("PASS: Initial login state")
            print("PASS: First four failures")
            print("PASS: Fifth failure triggers lockout")
            print("PASS: Lockout status")
            print("PASS: Lockout expiration")
            print("PASS: Successful-login reset")

    finally:
        lockout.ATTEMPTS_FILE = original_file


if __name__ == "__main__":
    run_tests()
