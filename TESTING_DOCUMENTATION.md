# ERSA Testing Documentation

## 1. Purpose and test scope

This document summarizes the regression, compatibility, storage, and graphical-interface checks reported during ERSA development through December 15, 2026.

The results below distinguish automated tests, isolated Windows compatibility tests, and manual graphical-interface checks. A passing test means the tested behavior worked under the recorded conditions; it is not proof that the entire application is free from security defects.

## 2. Recorded test results

| Test area | Recorded result | Scope / notes |
|---|---|---|
| Python module compilation | PASS | Application packages compiled without reported syntax errors on Windows |
| RSA key generation/loading | PASS | `test_rsa.py`; temporary test keys |
| RSA key-size validation | PASS | 2048-bit minimum check |
| Digital signatures | PASS | `test_signatures.py`; original message verifies and modified message fails |
| Authentication lockout | PASS | `test_authentication_lockout.py`; threshold, lockout, expiry, and reset |
| Activity logger | PASS | Isolated temporary-directory Windows test; no production log file used |
| Paired message storage | PASS | Isolated temporary storage on Windows |
| Write-failure rollback | PASS | Simulated failure during second archive write; both archives restored to original size |
| Concurrent archive writes | PASS | Isolated Windows test: 4 processes × 8 records; 32 matching records, valid JSONL, unique MsgIDs |
| GUI startup | PASS | ERSA login window opened on Windows |
| GUI navigation / workflow | PASS | Manual GUI checks reported during project testing; see platform note below |
| Linux regression/security checks | PASS | Earlier Kali/Linux development regression and isolated storage/security checks |

## 3. Windows setup and compilation

The Windows environment used a project-local virtual environment and the pinned dependencies from `requirements.txt`.

Compilation command:

```powershell
python -m compileall -q authentication encryption messaging audit interface
```

Result: PASS — no compilation errors were reported.

The Windows GUI was launched with:

```powershell
python -m interface.app
```

Result: PASS — the ERSA login window opened.

## 4. RSA regression test

Command:

```powershell
python test_rsa.py
```

Verified:
- Temporary RSA key generation.
- Private-key loading.
- Public-key loading.
- RSA key size validation.
- Temporary test-key cleanup.

Result: PASS.

## 5. Digital signature regression test

Command:

```powershell
python test_signatures.py
```

Verified:
- Signature generation.
- Verification of the original message.
- Rejection of a modified message.

Result: PASS.

## 6. Authentication lockout regression test

Command:

```powershell
python test_authentication_lockout.py
```

Verified:
- Initial login state.
- First four failed attempts.
- Fifth failed attempt triggers lockout.
- Lockout status.
- Lockout expiration.
- Successful-login reset.

Result: PASS.

## 7. Isolated Windows activity-log test

The Windows activity logger was tested using a temporary directory by redirecting the logger's paths for the duration of the test.

Verified:
- Login success event.
- Message encryption event.
- Failed login event.
- Invalid event rejection.
- Log loading.
- Sensitive private-key information is not included in the generated event details.

Result: PASS.

**Caution:** The standalone `test_activity_log.py` in the source tree may append to the project's configured activity log. Do not run it against an installation containing real activity history unless you have backed up the data or changed the test to use a temporary directory.

## 8. Isolated Windows paired-storage tests

The message archive writer was exercised against temporary archive files.

Verified:
- Plaintext and encrypted record pairing.
- Valid JSONL output.
- Simulated write failure during the second archive write.
- Rollback of both archives to their original sizes.
- Concurrent writes from four processes, eight records per process.
- 32 plaintext and 32 encrypted records.
- Matching and unique MsgIDs.

Result: PASS.

These tests validate the exercised scenarios only. They do not establish crash-atomic behavior under every possible operating-system failure, power loss, or storage-device fault.

## 9. GUI checks

The graphical application was launched using `python -m interface.app` on Windows. The login window appeared successfully.

Manual GUI workflows, including login, registration, dashboard navigation, key management, encryption, decryption, history, activity logs, and logout, were reported as working during project testing.

Platform note: the Windows login-window startup was directly confirmed during the Windows compatibility session. Do not interpret that startup check alone as a separate, independently observed Windows end-to-end registration and messaging test.

## 10. Linux / Kali regression checks

Earlier development checks on Kali/Linux included:
- RSA regression.
- Digital signature regression.
- Authentication lockout.
- Python module compilation.
- AES-GCM integrity checks.
- Wrong-recipient rejection.
- Malformed message-record handling.
- Paired archive storage and simulated write-failure rollback.
- Activity logging success/failure handling.
- Message archive MsgID consistency checks.
- Manual GUI workflow checks.

Result: PASS for the scenarios reported during development.

## 11. Tests that should be run carefully

Some included tests interact with local runtime records. Before running any test against a populated installation:

1. Close ERSA.
2. Back up `database/`, `keys/`, `messages/`, and `logs/`.
3. Confirm whether the test writes to or reads from the real project data.
4. Prefer temporary test directories and temporary accounts.
5. Never use a test that regenerates or overwrites an existing user's keys.

In particular:
- `test_activity_log.py` can write activity records to the configured log.
- `test_decryption.py` and `test_message_history.py` may read existing records and may require an existing account's private-key passphrase.
- Do not run destructive tests on the only copy of a user's data.

## 12. Overall assessment

The automated regression tests, isolated Windows storage and activity tests, compilation checks, and reported manual GUI checks passed for the scenarios described above.

This assessment is limited to those tests. It is not a full independent security audit, penetration test, cross-version compatibility certification, or guarantee that ERSA will work on every Windows hardware/software configuration.
