import unittest
import pandas as pd

from utils.analytics_engine import AnalyticsEngine


class WeeklyPlanningTests(unittest.TestCase):
    def setUp(self):
        self.engine = AnalyticsEngine()
        self.df = pd.DataFrame([
            {"date": "2026-06-24", "sleep_hours": 6.0, "study_hours": 2.0, "exercise_minutes": 20, "mood_rating": 5, "water_intake_liters": 1.4},
            {"date": "2026-06-25", "sleep_hours": 7.0, "study_hours": 3.0, "exercise_minutes": 35, "mood_rating": 6, "water_intake_liters": 1.8},
            {"date": "2026-06-26", "sleep_hours": 5.5, "study_hours": 2.5, "exercise_minutes": 25, "mood_rating": 4, "water_intake_liters": 1.2},
            {"date": "2026-06-27", "sleep_hours": 8.0, "study_hours": 4.0, "exercise_minutes": 45, "mood_rating": 8, "water_intake_liters": 2.2},
        ])

    def test_weekly_plan_is_data_driven(self):
        plan = self.engine.build_weekly_plan(self.df)
        self.assertGreaterEqual(len(plan["goals"]), 3)
        self.assertGreaterEqual(len(plan["badges"]), 1)
        self.assertIn("sleep", " ".join(plan["goals"]).lower())

    def test_ai_insights_are_specific_to_weekly_performance(self):
        insights = self.engine.generate_ai_insights(self.df)
        self.assertTrue(insights)
        self.assertTrue(any("sleep" in item.lower() or "study" in item.lower() for item in insights))


if __name__ == "__main__":
    unittest.main()
