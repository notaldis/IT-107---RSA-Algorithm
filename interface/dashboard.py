
import tkinter as tk
from tkinter import ttk


class DashboardFrame(ttk.Frame):

    def __init__(
        self,
        parent,
        account,
        on_logout,
        on_open_keys,
        on_encrypt_message,
        on_decrypt_message,
        on_message_history,
        on_activity_logs
    ):
        super().__init__(parent, padding=20)

        self.parent = parent
        self.account = account

        self.on_logout = on_logout
        self.on_open_keys = on_open_keys
        self.on_encrypt_message = on_encrypt_message
        self.on_decrypt_message = on_decrypt_message
        self.on_message_history = on_message_history
        self.on_activity_logs = on_activity_logs

        self.build_interface_dashboard()

    def build_interface_dashboard(self):
        for widget in self.winfo_children():
            widget.destroy()

        self.columnconfigure(0, weight=1)

        # Header
        header_frame = ttk.Frame(self)
        header_frame.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 20)
        )

        ttk.Label(
            header_frame,
            text="ERSA Dashboard",
            font=("Arial", 22, "bold")
        ).pack(anchor="w")

        ttk.Label(
            header_frame,
            text=f"Welcome, {self.account.get('username', 'User')}!",
            font=("Arial", 11)
        ).pack(anchor="w", pady=(5, 0))

        ttk.Label(
            header_frame,
            text=f"User ID: {self.account.get('user_id', 'N/A')}",
            font=("Arial", 9)
        ).pack(anchor="w", pady=(3, 0))

        ttk.Separator(
            self,
            orient="horizontal"
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            pady=10
        )

        # Navigation section
        ttk.Label(
            self,
            text="System Features",
            font=("Arial", 14, "bold")
        ).grid(
            row=2,
            column=0,
            sticky="w",
            pady=(10, 15)
        )

        navigation_frame = ttk.Frame(self)
        navigation_frame.grid(
            row=3,
            column=0,
            sticky="nsew"
        )

        navigation_frame.columnconfigure(0, weight=1)

        navigation_buttons = [
            ("RSA Key Management", self.on_open_keys),
            ("Encrypt Message", self.on_encrypt_message),
            ("Decrypt Message", self.on_decrypt_message),
            ("Message History", self.on_message_history),
            ("Activity Logs", self.on_activity_logs)
        ]

        for row_number, (button_text, callback) in enumerate(
            navigation_buttons
        ):
            button = ttk.Button(
                navigation_frame,
                text=button_text,
                command=callback
            )

            button.grid(
                row=row_number,
                column=0,
                sticky="ew",
                pady=5,
                ipady=8
            )

        # Logout section
        ttk.Separator(
            self,
            orient="horizontal"
        ).grid(
            row=4,
            column=0,
            sticky="ew",
            pady=(25, 15)
        )

        ttk.Button(
            self,
            text="Logout",
            command=self.on_logout
        ).grid(
            row=5,
            column=0,
            sticky="e",
            pady=5
        )

