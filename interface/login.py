
import tkinter as tk
from tkinter import messagebox

from authentication.login import authenticate_user


class LoginFrame(tk.Frame):

    def __init__(self, parent, on_register, on_login):
        super().__init__(parent, bg="#101827")

        self.on_register = on_register
        self.on_login = on_login

        self.username = tk.StringVar()
        self.passphrase = tk.StringVar()

        self.build_interface()

    def build_interface(self):

        card = tk.Frame(
            self,
            bg="#1B293B",
            padx=45,
            pady=40
        )

        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            card,
            text="ERSA",
            font=("Arial", 30, "bold"),
            fg="#60A5FA",
            bg="#1B293B"
        ).pack()

        tk.Label(
            card,
            text="ENHANCED RSA SECURE MESSAGING SYSTEM",
            font=("Arial", 9),
            fg="#AAB8CC",
            bg="#1B293B"
        ).pack(pady=(0, 30))

        tk.Label(
            card,
            text="Welcome back",
            font=("Arial", 21, "bold"),
            fg="white",
            bg="#1B293B"
        ).pack(anchor="w")

        tk.Label(
            card,
            text="Sign in to access your secure account.",
            font=("Arial", 10),
            fg="#AAB8CC",
            bg="#1B293B"
        ).pack(anchor="w", pady=(5, 20))

        tk.Label(
            card,
            text="Username",
            fg="white",
            bg="#1B293B"
        ).pack(anchor="w")

        self.username_entry = tk.Entry(
            card,
            textvariable=self.username,
            font=("Arial", 12),
            width=35
        )

        self.username_entry.pack(
            pady=(5, 15),
            ipady=7
        )

        tk.Label(
            card,
            text="Private-key passphrase",
            fg="white",
            bg="#1B293B"
        ).pack(anchor="w")

        self.passphrase_entry = tk.Entry(
            card,
            textvariable=self.passphrase,
            show="*",
            font=("Arial", 12),
            width=35
        )

        self.passphrase_entry.pack(
            pady=(5, 20),
            ipady=7
        )

        self.login_button = tk.Button(
            card,
            text="LOGIN",
            command=self.login_clicked,
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            cursor="hand2"
        )

        self.login_button.pack(
            fill="x",
            ipady=8
        )

        tk.Button(
            card,
            text="Create a new account",
            command=self.on_register,
            bg="#1B293B",
            fg="#60A5FA",
            activebackground="#1B293B",
            activeforeground="white",
            relief="flat",
            cursor="hand2"
        ).pack(pady=(15, 0))

        self.username_entry.focus_set()

    def login_clicked(self):

        username = self.username.get().strip()
        passphrase = self.passphrase.get()

        if not username or not passphrase:

            messagebox.showwarning(
                "Missing Information",
                "Please enter your username and passphrase."
            )

            return

        self.login_button.config(
            state="disabled",
            text="AUTHENTICATING..."
        )

        self.update_idletasks()

        try:

            success, message, account = authenticate_user(
                username,
                passphrase
            )

            if success:

                self.passphrase.set("")

                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome, {account['username']}!"
                )

                self.on_login(account)

            else:

                self.passphrase.set("")

                messagebox.showerror(
                    "Login Failed",
                    message
                )

                self.passphrase_entry.focus_set()

        except Exception as error:

            messagebox.showerror(
                "Login Error",
                f"Unable to authenticate:\n{error}"
            )

        finally:

            if self.winfo_exists():
                self.login_button.config(
                    state="normal",
                    text="LOGIN"
                )
