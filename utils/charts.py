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


class ChartRenderer:
    def __init__(self, parent=None):
        self.parent = parent

    def draw_all(self, canvas, df):
        self._draw_bar_chart(canvas, df)
        self._draw_trend_line(canvas, df)
        self._draw_multi_metric(canvas, df)
        self._draw_heatmap(canvas, df)

    def _draw_bar_chart(self, canvas, df, x=40, y=40, width=320, height=220):
        values = df["sleep_hours"].tail(7).astype(float).tolist()
        if len(values) < 1:
            return
        bar_width = width / max(len(values), 1) - 10
        max_value = max(max(values), 1.0)
        canvas.create_text(x, y - 8, text="Sleep Last 7 Days", fill=TEXT, anchor="nw")
        canvas.create_line(x, y + height, x + width, y + height, fill="#444", width=1)
        canvas.create_line(x, y, x, y + height, fill="#444", width=1)
        for idx, value in enumerate(values):
            bar_height = (value / max_value) * (height - 20)
            left = x + 10 + idx * (bar_width + 10)
            top = y + height - bar_height
            canvas.create_rectangle(left, top, left + bar_width, y + height, fill=SLEEP, outline="")
            canvas.create_text(left + bar_width / 2, y + height + 14, text=str(value), fill="#BDBDBD")

    def _draw_trend_line(self, canvas, df, x=420, y=40, width=320, height=220):
        values = df["study_hours"].tail(10).astype(float).tolist()
        if len(values) < 2:
            return
        canvas.create_text(x, y - 8, text="Study Trend", fill=TEXT, anchor="nw")
        canvas.create_line(x, y + height, x + width, y + height, fill="#444", width=1)
        canvas.create_line(x, y, x, y + height, fill="#444", width=1)
        xs = np.linspace(0, width, len(values))
        ys = np.array(values)
        if ys.max() > 0:
            ys = (ys / ys.max()) * (height - 20)
        else:
            ys = np.zeros(len(values))
        points = [(x + int(xs[i]), y + height - int(ys[i])) for i in range(len(values))]
        for i in range(len(points) - 1):
            canvas.create_line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], fill=STUDY, width=2)
        for x0, y0 in points:
            canvas.create_oval(x0 - 3, y0 - 3, x0 + 3, y0 + 3, fill=STUDY, outline="")

    def _draw_multi_metric(self, canvas, df, x=40, y=320, width=700, height=220):
        metrics = ["sleep_hours", "study_hours", "exercise_minutes", "mood_rating", "water_intake_liters"]
        if df.empty:
            return
        latest = df.iloc[-1]
        values = []
        for metric in metrics:
            value = latest[metric]
            if np.isnan(value):
                value = 0
            values.append(float(value))
        max_value = max(max(values), 1.0)
        scaled = [v / max_value for v in values]
        labels = ["Sleep", "Study", "Exercise", "Mood", "Water"]
        colors = [SLEEP, STUDY, EXERCISE, MOOD, WATER]
        canvas.create_text(x, y - 8, text="Multi-Metric Comparison", fill=TEXT, anchor="nw")
        canvas.create_line(x, y + height, x + width, y + height, fill="#444", width=1)
        canvas.create_line(x, y, x, y + height, fill="#444", width=1)
        spacing = width / len(metrics)
        for idx, (label, value, color) in enumerate(zip(labels, scaled, colors)):
            left = x + 30 + idx * spacing
            bar_height = value * (height - 40)
            top = y + height - bar_height
            canvas.create_rectangle(left, top, left + 40, y + height, fill=color, outline="")
            canvas.create_text(left + 20, y + height + 16, text=label, fill="#BDBDBD")

    def _draw_heatmap(self, canvas, df, x=40, y=560, width=700, height=180):
        entries = df.tail(28).copy()
        if entries.empty:
            return
        canvas.create_text(x, y - 8, text="Habit Score Heatmap", fill=TEXT, anchor="nw")
        cols = 7
        cell_w = 24
        cell_h = 24
        gap = 6
        offset_x = x
        offset_y = y
        for idx, row in entries.iterrows():
            col = idx % cols
            row_idx = idx // cols
            score = self._habit_score(row)
            intensity = int(min(255, max(20, score * 2.5)))
            color = self._rgba(18, 18, 18, intensity) if score < 50 else self._rgba(102, 187, 106, intensity)
            canvas.create_rectangle(offset_x + col * (cell_w + gap), offset_y + row_idx * (cell_h + gap), offset_x + col * (cell_w + gap) + cell_w, offset_y + row_idx * (cell_h + gap) + cell_h, fill=color, outline="")

    def _habit_score(self, row):
        sleep = float(row.get("sleep_hours", 0) or 0)
        study = float(row.get("study_hours", 0) or 0)
        exercise = float(row.get("exercise_minutes", 0) or 0)
        mood = float(row.get("mood_rating", 0) or 0)
        water = float(row.get("water_intake_liters", 0) or 0)
        score = (
            min(sleep / 8.0, 1.0)
            + min(study / 4.0, 1.0)
            + min(exercise / 45.0, 1.0)
            + min(mood / 10.0, 1.0)
            + min(water / 2.5, 1.0)
        ) * 20
        return max(0.0, min(100.0, score))

    def _rgba(self, r, g, b, a):
        return f"#{int(r):02x}{int(g):02x}{int(b):02x}{int(a):02x}"
