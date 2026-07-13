from pathlib import Path
import pandas as pd


class DataManager:
    def __init__(self, data_path=None):
        self.base_dir = Path(__file__).resolve().parent.parent
        self.data_path = data_path or self.base_dir / "data" / "habits.csv"
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_file()

    def _ensure_file(self):
        if not self.data_path.exists():
            df = pd.DataFrame(columns=[
                "date",
                "sleep_hours",
                "study_hours",
                "exercise_minutes",
                "mood_rating",
                "water_intake_liters",
            ])
            df.to_csv(self.data_path, index=False)

    def load_data(self):
        try:
            df = pd.read_csv(self.data_path)
        except FileNotFoundError:
            self._ensure_file()
            df = pd.read_csv(self.data_path)
        except Exception:
            df = pd.DataFrame(columns=[
                "date",
                "sleep_hours",
                "study_hours",
                "exercise_minutes",
                "mood_rating",
                "water_intake_liters",
            ])

        expected_columns = [
            "date",
            "sleep_hours",
            "study_hours",
            "exercise_minutes",
            "mood_rating",
            "water_intake_liters",
        ]
        for col in expected_columns:
            if col not in df.columns:
                df[col] = pd.NA

        df = df[expected_columns].copy()
        for col in ["sleep_hours", "study_hours", "exercise_minutes", "mood_rating", "water_intake_liters"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df["date"] = df["date"].fillna("")
        return df

    def add_entry(self, entry):
        df = self.load_data()
        df = pd.concat([df, pd.DataFrame([entry])], ignore_index=True)
        df.to_csv(self.data_path, index=False)

    def export_data(self, export_path):
        df = self.load_data()
        export_path = Path(export_path)
        export_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(export_path, index=False)

    def reset_data(self):
        df = pd.DataFrame(columns=[
            "date",
            "sleep_hours",
            "study_hours",
            "exercise_minutes",
            "mood_rating",
            "water_intake_liters",
        ])
        df.to_csv(self.data_path, index=False)
