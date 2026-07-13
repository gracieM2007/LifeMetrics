import tkinter as tk
from tkinter import ttk

BACKGROUND = "#121212"
CARD = "#252525"
TEXT = "#FFFFFF"
SLEEP = "#4FC3F7"
STUDY = "#BA68C8"
EXERCISE = "#66BB6A"
MOOD = "#FFD54F"
WATER = "#26C6DA"


class HabitLoggerPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BACKGROUND)
        self.controller = controller
        self._build_ui()

    def _build_ui(self):
        container = tk.Frame(self, bg=BACKGROUND)
        container.pack(fill="both", expand=True, padx=24, pady=24)

        title = tk.Label(container, text="Habit Logger", fg=TEXT, bg=BACKGROUND, font=("Arial", 24, "bold"))
        title.pack(anchor="w")

        subtitle = tk.Label(container, text="Record your day and let analytics discover your patterns.", fg="#BDBDBD", bg=BACKGROUND)
        subtitle.pack(anchor="w", pady=(6, 20))

        form_card = tk.Frame(container, bg=CARD, padx=24, pady=24)
        form_card.pack(fill="both", expand=True)

        self.entries = {}
        fields = [
            ("Date", "date"),
            ("Sleep Hours", "sleep_hours"),
            ("Study Hours", "study_hours"),
            ("Exercise Minutes", "exercise_minutes"),
            ("Mood Rating (1-10)", "mood_rating"),
            ("Water Intake (Liters)", "water_intake_liters"),
        ]

        for idx, (label_text, key) in enumerate(fields):
            row = tk.Frame(form_card, bg=CARD)
            row.grid(row=idx, column=0, sticky="ew", pady=8)
            tk.Label(row, text=label_text, fg=TEXT, bg=CARD, width=20, anchor="w").pack(side="left")
            entry = tk.Entry(row, bg="#2E2E2E", fg=TEXT, insertbackground=TEXT, relief="flat")
            entry.pack(side="left", fill="x", expand=True, padx=(12, 0))
            self.entries[key] = entry

        self.message_var = tk.StringVar(value="")
        message = tk.Label(form_card, textvariable=self.message_var, fg="#BDBDBD", bg=CARD, justify="left")
        message.grid(row=len(fields), column=0, sticky="w", pady=(16, 0))

        button_row = tk.Frame(form_card, bg=CARD)
        button_row.grid(row=len(fields) + 1, column=0, sticky="w", pady=(20, 0))

        save_button = tk.Button(button_row, text="Save Entry", bg=EXERCISE, fg=TEXT, relief="flat", padx=12, pady=8, command=self._save)
        save_button.pack(side="left")
        self._add_hover(save_button, EXERCISE, "#43A047")

        clear_button = tk.Button(button_row, text="Clear Form", bg="#455A64", fg=TEXT, relief="flat", padx=12, pady=8, command=self._clear)
        clear_button.pack(side="left", padx=(12, 0))
        self._add_hover(clear_button, "#455A64", "#37474F")

    def _save(self):
        try:
            entry = self._collect_entry()
            self.controller.data_manager.add_entry(entry)
            self.message_var.set("Entry saved successfully.")
            self._clear()
        except ValueError as exc:
            self.message_var.set(str(exc))

    def _collect_entry(self):
        date_value = self.entries["date"].get().strip()
        if not date_value:
            raise ValueError("Date is required.")

        values = {
            "date": date_value,
            "sleep_hours": self._parse_float(self.entries["sleep_hours"].get(), "Sleep hours"),
            "study_hours": self._parse_float(self.entries["study_hours"].get(), "Study hours"),
            "exercise_minutes": self._parse_float(self.entries["exercise_minutes"].get(), "Exercise minutes"),
            "mood_rating": self._parse_float(self.entries["mood_rating"].get(), "Mood rating"),
            "water_intake_liters": self._parse_float(self.entries["water_intake_liters"].get(), "Water intake"),
        }

        if not 1 <= values["mood_rating"] <= 10:
            raise ValueError("Mood rating must be between 1 and 10.")
        if values["water_intake_liters"] < 0:
            raise ValueError("Water intake cannot be negative.")
        return values

    def _parse_float(self, value, label):
        try:
            parsed = float(value)
        except ValueError as exc:
            raise ValueError(f"{label} must be numeric.") from exc
        return parsed

    def _clear(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)

    def refresh(self):
        return None

    def _add_hover(self, button, normal_bg, hover_bg):
        button.bind("<Enter>", lambda event, b=button: b.configure(bg=hover_bg))
        button.bind("<Leave>", lambda event, b=button: b.configure(bg=normal_bg))
