
import tkinter as tk
from tkinter import messagebox
import hashlib

from cryptography.hazmat.primitives import serialization

from encryption.rsa import load_public_key


class KeyManagementFrame(tk.Frame):

    def __init__(self, parent, account, on_back):
        super().__init__(parent, bg="#101827")

        self.account = account
        self.on_back = on_back

        self.build_interface()
        self.load_key_information()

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
            text="< Back to Dashboard",
            command=self.on_back,
            bg="#263B56",
            fg="white",
            relief="flat",
            cursor="hand2"
        ).pack(side="left")

        tk.Label(
            header,
            text="RSA KEY MANAGEMENT",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="#172337"
        ).pack(side="right")

        content = tk.Frame(
            self,
            bg="#101827",
            padx=35,
            pady=30
        )
        content.pack(fill="both", expand=True)

        tk.Label(
            content,
            text="Your Public Key",
            font=("Arial", 25, "bold"),
            fg="white",
            bg="#101827"
        ).pack(anchor="w")

        tk.Label(
            content,
            text="View the public-key details associated with your account.",
            font=("Arial", 11),
            fg="#AAB8CC",
            bg="#101827"
        ).pack(anchor="w", pady=(5, 20))

        self.info_frame = tk.Frame(
            content,
            bg="#1B293B",
            padx=20,
            pady=20
        )
        self.info_frame.pack(fill="x")

        self.key_status = self.add_info("Key Status", "Checking...")
        self.key_size = self.add_info("Key Size", "Checking...")
        self.algorithm = self.add_info("Algorithm", "Checking...")
        self.fingerprint = self.add_info(
            "SHA-256 Fingerprint",
            "Checking..."
        )

        tk.Label(
            content,
            text="Public Key (PEM)",
            font=("Arial", 13, "bold"),
            fg="white",
            bg="#101827"
        ).pack(anchor="w", pady=(25, 10))

        self.public_key_text = tk.Text(
            content,
            height=10,
            bg="#1B293B",
            fg="#93C5FD",
            insertbackground="white",
            font=("Courier New", 9),
            relief="flat",
            wrap="none"
        )
        self.public_key_text.pack(fill="both", expand=True)
        self.public_key_text.config(state="disabled")

        tk.Label(
            content,
            text="Your private key is protected and is never displayed here.",
            font=("Arial", 9),
            fg="#34D399",
            bg="#101827"
        ).pack(anchor="w", pady=(10, 0))

    def add_info(self, label, value):

        row = tk.Frame(
            self.info_frame,
            bg="#1B293B"
        )
        row.pack(fill="x", pady=5)

        tk.Label(
            row,
            text=label,
            font=("Arial", 10, "bold"),
            fg="#AAB8CC",
            bg="#1B293B",
            width=22,
            anchor="w"
        ).pack(side="left")

        value_label = tk.Label(
            row,
            text=value,
            font=("Arial", 10),
            fg="white",
            bg="#1B293B",
            anchor="w",
            justify="left",
            wraplength=650
        )
        value_label.pack(side="left", fill="x", expand=True)

        return value_label

    def load_key_information(self):

        try:

            public_key = load_public_key(
                self.account["user_id"]
            )

            public_key_data = public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )

            public_key_der = public_key.public_bytes(
                encoding=serialization.Encoding.DER,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )

            fingerprint = hashlib.sha256(
                public_key_der
            ).hexdigest().upper()

            formatted_fingerprint = ":".join(
                fingerprint[index:index + 4]
                for index in range(0, len(fingerprint), 4)
            )

            self.key_status.config(
                text="Available and valid",
                fg="#34D399"
            )

            self.key_size.config(
                text=f"{public_key.key_size} bits"
            )

            self.algorithm.config(text="RSA")

            self.fingerprint.config(
                text=formatted_fingerprint
            )

            self.public_key_text.config(state="normal")
            self.public_key_text.delete("1.0", tk.END)
            self.public_key_text.insert(
                tk.END,
                public_key_data.decode("utf-8")
            )
            self.public_key_text.config(state="disabled")

        except (OSError, ValueError, TypeError, KeyError):

            self.key_status.config(
                text="Unavailable or invalid",
                fg="#F87171"
            )

            messagebox.showerror(
                "Key Loading Error",
                "Unable to load your public key. "
                "The key may be missing, invalid, or inaccessible."
            )

        except Exception:

            self.key_status.config(
                text="Unable to verify",
                fg="#F87171"
            )

            messagebox.showerror(
                "Key Loading Error",
                "An unexpected error occurred while loading your public key."
            )
