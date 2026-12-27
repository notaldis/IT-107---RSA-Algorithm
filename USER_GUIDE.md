# ERSA User Guide

This guide explains how to use the ERSA desktop application after installation. The same application workflow is used on Windows and Linux.

## 1. Start ERSA

Open PowerShell (Windows) or a terminal (Linux) in the ERSA project folder. Activate the virtual environment.

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
python -m interface.app
```

If activation is blocked in the current PowerShell window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m interface.app
```

**Linux:**

```bash
source .venv/bin/activate
python -m interface.app
```

The ERSA login screen should appear.

## 2. Register a new user

Register only if you do not already have an account in this ERSA installation.

1. On the login screen, choose the registration option.
2. Enter a username.
3. Enter a private-key passphrase that meets the displayed requirement. The registration module requires at least eight characters.
4. Confirm or submit the registration form as shown in the application.
5. Wait for the registration result.
6. Record the generated UserID and keep it available.
7. Remember the passphrase. It protects the encrypted private-key file and is needed for authentication and signing/decryption operations.

ERSA creates an RSA key pair for the new account and records the account in `database/users.json`. The private key is saved in encrypted PEM format.

**Important:** Do not register a second account to replace an existing account. Existing users must reuse their original account and matching key files.

## 3. Log in

1. Enter your registered username.
2. Enter the passphrase used when the account was registered.
3. Select **Login**.
4. If authentication succeeds, the dashboard appears.

Login proves possession of the matching private key through a random challenge signed by that key and verified with the public key.

Five consecutive failed attempts trigger a 15-minute temporary lockout. If login fails, carefully check the username and passphrase. Do not repeatedly guess.

## 4. Dashboard navigation

The dashboard provides access to:

- **RSA Key Management**
- **Encrypt Message**
- **Decrypt Message**
- **Message History**
- **Activity Logs**
- **Logout**

Use the Back / Dashboard controls shown in each screen to return to the dashboard.

## 5. RSA Key Management

Open **RSA Key Management** to review the account's public-key information. The interface displays public-key details such as the key fingerprint and key size.

- Share the public key with a person who needs to send an encrypted message to you.
- Keep the private-key file confidential.
- Never display, copy, upload, or share your private-key contents.
- Never share the private-key passphrase.
- Do not delete or regenerate keys belonging to an existing account.

A public key is intended to be shared. A private key must remain under the account owner's control.

## 6. Encrypt and send a message (local archive workflow)

1. Open **Encrypt Message**.
2. Select or enter the recipient's UserID as requested by the screen.
3. Enter the message text.
4. Provide your private-key passphrase when requested so ERSA can create the sender's digital signature.
5. Select the encrypt action.
6. Read the result and keep the generated **MsgID**.

ERSA creates a random AES-256 key for the message. AES-256-GCM encrypts the message. RSA-OAEP with SHA-256 encrypts the AES key using the recipient's public key. RSA-PSS with SHA-256 signs the message data using the sender's private key.

The application saves a plaintext record and a corresponding encrypted record in local JSON Lines archives. The MsgID links the records.

**Important:** ERSA is a local-file application. Creating an encrypted record does not transmit it to another computer. For this project workflow, the encrypted record must be made available to the intended recipient through a separate, secure, instructor-approved file-transfer method. Do not send the plaintext archive.

## 7. Decrypt a message

1. Open **Decrypt Message**.
2. Choose one of the input methods offered by the interface:
   - Search using a MsgID.
   - Select an encrypted message file.
   - Paste an encrypted JSON message record.
3. Enter your private-key passphrase when requested.
4. Start decryption.
5. Review the result and the digital-signature status.

Only the recipient's matching private key can recover the AES key encrypted for that recipient. ERSA also checks that the message is addressed to the authenticated account.

A valid signature means the signed message data verifies against the sender's public key. If signature verification fails, do not treat the message as authentic. Legacy unsigned records may be identified as unsigned and do not provide the same sender-authenticity assurance.

## 8. Message History

1. Open **Message History**.
2. Review the messages associated with your authenticated UserID.
3. Use the available direction filter to view sent, received, or all messages.
4. Search by MsgID when looking for a specific message.
5. Select a record to review its available details.

The history screen is a local view of records stored on this computer. It does not retrieve messages from another device or a remote server.

## 9. Activity Logs

1. Open **Activity Logs**.
2. Review the event list.
3. Use the search field or event filter to narrow the displayed records.
4. Select an event to view its available details.
5. Use Refresh to reload the records.

Logs may include account registration, successful or failed login, message encryption/decryption, signature verification, and logout events. Timestamps are recorded in UTC.

## 10. Log out and close ERSA

Select **Logout** to end the current authenticated application session and return to the login screen. Close the application window when finished.

## 11. Protect your data

- Keep your private-key passphrase confidential.
- Never share a private-key file.
- Keep your UserID and MsgID available, but remember that neither replaces the private key.
- Back up the account database and matching key directory securely.
- Protect message archives and activity logs because they may contain sensitive information.
- On Windows, use a protected Windows account and appropriate NTFS folder/file permissions.
- On Linux, protect the project and key directories using appropriate operating-system permissions.
- Do not edit JSON/JSONL records manually unless you understand the format and have a backup.

## 12. Important limitations

- Original plaintext messages are stored in `messages/plaintext_messages.jsonl` in readable form; they are **not encrypted at rest**.
- The application uses local files and does not provide network messaging or remote delivery.
- Windows NTFS ACLs are different from Linux permission bits. Unix-style `chmod` mode values do not establish equivalent Windows access controls.
- If the private key is lost or its passphrase is forgotten, ERSA does not currently provide a complete key-recovery service.
