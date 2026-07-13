import tkinter as tk
from tkinter import ttk
import numpy as np

from utils.charts import ChartRenderer

BACKGROUND = "#121212"
CARD = "#252525"
TEXT = "#FFFFFF"
SLEEP = "#4FC3F7"
STUDY = "#BA68C8"
EXERCISE = "#66BB6A"
MOOD = "#FFD54F"
WATER = "#26C6DA"


class AnalyticsPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BACKGROUND)
        self.controller = controller
        self.chart_renderer = ChartRenderer(self)
        self._build_ui()

    def _build_ui(self):
        container = tk.Frame(self, bg=BACKGROUND)
        container.pack(fill="both", expand=True, padx=24, pady=24)

        title = tk.Label(container, text="Analytics", fg=TEXT, bg=BACKGROUND, font=("Arial", 24, "bold"))
        title.pack(anchor="w")

        subtitle = tk.Label(container, text="Manual canvas visuals and trend analysis from your habit data.", fg="#BDBDBD", bg=BACKGROUND)
        subtitle.pack(anchor="w", pady=(6, 16))

        self.canvas = tk.Canvas(container, bg=BACKGROUND, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

    def refresh(self):
        self.canvas.delete("all")
        df = self.controller.data_manager.load_data()
        if df.empty:
            self.canvas.create_text(300, 120, text="No data yet. Log a few entries to populate analytics.", fill="#BDBDBD", anchor="nw")
            return

        self.chart_renderer.draw_all(self.canvas, df)
