
import json
import tkinter as tk

from tkinter import ttk, messagebox

from audit.activity_log import load_activity_logs


class ActivityLogsFrame(tk.Frame):

    def __init__(self, parent, account, on_back):

        super().__init__(parent, bg="#101827")

        self.account = account
        self.on_back = on_back

        self.activity_records = []

        self.search_variable = tk.StringVar()
        self.event_variable = tk.StringVar(value="All Events")

        self.build_interface()
        self.refresh_logs()

    def build_interface(self):

        header = tk.Frame(self, bg="#101827")
        header.pack(fill="x", padx=30, pady=(25, 15))

        tk.Label(
            header,
            text="Activity Logs",
            font=("Arial", 25, "bold"),
            fg="white",
            bg="#101827"
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Review your account's security and messaging activities.",
            font=("Arial", 10),
            fg="#AAB8CC",
            bg="#101827"
        ).pack(anchor="w", pady=(5, 0))

        controls = tk.Frame(self, bg="#101827")
        controls.pack(fill="x", padx=30, pady=(5, 15))

        tk.Label(
            controls,
            text="Search:",
            font=("Arial", 10),
            fg="white",
            bg="#101827"
        ).pack(side="left", padx=(0, 8))

        search_entry = tk.Entry(
            controls,
            textvariable=self.search_variable,
            font=("Arial", 10),
            bg="#1B293B",
            fg="white",
            insertbackground="white",
            relief="flat",
            width=28
        )
        search_entry.pack(side="left", ipady=7)

        search_entry.bind(
            "<KeyRelease>",
            lambda event: self.apply_filters()
        )

        tk.Label(
            controls,
            text="Event:",
            font=("Arial", 10),
            fg="white",
            bg="#101827"
        ).pack(side="left", padx=(15, 8))

        self.event_dropdown = ttk.Combobox(
            controls,
            textvariable=self.event_variable,
            state="readonly",
            width=28,
            values=["All Events"]
        )
        self.event_dropdown.pack(side="left", ipady=4)

        self.event_dropdown.bind(
            "<<ComboboxSelected>>",
            lambda event: self.apply_filters()
        )

        tk.Button(
            controls,
            text="REFRESH",
            command=self.refresh_logs,
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            relief="flat",
            cursor="hand2"
        ).pack(side="left", padx=10, ipadx=12, ipady=6)

        table_container = tk.Frame(
            self,
            bg="#1B293B",
            padx=10,
            pady=10
        )
        table_container.pack(
            fill="both",
            expand=True,
            padx=30
        )

        columns = (
            "timestamp",
            "event",
            "status",
            "msg_id"
        )

        self.tree = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            height=12
        )

        self.tree.heading("timestamp", text="Timestamp (UTC)")
        self.tree.heading("event", text="Event")
        self.tree.heading("status", text="Status")
        self.tree.heading("msg_id", text="Message ID")

        self.tree.column("timestamp", width=230, anchor="w")
        self.tree.column("event", width=220, anchor="w")
        self.tree.column("status", width=100, anchor="center")
        self.tree.column("msg_id", width=170, anchor="w")

        scrollbar = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.show_selected_details
        )

        details_container = tk.Frame(
            self,
            bg="#1B293B",
            padx=15,
            pady=12
        )
        details_container.pack(
            fill="x",
            padx=30,
            pady=15
        )

        tk.Label(
            details_container,
            text="Activity Details",
            font=("Arial", 12, "bold"),
            fg="white",
            bg="#1B293B"
        ).pack(anchor="w", pady=(0, 8))

        self.details_text = tk.Text(
            details_container,
            height=5,
            font=("Courier New", 9),
            bg="#101827",
            fg="#AAB8CC",
            insertbackground="white",
            relief="flat",
            wrap="word",
            state="disabled"
        )

        self.details_text.pack(
            fill="x"
        )

        footer = tk.Frame(self, bg="#101827")
        footer.pack(fill="x", padx=30, pady=(0, 20))

        self.status_label = tk.Label(
            footer,
            text="",
            font=("Arial", 9),
            fg="#AAB8CC",
            bg="#101827"
        )
        self.status_label.pack(side="left")

        tk.Button(
            footer,
            text="BACK TO DASHBOARD",
            command=self.on_back,
            bg="#334155",
            fg="white",
            activebackground="#475569",
            activeforeground="white",
            relief="flat",
            cursor="hand2"
        ).pack(side="right", ipadx=12, ipady=7)

    def refresh_logs(self):

        success, message, records = load_activity_logs(limit=1000)

        if not success:
            messagebox.showerror(
                "Activity Logs",
                message
            )
            return

        # Only show records belonging to the logged-in account.
        user_id = self.account.get("user_id")

        self.activity_records = [
            record for record in records
            if record.get("user_id") == user_id
        ]

        event_types = sorted({
            record.get("event", "UNKNOWN")
            for record in self.activity_records
        })

        self.event_dropdown["values"] = [
            "All Events"
        ] + event_types

        if self.event_variable.get() not in self.event_dropdown["values"]:
            self.event_variable.set("All Events")

        self.apply_filters()

        self.status_label.config(
            text=f"{len(self.activity_records)} activity records found for your account."
        )

    def apply_filters(self):

        search_text = self.search_variable.get().strip().casefold()
        selected_event = self.event_variable.get()

        for item in self.tree.get_children():
            self.tree.delete(item)

        for index, record in enumerate(self.activity_records):

            event = record.get("event", "UNKNOWN")
            status = record.get("status", "UNKNOWN")
            timestamp = record.get("timestamp", "")
            details = record.get("details", {})

            if selected_event != "All Events" and event != selected_event:
                continue

            searchable_text = " ".join([
                str(record.get("user_id", "")),
                str(event),
                str(status),
                str(timestamp),
                str(details)
            ]).casefold()

            if search_text and search_text not in searchable_text:
                continue

            msg_id = details.get("msg_id", "")

            self.tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    timestamp,
                    event,
                    status,
                    msg_id
                )
            )

    def show_selected_details(self, event=None):

        selected_items = self.tree.selection()

        if not selected_items:
            return

        index = int(selected_items[0])
        record = self.activity_records[index]

        formatted_details = json.dumps(
            record,
            indent=4,
            ensure_ascii=False
        )

        self.details_text.config(state="normal")

        self.details_text.delete(
            "1.0",
            tk.END
        )

        self.details_text.insert(
            tk.END,
            formatted_details
        )

        self.details_text.config(state="disabled")
