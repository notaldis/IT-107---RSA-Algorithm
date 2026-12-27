
import tkinter as tk
from tkinter import messagebox

from authentication.register import register_user


class RegisterFrame(tk.Frame):

    def __init__(self, parent, on_back):
        super().__init__(parent, bg="#101827")

        self.on_back = on_back

        self.username = tk.StringVar()
        self.passphrase = tk.StringVar()
        self.confirm_passphrase = tk.StringVar()

        self.build_interface()

    def build_interface(self):

        card = tk.Frame(
            self,
            bg="#1B293B",
            padx=45,
            pady=35
        )

        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            card,
            text="CREATE ACCOUNT",
            font=("Arial", 23, "bold"),
            fg="#60A5FA",
            bg="#1B293B"
        ).pack(pady=(0, 25))

        self.add_field(card, "Username", self.username)

        self.add_field(
            card,
            "Private-key passphrase",
            self.passphrase,
            True
        )

        self.add_field(
            card,
            "Confirm passphrase",
            self.confirm_passphrase,
            True
        )

        tk.Label(
            card,
            text="Minimum 8 characters for your passphrase.",
            font=("Arial", 9),
            fg="#AAB8CC",
            bg="#1B293B"
        ).pack(anchor="w", pady=(10, 5))

        self.register_button = tk.Button(
            card,
            text="REGISTER",
            command=self.register_clicked,
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            cursor="hand2"
        )

        self.register_button.pack(
            fill="x",
            pady=(15, 10),
            ipady=8
        )

        tk.Button(
            card,
            text="Back to Login",
            command=self.on_back,
            bg="#1B293B",
            fg="#60A5FA",
            relief="flat",
            cursor="hand2"
        ).pack()

    def add_field(self, parent, label, variable, hidden=False):

        tk.Label(
            parent,
            text=label,
            fg="white",
            bg="#1B293B"
        ).pack(anchor="w", pady=(8, 3))

        tk.Entry(
            parent,
            textvariable=variable,
            show="*" if hidden else "",
            font=("Arial", 12),
            width=35
        ).pack(ipady=7)

    def register_clicked(self):

        username = self.username.get().strip()
        passphrase = self.passphrase.get()
        confirmation = self.confirm_passphrase.get()

        if not username or not passphrase or not confirmation:

            messagebox.showwarning(
                "Missing Information",
                "Please complete all fields."
            )
            return

        if len(passphrase) < 8:

            messagebox.showwarning(
                "Invalid Passphrase",
                "Your passphrase must contain at least 8 characters."
            )
            return

        if passphrase != confirmation:

            messagebox.showerror(
                "Passphrase Mismatch",
                "The passphrases do not match."
            )
            return

        self.register_button.config(
            state="disabled",
            text="GENERATING RSA KEYS..."
        )

        self.update_idletasks()

        try:

            success, message, user_id = register_user(
                username,
                passphrase
            )

            if success:

                messagebox.showinfo(
                    "Registration Successful",
                    f"{message}\n\n"
                    f"Username: {username}\n"
                    f"UserID: {user_id}\n\n"
                    "Your RSA key pair has been generated.\n"
                    "Keep your passphrase secure."
                )

                self.username.set("")
                self.passphrase.set("")
                self.confirm_passphrase.set("")

                self.on_back()

            else:

                messagebox.showwarning(
                    "Registration Failed",
                    message
                )

        except Exception as error:

            messagebox.showerror(
                "Registration Error",
                f"Unable to create account:\n{error}"
            )

        finally:

            if self.winfo_exists():
                self.register_button.config(
                    state="normal",
                    text="REGISTER"
                )
