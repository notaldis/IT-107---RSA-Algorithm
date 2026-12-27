
import tkinter as tk
from tkinter import ttk

from interface.login import LoginFrame
from interface.register import RegisterFrame
from interface.dashboard import DashboardFrame
from interface.key_management import KeyManagementFrame
from interface.encrypt import EncryptFrame
from interface.decrypt import DecryptFrame
from interface.message_history import MessageHistoryFrame
from interface.activity_logs import ActivityLogsFrame


class ERSAApplication:

    def __init__(self, root):

        self.root = root
        self.current_account = None

        self.root.title(
            "ERSA - Enhanced RSA Secure Messaging System"
        )

        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.configure(bg="#101827")

        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.container = tk.Frame(
            self.root,
            bg="#101827"
        )

        self.container.pack(
            fill="both",
            expand=True
        )

        self.show_login()

    def clear_screen(self):

        for widget in self.container.winfo_children():
            widget.destroy()

    def show_login(self):

        self.current_account = None
        self.clear_screen()

        LoginFrame(
            self.container,
            on_register=self.show_register,
            on_login=self.show_dashboard
        ).pack(
            fill="both",
            expand=True
        )

    def show_register(self):

        self.clear_screen()

        RegisterFrame(
            self.container,
            on_back=self.show_login
        ).pack(
            fill="both",
            expand=True
        )

    def show_dashboard(self, account):

        self.current_account = account
        self.clear_screen()

        DashboardFrame(
            self.container,
            account=self.current_account,
            on_logout=self.show_login,
            on_open_keys=self.show_key_management,
            on_encrypt_message=self.show_encrypt_message,
            on_decrypt_message=self.show_decrypt_message,
            on_message_history=self.show_message_history,
            on_activity_logs=self.show_activity_logs
        ).pack(
            fill="both",
            expand=True
        )

    def show_key_management(self):

        if self.current_account is None:
            self.show_login()
            return

        self.clear_screen()

        KeyManagementFrame(
            self.container,
            account=self.current_account,
            on_back=lambda: self.show_dashboard(
                self.current_account
            )
        ).pack(
            fill="both",
            expand=True
        )

    def show_encrypt_message(self):

        if self.current_account is None:
            self.show_login()
            return

        self.clear_screen()

        EncryptFrame(
            self.container,
            account=self.current_account,
            on_back=lambda: self.show_dashboard(
                self.current_account
            )
        ).pack(
            fill="both",
            expand=True
        )

    def show_decrypt_message(self):

        if self.current_account is None:
            self.show_login()
            return

        self.clear_screen()

        DecryptFrame(
            self.container,
            account=self.current_account,
            on_back=lambda: self.show_dashboard(
                self.current_account
            )
        ).pack(
            fill="both",
            expand=True
        )

    def show_message_history(self):

        if self.current_account is None:
            self.show_login()
            return

        self.clear_screen()

        MessageHistoryFrame(
            self.container,
            account=self.current_account,
            on_back=lambda: self.show_dashboard(
                self.current_account
            )
        ).pack(
            fill="both",
            expand=True
        )

    def show_activity_logs(self):

        if self.current_account is None:
            self.show_login()
            return

        self.clear_screen()

        ActivityLogsFrame(
            self.container,
            account=self.current_account,
            on_back=lambda: self.show_dashboard(
                self.current_account
            )
        ).pack(
            fill="both",
            expand=True
        )


if __name__ == "__main__":

    root = tk.Tk()

    application = ERSAApplication(root)

    root.mainloop()
