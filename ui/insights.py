import tkinter as tk
import numpy as np

BACKGROUND = "#121212"
CARD = "#252525"
TEXT = "#FFFFFF"
SLEEP = "#4FC3F7"
STUDY = "#BA68C8"
EXERCISE = "#66BB6A"
MOOD = "#FFD54F"
WATER = "#26C6DA"


class InsightsPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BACKGROUND)
        self.controller = controller
        self._build_ui()

    def _build_ui(self):
        self.container = tk.Frame(self, bg=BACKGROUND)
        self.container.pack(fill="both", expand=True, padx=24, pady=24)

        title = tk.Label(self.container, text="Insights", fg=TEXT, bg=BACKGROUND, font=("Arial", 24, "bold"))
        title.pack(anchor="w")

        subtitle = tk.Label(self.container, text="Natural-language findings based on your trending habits.", fg="#BDBDBD", bg=BACKGROUND)
        subtitle.pack(anchor="w", pady=(6, 16))

        self.insight_box = tk.Frame(self.container, bg=CARD, padx=20, pady=20)
        self.insight_box.pack(fill="both", expand=True)

    def refresh(self):
        for child in self.insight_box.winfo_children():
            child.destroy()
        df = self.controller.data_manager.load_data()
        if df.empty:
            tk.Label(self.insight_box, text="No insights available until data is logged.", fg="#BDBDBD", bg=CARD).pack(anchor="w")
            return
        insights = self.controller.analytics_engine.generate_insights(df)
        for insight in insights:
            tk.Label(self.insight_box, text=f"• {insight}", fg=TEXT, bg=CARD, justify="left", wraplength=900, anchor="w").pack(anchor="w", pady=6)
