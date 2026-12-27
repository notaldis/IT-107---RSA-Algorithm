
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from messaging.decrypt_message import decrypt_message


class DecryptFrame(ttk.Frame):

    def __init__(self, parent, account, on_back):

        super().__init__(parent, padding=25)

        self.account = account
        self.on_back = on_back
        self.selected_file = tk.StringVar()

        self.build_interface()

    def build_interface(self):

        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 20))

        ttk.Button(
            header,
            text="← Back to Dashboard",
            command=self.on_back
        ).pack(side="left")

        ttk.Label(
            header,
            text="Decrypt Message",
            font=("Arial", 22, "bold")
        ).pack(side="left", padx=20)

        ttk.Label(
            self,
            text=(
                "Decrypt received messages and verify their "
                "RSA-PSS digital signatures."
            ),
            wraplength=700
        ).pack(anchor="w", pady=(0, 20))

        form = ttk.LabelFrame(
            self,
            text="Message Information",
            padding=15
        )
        form.pack(fill="x", pady=10)

        ttk.Label(
            form,
            text="Method 1: Retrieve using Message ID"
        ).pack(anchor="w")

        self.message_id_entry = ttk.Entry(form)
        self.message_id_entry.pack(
            fill="x",
            pady=(5, 15)
        )

        ttk.Label(
            form,
            text="Method 2: Select an encrypted JSON file"
        ).pack(anchor="w")

        file_frame = ttk.Frame(form)
        file_frame.pack(fill="x", pady=(5, 15))

        self.file_entry = ttk.Entry(
            file_frame,
            textvariable=self.selected_file,
            state="readonly"
        )
        self.file_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        ttk.Button(
            file_frame,
            text="Browse...",
            command=self.browse_encrypted_file
        ).pack(side="right", padx=(0, 5))

        ttk.Button(
            file_frame,
            text="Clear File",
            command=self.clear_encrypted_file
        ).pack(side="right", padx=(0, 5))

        ttk.Label(
            form,
            text="Method 3: Paste the encrypted JSON record"
        ).pack(anchor="w")

        self.record_text = tk.Text(
            form,
            height=7,
            wrap="word"
        )
        self.record_text.pack(
            fill="x",
            pady=(5, 15)
        )

        ttk.Label(
            form,
            text="Private Key Passphrase"
        ).pack(anchor="w")

        self.passphrase_entry = ttk.Entry(
            form,
            show="*"
        )
        self.passphrase_entry.pack(
            fill="x",
            pady=(5, 15)
        )

        self.decrypt_button = ttk.Button(
            form,
            text="Decrypt and Verify Signature",
            command=self.decrypt
        )
        self.decrypt_button.pack(anchor="e")

        result_frame = ttk.LabelFrame(
            self,
            text="Decryption and Verification Results",
            padding=15
        )
        result_frame.pack(
            fill="both",
            expand=True,
            pady=15
        )

        ttk.Label(
            result_frame,
            text="Digital Signature Status:"
        ).pack(anchor="w")

        self.signature_status = ttk.Label(
            result_frame,
            text="Not verified yet.",
            font=("Arial", 11, "bold")
        )
        self.signature_status.pack(
            anchor="w",
            pady=(5, 15)
        )

        ttk.Label(
            result_frame,
            text="Decrypted Message:"
        ).pack(anchor="w")

        self.result_text = tk.Text(
            result_frame,
            height=8,
            wrap="word",
            state="disabled"
        )
        self.result_text.pack(
            fill="both",
            expand=True,
            pady=(5, 0)
        )

    def browse_encrypted_file(self):

        file_path = filedialog.askopenfilename(
            title="Select Encrypted Message File",
            filetypes=[
                ("JSON files", "*.json"),
                ("JSON Lines files", "*.jsonl"),
                ("All files", "*.*")
            ]
        )

        if file_path:

            self.selected_file.set(file_path)

            self.record_text.delete("1.0", "end")

    def clear_encrypted_file(self):

        self.selected_file.set("")

    def clear_result(self):

        self.result_text.config(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.config(state="disabled")

    def decrypt(self):

        message_id = self.message_id_entry.get().strip()

        record_text = self.record_text.get(
            "1.0",
            "end"
        ).strip()

        record_file = self.selected_file.get().strip()
        passphrase = self.passphrase_entry.get()

        if not message_id and not record_text and not record_file:

            messagebox.showwarning(
                "Missing Information",
                "Enter a Message ID, select an encrypted file, "
                "or paste an encrypted record."
            )
            return

        if record_text and (message_id or record_file):

            messagebox.showwarning(
                "Conflicting Input Methods",
                "Pasted JSON must be used by itself. Clear the "
                "Message ID and selected file before using pasted JSON."
            )
            return

        if not passphrase:

            messagebox.showwarning(
                "Missing Passphrase",
                "Enter your private-key passphrase."
            )
            return

        self.decrypt_button.config(
            state="disabled",
            text="DECRYPTING..."
        )

        self.clear_result()

        self.signature_status.config(
            text="Checking signature...",
            foreground="#B45309"
        )

        self.update_idletasks()

        try:

            success, result, data = decrypt_message(
                self.account,
                passphrase,
                message_id=message_id or None,
                record_text=record_text or None,
                record_file=record_file or None
            )

            if success:

                self.result_text.config(state="normal")
                self.result_text.insert(
                    "1.0",
                    data["message"]
                )
                self.result_text.config(state="disabled")

                status = data["signature_status"]

                self.signature_status.config(
                    text=status,
                    foreground=(
                        "#15803D"
                        if status == "VALID - SIGNATURE VERIFIED"
                        else "#B45309"
                    )
                )

                messagebox.showinfo(
                    "Decryption Result",
                    f"Message decrypted successfully!\n\n"
                    f"Message ID: {data['msg_id']}\n\n"
                    f"Digital Signature: {status}"
                )

            else:

                self.signature_status.config(
                    text="VERIFICATION FAILED OR UNAVAILABLE",
                    foreground="#B91C1C"
                )

                messagebox.showerror(
                    "Decryption Failed",
                    result
                )

        except Exception:

            self.clear_result()

            self.signature_status.config(
                text="ERROR",
                foreground="#B91C1C"
            )

            messagebox.showerror(
                "Decryption Error",
                "An unexpected error occurred while decrypting the message. "
                "Please check the selected message and try again."
            )

        finally:

            self.passphrase_entry.delete(0, "end")

            self.decrypt_button.config(
                state="normal",
                text="Decrypt and Verify Signature"
            )
