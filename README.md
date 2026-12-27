# ERSA — Enhanced RSA Secure Messaging System

ERSA is a Python desktop application for demonstrating authenticated user access, RSA key management, hybrid message encryption, digital signatures, message history, and activity logging.

The graphical interface is built with **Tkinter**. Cryptographic functions use Python's **`cryptography`** package. ERSA is designed to run on Windows and Linux systems with a compatible Python installation and Tkinter support. Kali Linux is not required.

## Features

- User registration with a generated `USER-XXXXXXXX` identifier.
- RSA public/private key-pair generation.
- Passphrase-protected encrypted PEM private keys.
- RSA challenge-response login.
- Temporary login lockout after repeated failed attempts.
- Hybrid message encryption: AES-256-GCM with RSA-OAEP-SHA256 key protection.
- RSA-PSS/SHA-256 digital signatures.
- Message decryption and signature verification.
- Message history filtered to the authenticated account, with MsgID search.
- Activity log viewing.

## Technology

- Python 3
- Tkinter
- `cryptography`
- JSON and JSON Lines local-file storage
- RSA (minimum 2048-bit keys)
- AES-256-GCM
- RSA-OAEP with SHA-256
- RSA-PSS with SHA-256

## Project structure

```text
ERSA/
├── audit/                 # Activity logging
├── authentication/        # Registration, login, lockout
├── database/              # User and login-attempt data
├── encryption/            # RSA, AES, digital signatures
├── interface/             # Tkinter screens
├── keys/users/            # Per-user public/private key files
├── messaging/             # Message encryption, decryption, history
├── messages/              # Plaintext and encrypted JSONL archives
├── logs/                  # Activity JSONL archive
├── requirements.txt
├── README.md
├── USER_GUIDE.md
├── INSTALLATION_GUIDE.md
├── SYSTEM_DOCUMENTATION.md
└── TESTING_DOCUMENTATION.md
```

Runtime files in `database/`, `keys/`, `messages/`, and `logs/` are created or populated as the application is used. A clean distribution should not contain real user accounts, private keys, messages, or personal activity logs.

## Quick start — Windows

1. Install Python 3 from [python.org](https://www.python.org/downloads/). During installation, enable **Add Python to PATH**. Choose an installation that includes Tcl/Tk.
2. Extract the ERSA project ZIP.
3. Open PowerShell in the extracted `ERSA` folder.
4. Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation in the current terminal, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

5. Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

6. Launch ERSA:

```powershell
python -m interface.app
```

The login window should appear. See [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) for detailed setup and troubleshooting.

## Quick start — Linux / Kali Linux

Install Python, pip, virtual-environment support, and Tkinter using your distribution's package manager. On Debian/Kali-based systems:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip python3-tk
```

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m interface.app
```

## How to use ERSA

1. Register a new account or log in with an existing account.
2. Keep the generated UserID, private-key file, and passphrase safe.
3. Use **RSA Key Management** to view public-key information.
4. Use **Encrypt Message** to select a recipient and create an encrypted, signed message.
5. Keep the generated MsgID.
6. Use **Decrypt Message** to open a message addressed to your account.
7. Review **Message History** and **Activity Logs** as needed.
8. Select **Logout** when finished.

The complete walkthrough is in [USER_GUIDE.md](USER_GUIDE.md).

## Tests

The project includes test modules for RSA operations, signatures, authentication lockout, decryption, message history, and activity logging. See [TESTING_DOCUMENTATION.md](TESTING_DOCUMENTATION.md) for the test scope, recorded results, and important cautions before running tests against real local data.

## Important security and usage limitations

- **Plaintext at rest:** `messages/plaintext_messages.jsonl` stores original messages in readable form. It is not encrypted at rest.
- **Local-file application:** ERSA stores accounts, keys, messages, and logs on the same computer. It does not transmit messages over a network or provide remote delivery.
- **Windows file permissions:** Windows uses NTFS access-control lists (ACLs). Python's Unix-style mode values such as `0o600` do not provide the same private-file ACL guarantee as Linux permissions. Protect the Windows account and project folder using Windows security settings.
- **Backups:** Back up important data securely. A backup of a private key must be protected as carefully as the original.
- **Academic scope:** ERSA is an academic demonstration project, not a certified production messaging platform. Passing the included tests does not prove the absence of security vulnerabilities.

## Documentation

- [Installation Guide](INSTALLATION_GUIDE.md)
- [User Guide](USER_GUIDE.md)
- [System Documentation](SYSTEM_DOCUMENTATION.md)
- [Testing Documentation](TESTING_DOCUMENTATION.md)
