
import json
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

from messaging.encrypt_message import encrypt_message


PROJECT_DIRECTORY = Path(__file__).resolve().parents[1]
DATABASE_FILE = PROJECT_DIRECTORY / "database" / "users.json"


class EncryptFrame(tk.Frame):

    def __init__(self, parent, account, on_back):

        super().__init__(parent, bg="#101827")

        self.account = account
        self.on_back = on_back
        self.recipients = {}

        self.build_interface()
        self.load_recipients()

    def build_interface(self):

        header = tk.Frame(
            self,
            bg="#172337",
            padx=25,
            pady=18
        )
        header.pack(fill="x")

        tk.Button(
            header,
            text="← Back to Dashboard",
            command=self.on_back,
            bg="#263B56",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).pack(side="left")

        tk.Label(
            header,
            text="ENCRYPT MESSAGE",
            font=("Arial", 17, "bold"),
            fg="white",
            bg="#172337"
        ).pack(side="right")

        content = tk.Frame(
            self,
            bg="#101827",
            padx=45,
            pady=25
        )
        content.pack(fill="both", expand=True)

        tk.Label(
            content,
            text="Compose Secure Message",
            font=("Arial", 25, "bold"),
            fg="white",
            bg="#101827"
        ).pack(anchor="w")

        tk.Label(
            content,
            text=(
                "Your message will be encrypted using AES-256-GCM "
                "and RSA-OAEP, then digitally signed using RSA-PSS."
            ),
            font=("Arial", 10),
            fg="#AAB8CC",
            bg="#101827",
            wraplength=750,
            justify="left"
        ).pack(anchor="w", pady=(5, 20))

        form = tk.Frame(
            content,
            bg="#1B293B",
            padx=25,
            pady=20
        )
        form.pack(fill="both", expand=True)

        tk.Label(
            form,
            text="SENDER",
            font=("Arial", 9, "bold"),
            fg="#60A5FA",
            bg="#1B293B"
        ).pack(anchor="w")

        tk.Label(
            form,
            text=f"{self.account['username']} ({self.account['user_id']})",
            font=("Arial", 11),
            fg="white",
            bg="#1B293B"
        ).pack(anchor="w", pady=(5, 15))

        tk.Label(
            form,
            text="RECIPIENT",
            font=("Arial", 9, "bold"),
            fg="#60A5FA",
            bg="#1B293B"
        ).pack(anchor="w")

        self.recipient_box = ttk.Combobox(
            form,
            state="readonly",
            font=("Arial", 11)
        )
        self.recipient_box.pack(
            fill="x",
            pady=(7, 15),
            ipady=5
        )

        tk.Label(
            form,
            text="MESSAGE",
            font=("Arial", 9, "bold"),
            fg="#60A5FA",
            bg="#1B293B"
        ).pack(anchor="w")

        self.message_text = tk.Text(
            form,
            height=7,
            font=("Arial", 11),
            bg="#101827",
            fg="white",
            insertbackground="white",
            relief="flat",
            wrap="word",
            padx=12,
            pady=12
        )
        self.message_text.pack(
            fill="both",
            expand=True,
            pady=(7, 15)
        )

        tk.Label(
            form,
            text="YOUR PRIVATE-KEY PASSPHRASE",
            font=("Arial", 9, "bold"),
            fg="#60A5FA",
            bg="#1B293B"
        ).pack(anchor="w")

        self.passphrase_entry = ttk.Entry(
            form,
            show="*",
            font=("Arial", 11)
        )
        self.passphrase_entry.pack(
            fill="x",
            pady=(7, 15),
            ipady=5
        )

        self.encrypt_button = tk.Button(
            form,
            text="SIGN, ENCRYPT AND SAVE MESSAGE",
            command=self.encrypt_current_message,
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2"
        )
        self.encrypt_button.pack(
            anchor="w",
            ipadx=15,
            ipady=10
        )

        self.status_label = tk.Label(
            form,
            text="Ready to sign and encrypt a message.",
            font=("Arial", 9),
            fg="#AAB8CC",
            bg="#1B293B"
        )
        self.status_label.pack(anchor="w", pady=(12, 0))

    def load_recipients(self):

        try:

            with open(DATABASE_FILE, "r", encoding="utf-8") as file:
                users = json.load(file)

            self.recipients = {}

            for user in users:

                if user.get("status") == "active":

                    label = (
                        f"{user['username']} "
                        f"({user['user_id']})"
                    )

                    self.recipients[label] = user["user_id"]

            recipient_labels = list(self.recipients.keys())

            self.recipient_box["values"] = recipient_labels

            if recipient_labels:
                self.recipient_box.current(0)

            else:
                self.status_label.config(
                    text="No active recipients were found.",
                    fg="#F87171"
                )

        except (OSError, ValueError, KeyError, TypeError):

            self.status_label.config(
                text="Could not load registered recipients.",
                fg="#F87171"
            )

        except Exception:

            self.status_label.config(
                text="An unexpected error occurred while loading recipients.",
                fg="#F87171"
            )

    def encrypt_current_message(self):

        selected_recipient = self.recipient_box.get()

        message = self.message_text.get(
            "1.0",
            "end-1c"
        )

        passphrase = self.passphrase_entry.get()

        if not selected_recipient:

            messagebox.showwarning(
                "Recipient Required",
                "Please select a recipient."
            )
            return

        recipient_user_id = self.recipients.get(
            selected_recipient
        )

        if not recipient_user_id:

            messagebox.showerror(
                "Invalid Recipient",
                "Please select a valid registered account."
            )
            return

        if not message.strip():

            messagebox.showwarning(
                "Message Required",
                "Please enter a message."
            )
            return

        if not passphrase:

            messagebox.showwarning(
                "Passphrase Required",
                "Enter your private-key passphrase to sign the message."
            )
            return

        self.encrypt_button.config(
            state="disabled",
            text="SIGNING AND ENCRYPTING..."
        )

        self.status_label.config(
            text="Signing and encrypting your message...",
            fg="#FBBF24"
        )

        self.update_idletasks()

        success = False
        result_message = "An unexpected encryption error occurred."
        message_id = None

        try:

            success, result_message, message_id = encrypt_message(
                self.account,
                recipient_user_id,
                message,
                passphrase
            )

        except Exception:

            success = False
            result_message = (
                "An unexpected error occurred while encrypting the message. "
                "Please try again."
            )

        finally:

            self.passphrase_entry.delete(0, "end")

            self.encrypt_button.config(
                state="normal",
                text="SIGN, ENCRYPT AND SAVE MESSAGE"
            )

        if success:

            self.status_label.config(
                text="Message signed and encrypted successfully!",
                fg="#34D399"
            )

            messagebox.showinfo(
                "Encryption Successful",
                f"{result_message}\n\n"
                f"Message ID:\n{message_id}\n\n"
                "Digital Signature: Generated"
            )

            self.message_text.delete("1.0", "end")

        else:

            self.status_label.config(
                text="Message signing or encryption failed.",
                fg="#F87171"
            )

            messagebox.showerror(
                "Encryption Failed",
                result_message
            )
