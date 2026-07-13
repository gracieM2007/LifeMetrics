import tkinter as tk

BACKGROUND = "#121212"
CARD = "#252525"
TEXT = "#FFFFFF"
SLEEP = "#4FC3F7"
STUDY = "#BA68C8"
EXERCISE = "#66BB6A"
MOOD = "#FFD54F"
WATER = "#26C6DA"


class DashboardPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BACKGROUND)
        self.controller = controller
        self._build_ui()

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        scroll = tk.Canvas(self, bg=BACKGROUND, highlightthickness=0)
        scroll.pack(fill="both", expand=True)
        inner = tk.Frame(scroll, bg=BACKGROUND)
        scroll.create_window((0, 0), window=inner, anchor="nw")

        title = tk.Label(inner, text="Dashboard", fg=TEXT, bg=BACKGROUND, font=("Arial", 24, "bold"))
        title.pack(anchor="w", padx=24, pady=(24, 12))

        subtitle = tk.Label(inner, text="A daily snapshot of your habits and momentum.", fg="#BDBDBD", bg=BACKGROUND)
        subtitle.pack(anchor="w", padx=24, pady=(0, 16))

        self.card_area = tk.Frame(inner, bg=BACKGROUND)
        self.card_area.pack(fill="x", padx=24)

        self.score_area = tk.Frame(inner, bg=BACKGROUND)
        self.score_area.pack(fill="x", padx=24, pady=(16, 16))

        self.activity_area = tk.Frame(inner, bg=BACKGROUND)
        self.activity_area.pack(fill="x", padx=24, pady=(0, 24))

    def refresh(self):
        for child in self.card_area.winfo_children():
            child.destroy()
        for child in self.score_area.winfo_children():
            child.destroy()
        for child in self.activity_area.winfo_children():
            child.destroy()

        df = self.controller.data_manager.load_data()
        latest = df.tail(1)
        if latest.empty:
            self._show_empty_state()
            return

        latest_row = latest.iloc[0].to_dict()
        metrics = [
            ("Sleep Hours", latest_row.get("sleep_hours", 0), SLEEP),
            ("Study Hours", latest_row.get("study_hours", 0), STUDY),
            ("Exercise Minutes", latest_row.get("exercise_minutes", 0), EXERCISE),
            ("Mood", latest_row.get("mood_rating", 0), MOOD),
            ("Water Intake", latest_row.get("water_intake_liters", 0), WATER),
        ]

        for metric, value, color in metrics:
            card = tk.Frame(self.card_area, bg=CARD, padx=16, pady=16)
            card.pack(side="left", fill="x", expand=True, padx=(0, 12), pady=8)
            tk.Label(card, text=metric, fg="#BDBDBD", bg=CARD, font=("Arial", 11)).pack(anchor="w")
            tk.Label(card, text=str(value), fg=TEXT, bg=CARD, font=("Arial", 20, "bold")).pack(anchor="w", pady=(6, 0))
            tk.Frame(card, bg=color, height=3).pack(fill="x", pady=(8, 0))

        score = self._calculate_score(latest_row)
        score_card = tk.Frame(self.score_area, bg=CARD, padx=20, pady=20)
        score_card.pack(fill="x")
        tk.Label(score_card, text="Weekly Score", fg="#BDBDBD", bg=CARD, font=("Arial", 13)).pack(anchor="w")
        tk.Label(score_card, text=f"Overall Habit Score: {score}/100", fg=TEXT, bg=CARD, font=("Arial", 22, "bold")).pack(anchor="w", pady=(8, 0))

        activity_card = tk.Frame(self.activity_area, bg=CARD, padx=20, pady=20)
        activity_card.pack(fill="both")
        tk.Label(activity_card, text="Recent Activity", fg="#BDBDBD", bg=CARD, font=("Arial", 13)).pack(anchor="w")
        recent = df.tail(5).copy()
        for _, row in recent.iterrows():
            line = tk.Label(
                activity_card,
                text=f"{row['date']} • Sleep {row.get('sleep_hours', 0)}h • Study {row.get('study_hours', 0)}h • Mood {row.get('mood_rating', 0)}/10",
                fg=TEXT,
                bg=CARD,
                justify="left",
                anchor="w",
            )
            line.pack(anchor="w", pady=4)

    def _show_empty_state(self):
        empty_label = tk.Label(self.card_area, text="Add your first entry to unlock dashboard insights.", fg="#BDBDBD", bg=BACKGROUND)
        empty_label.pack(anchor="w", padx=24, pady=24)

    def _calculate_score(self, row):
        sleep = float(row.get("sleep_hours", 0) or 0)
        study = float(row.get("study_hours", 0) or 0)
        exercise = float(row.get("exercise_minutes", 0) or 0)
        mood = float(row.get("mood_rating", 0) or 0)
        water = float(row.get("water_intake_liters", 0) or 0)
        score = (
            min(sleep / 8.0, 1.0) * 100
            + min(study / 4.0, 1.0) * 100
            + min(exercise / 45.0, 1.0) * 100
            + min(mood / 10.0, 1.0) * 100
            + min(water / 2.5, 1.0) * 100
        ) / 5.0
        return round(score)
