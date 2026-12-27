
import tkinter as tk
from tkinter import ttk, messagebox

from messaging.message_history import (
    load_message_history,
    search_message
)


class MessageHistoryFrame(ttk.Frame):

    def __init__(self, parent, account, on_back):
        super().__init__(parent, padding=20)

        self.account = account
        self.on_back = on_back
        self.messages = []

        self.build_interface()
        self.refresh_messages()

    def build_interface(self):

        # Header
        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 20))

        ttk.Button(
            header,
            text="← Back to Dashboard",
            command=self.on_back
        ).pack(side="left")

        ttk.Label(
            header,
            text="Message History",
            font=("Arial", 22, "bold")
        ).pack(side="left", padx=20)

        ttk.Label(
            self,
            text="View and search your sent and received messages."
        ).pack(anchor="w", pady=(0, 15))

        # Search Section
        search_frame = ttk.LabelFrame(
            self,
            text="Search Messages",
            padding=12
        )
        search_frame.pack(fill="x", pady=(0, 15))

        search_row = ttk.Frame(search_frame)
        search_row.pack(fill="x")

        self.search_entry = ttk.Entry(search_row)
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        ttk.Button(
            search_row,
            text="Search",
            command=self.search_messages
        ).pack(side="left", padx=3)

        ttk.Button(
            search_row,
            text="Clear",
            command=self.clear_search
        ).pack(side="left", padx=3)

        # Filter and Refresh
        filter_row = ttk.Frame(self)
        filter_row.pack(fill="x", pady=(0, 10))

        ttk.Label(
            filter_row,
            text="Message Type:"
        ).pack(side="left", padx=(0, 8))

        self.filter_var = tk.StringVar(value="All Messages")

        self.filter_box = ttk.Combobox(
            filter_row,
            textvariable=self.filter_var,
            values=[
                "All Messages",
                "Sent",
                "Received"
            ],
            state="readonly",
            width=18
        )

        self.filter_box.pack(side="left")
        self.filter_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_messages()
        )

        ttk.Button(
            filter_row,
            text="Refresh",
            command=self.refresh_messages
        ).pack(side="right")

        # Message List
        list_frame = ttk.LabelFrame(
            self,
            text="Your Messages",
            padding=10
        )
        list_frame.pack(fill="both", expand=True)

        columns = (
            "msg_id",
            "direction",
            "sender",
            "recipient"
        )

        self.message_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            height=10
        )

        self.message_tree.heading(
            "msg_id",
            text="Message ID"
        )

        self.message_tree.heading(
            "direction",
            text="Type"
        )

        self.message_tree.heading(
            "sender",
            text="Sender"
        )

        self.message_tree.heading(
            "recipient",
            text="Recipient"
        )

        self.message_tree.column(
            "msg_id",
            width=190
        )

        self.message_tree.column(
            "direction",
            width=100,
            anchor="center"
        )

        self.message_tree.column(
            "sender",
            width=150
        )

        self.message_tree.column(
            "recipient",
            width=150
        )

        scrollbar = ttk.Scrollbar(
            list_frame,
            orient="vertical",
            command=self.message_tree.yview
        )

        self.message_tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.message_tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.message_tree.bind(
            "<<TreeviewSelect>>",
            self.show_message_details
        )

        # Message Details
        details_frame = ttk.LabelFrame(
            self,
            text="Message Details",
            padding=12
        )

        details_frame.pack(
            fill="x",
            pady=(15, 0)
        )

        self.details_text = tk.Text(
            details_frame,
            height=6,
            wrap="word",
            state="disabled"
        )

        self.details_text.pack(
            fill="both",
            expand=True
        )

        self.status_label = ttk.Label(
            self,
            text="Ready",
            foreground="#64748B"
        )

        self.status_label.pack(
            anchor="w",
            pady=(10, 0)
        )

    def refresh_messages(self):

        success, result, messages = load_message_history(
            self.account
        )

        if not success:
            messagebox.showerror(
                "Message History Error",
                result
            )
            return

        self.messages = messages

        self.display_messages(messages)

        self.status_label.config(
            text=f"Total messages: {len(messages)}"
        )

    def display_messages(self, messages):

        for item in self.message_tree.get_children():
            self.message_tree.delete(item)

        selected_filter = self.filter_var.get()

        for message in messages:

            if (
                selected_filter != "All Messages"
                and message["direction"] != selected_filter
            ):
                continue

            self.message_tree.insert(
                "",
                "end",
                iid=message["msg_id"],
                values=(
                    message["msg_id"],
                    message["direction"],
                    message["sender_username"],
                    message["recipient_user_id"]
                )
            )

        self.clear_details()

    def search_messages(self):

        message_id = self.search_entry.get().strip()

        if not message_id:
            messagebox.showwarning(
                "Missing Message ID",
                "Please enter a Message ID."
            )
            return

        success, result, message = search_message(
            self.account,
            message_id
        )

        if not success:
            messagebox.showinfo(
                "Search Result",
                result
            )
            return

        self.display_messages([message])

        self.message_tree.selection_set(message["msg_id"])
        self.message_tree.focus(message["msg_id"])

        self.show_message_details()

        self.status_label.config(
            text="One matching message found."
        )

    def clear_search(self):

        self.search_entry.delete(0, "end")
        self.filter_var.set("All Messages")

        self.refresh_messages()

    def show_message_details(self, event=None):

        selected = self.message_tree.selection()

        if not selected:
            return

        message_id = selected[0]

        message = next(
            (
                item for item in self.messages
                if item["msg_id"] == message_id
            ),
            None
        )

        if message is None:
            return

        details = (
            f"Message ID: {message['msg_id']}\n"
            f"Direction: {message['direction']}\n"
            f"Sender: {message['sender_username']} "
            f"({message['sender_user_id']})\n"
            f"Recipient UserID: {message['recipient_user_id']}\n\n"
            f"Message:\n{message['message']}"
        )

        self.details_text.config(state="normal")
        self.details_text.delete("1.0", "end")
        self.details_text.insert("1.0", details)
        self.details_text.config(state="disabled")

    def clear_details(self):

        self.details_text.config(state="normal")
        self.details_text.delete("1.0", "end")
        self.details_text.config(state="disabled")
