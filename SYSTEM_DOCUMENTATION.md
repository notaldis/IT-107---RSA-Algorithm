# ERSA System Documentation

## 1. Overview

ERSA (Enhanced RSA Secure Messaging System) is a Python/Tkinter desktop application that demonstrates user authentication, RSA key management, hybrid encryption, digital signatures, message history, and activity logging.

It is designed for desktop use on Windows and Linux. The system stores account, key, message, and audit data in local files. It does not use a remote database or network messaging service.

## 2. Technology stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Tkinter / ttk | Desktop graphical interface |
| `cryptography` | Cryptographic primitives |
| RSA | Key wrapping, signatures, challenge-response authentication |
| AES-256-GCM | Authenticated message encryption |
| JSON | User and login-attempt records |
| JSON Lines (JSONL) | Message and activity archives |

Pinned Python dependencies:

```text
cffi==2.1.1
cryptography==51.0.1
pycparser==3.12
```

## 3. Project modules

| Directory | Responsibility |
|---|---|
| `interface/` | Login, registration, dashboard, key, messaging, history, and log screens |
| `authentication/` | Account registration, challenge-response login, and lockout |
| `encryption/` | RSA key operations, AES-GCM, and digital signatures |
| `messaging/` | Message encryption, decryption, archive handling, and history |
| `audit/` | Activity log writing and reading |
| `database/` | Registered users and login-attempt records |
| `keys/users/` | Per-account public and private key files |
| `messages/` | Plaintext and encrypted message archives |
| `logs/` | Activity log archive |

## 4. Registration and account storage

Registration validates the username and passphrase. The registration logic requires a passphrase of at least eight characters and prevents duplicate usernames (case-insensitive comparison).

For a new account, ERSA:

1. Generates a UserID in the `USER-XXXXXXXX` format.
2. Generates an RSA key pair.
3. Saves the public key in PEM format.
4. Saves the private key in encrypted PEM format protected by the supplied passphrase.
5. Adds the account's UserID, username, key paths, and active status to `database/users.json`.
6. Attempts to record the registration event.

Existing accounts must retain their original key pair. Re-generating keys for an existing UserID would break access to data encrypted for the original key.

## 5. Authentication

ERSA uses RSA challenge-response authentication:

1. The user enters a username and private-key passphrase.
2. The application locates the matching account and checks its active status.
3. The encrypted private key is loaded using the supplied passphrase.
4. A random 32-byte challenge is generated.
5. The private key signs the challenge using RSA-PSS with SHA-256.
6. The public key verifies the signature.
7. Login succeeds only if the verification succeeds.

The login module also applies a temporary lockout policy:

- Maximum failed attempts: 5.
- Lockout duration: 15 minutes.
- A successful login resets the failed-attempt state.
- Login-attempt data is stored in `database/login_attempts.json`.
- The lockout implementation hashes username identifiers in its stored records.

## 6. RSA key management

RSA key pairs use a minimum key size of 2048 bits.

- Public keys are stored as PEM files and can be shared with senders.
- Private keys are stored as encrypted PEM files and require the user's passphrase to load.
- User key files are stored under `keys/users/<USER_ID>/`.

The key-management interface displays public-key information. Private-key contents should never be displayed or shared.

### Platform-specific file protection

On Linux, the application applies Unix-style permission modes in relevant file-handling paths.

On Windows, the file system uses NTFS access-control lists (ACLs). Python calls that pass Unix-style mode values (for example, `0o600`) do **not** provide the same access-control guarantee as Linux owner-only permissions. Windows users should store ERSA in a folder protected by their Windows account and review NTFS permissions. Do not describe the Windows protection as equivalent to Linux `chmod 600`.

## 7. Hybrid message encryption

ERSA uses symmetric encryption for message content and public-key encryption to protect the symmetric key.

### AES-256-GCM

- A random 256-bit AES key is generated for each message.
- A 12-byte nonce is used.
- AES-GCM encrypts the message and authenticates the ciphertext and associated data.

### RSA-OAEP-SHA256

- The AES key is encrypted with the recipient's RSA public key.
- OAEP uses SHA-256.

### Encryption flow

1. Validate sender and recipient accounts.
2. Load the recipient's public key.
3. Load the sender's private key using the supplied passphrase.
4. Create a unique MsgID.
5. Construct the message data to be signed.
6. Generate an RSA-PSS/SHA-256 signature.
7. Encrypt the plaintext with AES-256-GCM.
8. Encrypt the AES key with RSA-OAEP/SHA-256.
9. Store the plaintext and encrypted records in their local archives.
10. Record the encryption activity when possible.

The paired archive-writing implementation uses platform-specific file locking: `fcntl` locking on Linux and `msvcrt` byte-range locking on Windows. The Windows implementation was exercised with isolated storage, rollback, and concurrent-write tests during compatibility work. Platform file-system behavior can still differ, and the implementation should not be represented as providing crash-atomic storage under every failure condition.

## 8. Digital signatures

ERSA uses RSA-PSS with SHA-256.

The signed message data includes the message identifier, sender UserID, recipient UserID, and original message. The sender's private key creates the signature. During decryption, the sender's public key verifies it.

A failed signature verification means the signed data did not verify; the message must not be treated as authentic. Older unsigned records do not provide the same sender-authenticity assurance.

## 9. Decryption

The recipient must be authenticated and provide the correct private-key passphrase.

The decryption logic:

1. Reads the record using the selected input method (MsgID, file, or pasted record).
2. Validates required fields and supported algorithms.
3. Confirms the recipient matches the authenticated account.
4. Loads the recipient's private key.
5. Recovers the AES key using RSA-OAEP.
6. Decrypts and authenticates the ciphertext using AES-GCM.
7. Verifies the sender's signature when one is present.
8. Records the outcome in the activity log.

## 10. Local data files

| Path | Purpose |
|---|---|
| `database/users.json` | Registered account metadata and key paths |
| `database/login_attempts.json` | Failed-login and lockout state |
| `keys/users/<USER_ID>/public_key.pem` | Account public key |
| `keys/users/<USER_ID>/private_key.pem` | Passphrase-protected private key |
| `messages/plaintext_messages.jsonl` | Original plaintext message records |
| `messages/encrypted_messages.jsonl` | Encrypted message records |
| `logs/activity.jsonl` | Activity records |

Message records use a MsgID to associate the corresponding plaintext and encrypted entries. The history screen filters records using the authenticated account's UserID.

## 11. Activity logging

The audit module accepts a defined set of event names and statuses, filters detail fields, and writes records containing a UTC timestamp, event, UserID, status, and permitted details.

Events include account registration, login success/failure/lockout, message encryption/decryption, signature verification, and logout. Activity logging is best-effort: a logging failure should not incorrectly report a successfully persisted message or account operation as failed.

## 12. Cross-platform behavior

ERSA's GUI and core application are Python-based and run on Windows and Linux when Python, Tkinter, and the pinned dependencies are installed.

Platform-specific differences include:

- **Locking:** Linux uses `fcntl`; Windows uses `msvcrt` byte-range locking for paired message archive writes.
- **Permissions:** Linux supports Unix permission bits; Windows relies on NTFS ACLs.
- **Setup:** Windows uses the Python launcher / PowerShell activation commands; Linux uses the distribution's Python and Tkinter packages.

The project does not require Kali Linux or WSL for native Windows use.

## 13. Security limitations and operational boundaries

1. The plaintext archive is readable at rest and is not encrypted by ERSA.
2. ERSA is local-file based; it does not provide network transport, remote delivery, or a server-side messaging service.
3. File permissions and account separation cannot protect data from every user with sufficient operating-system privileges.
4. Windows ACL configuration is the administrator/user's responsibility.
5. Key recovery, revocation, and secure key migration need further design.
6. Paired archive rollback handles tested write failures, but it is not a guarantee against every crash or power-loss scenario.
7. Passing regression tests does not establish that the application is vulnerability-free or production-certified.

## 14. Conclusion

ERSA demonstrates how RSA, AES-GCM, digital signatures, and challenge-response authentication can be combined in a cross-platform desktop application. It is intended for academic demonstration and learning.
