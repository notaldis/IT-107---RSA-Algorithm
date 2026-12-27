# ERSA Installation Guide

This guide explains how to install and run ERSA on an ordinary Windows computer or a Linux computer. Kali Linux and WSL are not required.

## 1. Requirements

- Windows 10/11 or a compatible desktop Linux distribution.
- A compatible Python 3 installation.
- Tkinter support (normally available with the standard Windows Python installer; on Linux it may be a separate package).
- Internet access during dependency installation.
- The ERSA project folder.

The project pins these Python dependencies in `requirements.txt`:

```text
cffi==2.1.1
cryptography==51.0.1
pycparser==3.12
```

Use a supported Python version compatible with the pinned `cryptography` package. If installation fails on a newer or older Python release, install a compatible current Python 3 release and recreate the virtual environment.

## 2. Windows installation

### Step 1 — Install Python

1. Visit [https://www.python.org/downloads/](https://www.python.org/downloads/).
2. Download a current Python 3 Windows installer compatible with the pinned dependencies.
3. Run the installer.
4. Enable **Add Python to PATH**.
5. Keep the Tcl/Tk and IDLE feature selected so Tkinter is installed.
6. Finish the installation.

Open PowerShell and verify:

```powershell
py --version
py -m tkinter
```

The first command should display the installed Python version. The second should open a small Tkinter test window. Close that window after checking it.

If `py` is not recognized, rerun the Python installer and enable the Python launcher / PATH options, or use the full path to `python.exe`.

### Step 2 — Extract ERSA

1. Extract `ERSA.zip` to a folder you can access, for example:

```text
C:\Users\YourUser\Downloads\ERSA
```

2. Open that folder in File Explorer.
3. In the folder address bar, type `powershell` and press Enter, or open PowerShell and change to the folder:

```powershell
Set-Location "C:\Users\YourUser\Downloads\ERSA"
```

Replace the example path with the actual extraction location.

### Step 3 — Create a virtual environment

Run:

```powershell
py -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, allow it only for the current PowerShell process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

The prompt should show `(.venv)` when activation succeeds.

### Step 4 — Install dependencies

With `(.venv)` active, run:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Verify the cryptography package:

```powershell
python -c "import cryptography; print(cryptography.__version__)"
```

The pinned version is `51.0.1`.

Verify Tkinter:

```powershell
python -m tkinter
```

Close the test window.

### Step 5 — Launch ERSA

From the ERSA project root, with the virtual environment active:

```powershell
python -m interface.app
```

The ERSA login window should open. Keep the terminal open while using the application; error messages may appear there.

## 3. Windows VS Code setup (optional)

1. Open Visual Studio Code.
2. Select **File → Open Folder** and choose the extracted `ERSA` folder.
3. Open the Command Palette with `Ctrl+Shift+P`.
4. Search for **Python: Select Interpreter**.
5. Select:

```text
.venv\Scripts\python.exe
```

6. Open a new integrated terminal.
7. If necessary, activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

8. Run:

```powershell
python -m interface.app
```

## 4. Linux / Kali Linux installation

On Debian/Kali-based systems, install the required system packages:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip python3-tk
```

Change to the extracted project directory:

```bash
cd /path/to/ERSA
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies and launch:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m interface.app
```

## 5. First launch and account setup

A clean distribution may have no registered users. Select the registration option on the login screen and create an account. Registration generates a UserID and RSA key pair. Use a strong passphrase and keep it private.

If you are opening a folder that already contains your own account data, log in with that existing account. Do not delete or regenerate its key files.

## 6. Troubleshooting

### `py` or `python` is not recognized

Reinstall Python and enable the PATH option. Close and reopen PowerShell after installation. On Windows, try `py` if `python` is unavailable.

### PowerShell says script execution is disabled

Run the process-scoped command below, then activate the environment:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

This setting applies only to the current PowerShell process.

### `No module named tkinter`

On Windows, rerun the Python installer and ensure Tcl/Tk is selected. On Debian/Kali-based Linux, install:

```bash
sudo apt install python3-tk
```

### `No module named cryptography` or another dependency is missing

Confirm the virtual environment is active, then run:

```powershell
python -m pip install -r requirements.txt
```

Use `source .venv/bin/activate` instead of the PowerShell activation command on Linux.

### The application does not open

Check that the terminal is in the project root and that the environment is active:

```powershell
Get-Location
python --version
python -m pip show cryptography
```

Then try:

```powershell
python -m interface.app
```

### Login is rejected

Check the registered username and the passphrase used when the account's private key was created. Do not create a replacement account just to recover an existing account. Five consecutive failed attempts trigger a temporary 15-minute lockout.

### The application reports missing key files

The account database and matching `keys/users/<USER_ID>/` directory must be kept together. Restore the correct files from a secure backup. Do not generate a new key pair for an existing UserID.

## 7. Updating or moving the project

- Close ERSA before copying or backing up its files.
- Preserve the `database/`, `keys/`, `messages/`, and `logs/` directories when moving an existing installation.
- Never send private-key files or passphrases through chat or email.
- Do not copy a virtual environment between different computers; create a new one and reinstall requirements.
- On Windows, protect the project folder with appropriate NTFS permissions and a secured Windows user account.

## 8. Startup command

The standard launch command on both Windows and Linux is:

```text
python -m interface.app
```

Run it from the ERSA project root with the project's virtual environment activated.
