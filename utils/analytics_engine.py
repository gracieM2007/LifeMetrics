import json
import os
import numpy as np
import pandas as pd
import requests


class AnalyticsEngine:
    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY", "")
        self.groq_base_url = "https://api.groq.com/openai/v1/chat/completions"

    def generate_insights(self, df):
        insights = []
        if df.empty:
            return ["Log a few entries to start generating insights."]

        df = df.copy()
        numeric = ["sleep_hours", "study_hours", "exercise_minutes", "mood_rating", "water_intake_liters"]
        df[numeric] = df[numeric].apply(pd.to_numeric, errors="coerce")
        latest = df.iloc[-1]
        averages = df[numeric].mean()

        if len(df) >= 2:
            avg_score = self._compute_score(averages)
            latest_score = self._compute_score(latest)
            if latest_score >= avg_score + 10:
                insights.append("Your latest habit score is well above your average — keep this strong momentum.")
            elif latest_score <= avg_score - 10:
                insights.append("Your latest score is below your recent average. Focus on one small habit improvement today.")
            else:
                insights.append("Your progress is consistent with your average performance. Maintain this steady routine.")

        if latest.sleep_hours < 6:
            insights.append("Your recent sleep is low; aim for at least 7 hours to support mood and focus.")
        if latest.exercise_minutes < 30:
            insights.append("A short workout can boost mood and energy — try a 20-30 minute routine tomorrow.")
        if latest.water_intake_liters < 2.0:
            insights.append("Hydration is slightly low today. Drinking more water may improve concentration.")

        if len(df) > 2:
            sleep = df["sleep_hours"].dropna().to_numpy()
            study = df["study_hours"].dropna().to_numpy()
            exercise = df["exercise_minutes"].dropna().to_numpy()
            mood = df["mood_rating"].dropna().to_numpy()
            water = df["water_intake_liters"].dropna().to_numpy()

            if len(sleep) > 1 and len(study) > 1:
                corr_sleep_study = self._pearson(sleep, study)
                if corr_sleep_study > 0.25:
                    insights.append("Higher sleep is linked with more study time in your current rhythm.")
                else:
                    insights.append("Sleep and study do not show a strong relationship yet. Try a more consistent routine.")

            if len(exercise) > 1 and len(mood) > 1:
                corr_exercise_mood = self._pearson(exercise, mood)
                if corr_exercise_mood > 0.25:
                    insights.append("Exercise is trending positively with your mood — keep it regular.")
                else:
                    insights.append("Mood and exercise are not strongly correlated yet. A consistent schedule may help.")

            if len(water) > 1 and len(study) > 1:
                corr_water_study = self._pearson(water, study)
                if corr_water_study > 0.15:
                    insights.append("Water intake seems to support your study focus.")
                else:
                    insights.append("Water intake has not shown a clear effect on study time yet.")

        return insights

    def _compute_score(self, row):
        return (
            min(float(row.get("sleep_hours", 0)) / 8.0, 1.0)
            + min(float(row.get("study_hours", 0)) / 4.0, 1.0)
            + min(float(row.get("exercise_minutes", 0)) / 45.0, 1.0)
            + min(float(row.get("mood_rating", 0)) / 10.0, 1.0)
            + min(float(row.get("water_intake_liters", 0)) / 2.5, 1.0)
        ) * 20

    def build_weekly_plan(self, df):
        if df.empty:
            return {"goals": ["Log a few entries to generate your first AI plan."], "badges": [{"label": "First Log", "value": "Pending"}]}

        df = df.copy()
        numeric = ["sleep_hours", "study_hours", "exercise_minutes", "mood_rating", "water_intake_liters"]
        df[numeric] = df[numeric].apply(pd.to_numeric, errors="coerce").fillna(0)
        latest = df.iloc[-1]
        averages = df[numeric].mean()

        goals = []
        if averages["sleep_hours"] < 7:
            goals.append(f"Aim for {round(max(7, averages['sleep_hours'] + 0.5), 1)}h sleep this week to recover better.")
        if averages["study_hours"] < 3.5:
            goals.append(f"Protect {round(max(3.5, averages['study_hours'] + 0.5), 1)}h of study time on 3 focused days.")
        if averages["exercise_minutes"] < 30:
            goals.append("Add 20-30 minutes of movement on at least 3 days this week.")
        if averages["water_intake_liters"] < 2.0:
            goals.append("Raise hydration to 2L+ on most days to support focus.")
        if averages["mood_rating"] < 6.5:
            goals.append("Keep one calm reset ritual each day to lift your mood baseline.")

        if not goals:
            goals = [
                "Keep the momentum strong and maintain your current pace.",
                "Use one short review session to reinforce what is working.",
            ]

        badges = []
        score = self._compute_score(latest)
        if score >= 70:
            badges.append({"label": "Momentum Builder", "value": "Unlocked"})
        if averages["study_hours"] >= 3:
            badges.append({"label": "Study Sprint", "value": "Unlocked"})
        if averages["water_intake_liters"] >= 2:
            badges.append({"label": "Hydration Hero", "value": "Unlocked"})
        if not badges:
            badges.append({"label": "Steady Starter", "value": "In progress"})

        return {"goals": goals[:4], "badges": badges[:4]}

    def generate_ai_insights(self, df):
        if df.empty:
            return ["Log a few entries so I can build a weekly performance summary."]

        df = df.copy()
        context = self._build_context(df)
        if not self.groq_api_key:
            return self._fallback_insights(context)

        prompt = (
            "You are a supportive productivity coach. Analyze this user's weekly habit data and respond with 3 short, actionable insights. "
            f"Context: {context}. "
            "Important: do not give generic advice. Reference the actual numbers from the data, mention the user's current weak area and strongest area, and tailor the advice to this specific week. "
            "Return JSON with an array field named 'insights'."
        )
        try:
            response = requests.post(
                self.groq_base_url,
                headers={
                    "Authorization": f"Bearer {self.groq_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": [{"role": "system", "content": "You are a concise habit coach."}, {"role": "user", "content": prompt}],
                    "temperature": 0.7,
                },
                timeout=20,
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            payload = json.loads(content)
            insights = payload.get("insights", [])
            return insights if isinstance(insights, list) and insights else self._fallback_insights(context)
        except Exception:
            return self._fallback_insights(context)

    def generate_ai_chat_response(self, df, user_message):
        if df.empty:
            return "Log a few entries so I can tailor advice to your real performance."

        df = df.copy()
        context = self._build_context(df)

        if not self.groq_api_key:
            return self._fallback_chat_response(context, user_message)

        prompt = (
            "You are a personal productivity coach. Use the user's actual weekly habit data and answer the question specifically for this person. "
            f"Context: {context}. User question: {user_message}. "
            "Important: do not give generic or repeated advice. Mention at least one specific metric from the data, connect it to the user's question, and give a practical next step. "
            "Reply in 2-4 sentences and keep it concise."
        )
        try:
            response = requests.post(
                self.groq_base_url,
                headers={
                    "Authorization": f"Bearer {self.groq_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "llama-3.1-8b-instant",
                    "messages": [{"role": "system", "content": "You are a warm, practical habit coach."}, {"role": "user", "content": prompt}],
                    "temperature": 0.7,
                },
                timeout=20,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        except Exception:
            return self._fallback_chat_response(context, user_message)

    def _build_context(self, df):
        df = df.copy()
        numeric = ["sleep_hours", "study_hours", "exercise_minutes", "mood_rating", "water_intake_liters"]
        df[numeric] = df[numeric].apply(pd.to_numeric, errors="coerce").fillna(0)
        recent = df.tail(7)
        recent_avg = recent[numeric].mean().round(2)
        overall_avg = df[numeric].mean().round(2)
        latest = df.iloc[-1].to_dict() if not df.empty else {}
        week_plan = self.build_weekly_plan(df)

        deltas = {}
        for metric in numeric:
            deltas[metric] = round(float(recent_avg.get(metric, 0)) - float(overall_avg.get(metric, 0)), 2)

        strongest_metric = max(numeric, key=lambda metric: float(recent_avg.get(metric, 0)))
        weakest_metric = min(numeric, key=lambda metric: float(recent_avg.get(metric, 0)))
        strongest_label = {
            "sleep_hours": "sleep",
            "study_hours": "study time",
            "exercise_minutes": "exercise",
            "mood_rating": "mood",
            "water_intake_liters": "hydration",
        }.get(strongest_metric, strongest_metric)
        weakest_label = {
            "sleep_hours": "sleep",
            "study_hours": "study time",
            "exercise_minutes": "exercise",
            "mood_rating": "mood",
            "water_intake_liters": "hydration",
        }.get(weakest_metric, weakest_metric)

        return {
            "entry_count": int(len(df)),
            "latest": latest,
            "recent_avg": recent_avg.to_dict(),
            "overall_avg": overall_avg.to_dict(),
            "deltas": deltas,
            "strongest_metric": strongest_label,
            "weakest_metric": weakest_label,
            "week_plan": week_plan,
        }

    def _fallback_insights(self, context):
        recent_avg = context["recent_avg"]
        latest = context["latest"]
        return [
            f"Your recent week averaged {recent_avg['sleep_hours']}h sleep, {recent_avg['study_hours']}h study, and a mood of {recent_avg['mood_rating']}/10.",
            f"Your biggest gap this week is {context['weakest_metric']}; focus one small action there before your next check-in.",
            f"You logged {latest.get('exercise_minutes', 0)} minutes of exercise and {latest.get('water_intake_liters', 0)}L water recently; use that momentum for the next check-in.",
        ]

    def _fallback_chat_response(self, context, user_message):
        recent_avg = context["recent_avg"]
        latest = context["latest"]
        weak = context["weakest_metric"]
        strong = context["strongest_metric"]
        return (
            f"Based on your recent data, you are averaging {recent_avg['sleep_hours']}h sleep, {recent_avg['study_hours']}h study, and {recent_avg['mood_rating']}/10 mood. "
            f"Since your biggest gap is {weak}, I’d steer your answer toward that first. "
            f"You also have a strength in {strong}, so use that momentum to support your next step."
        )

    def metric_summary(self, df):
        if df.empty:
            return {
                "averages": {},
                "correlations": {},
                "scores": [],
                "latest": {},
            }

        df = df.copy()
        numeric = ["sleep_hours", "study_hours", "exercise_minutes", "mood_rating", "water_intake_liters"]
        df[numeric] = df[numeric].apply(pd.to_numeric, errors="coerce").fillna(0)

        averages = {
            "sleep_hours": round(df["sleep_hours"].mean(), 2),
            "study_hours": round(df["study_hours"].mean(), 2),
            "exercise_minutes": round(df["exercise_minutes"].mean(), 2),
            "mood_rating": round(df["mood_rating"].mean(), 2),
            "water_intake_liters": round(df["water_intake_liters"].mean(), 2),
        }

        correlations = {
            "sleep_study": round(self._correlation(df, "sleep_hours", "study_hours"), 2),
            "sleep_mood": round(self._correlation(df, "sleep_hours", "mood_rating"), 2),
            "exercise_mood": round(self._correlation(df, "exercise_minutes", "mood_rating"), 2),
            "water_study": round(self._correlation(df, "water_intake_liters", "study_hours"), 2),
            "water_mood": round(self._correlation(df, "water_intake_liters", "mood_rating"), 2),
        }

        scores = []
        for _, row in df.iterrows():
            score = (
                min(row["sleep_hours"] / 8.0, 1.0)
                + min(row["study_hours"] / 4.0, 1.0)
                + min(row["exercise_minutes"] / 45.0, 1.0)
                + min(row["mood_rating"] / 10.0, 1.0)
                + min(row["water_intake_liters"] / 2.5, 1.0)
            ) * 20
            scores.append(round(score))

        latest = df.iloc[-1].to_dict()
        return {
            "averages": averages,
            "correlations": correlations,
            "scores": scores,
            "latest": {
                "date": latest.get("date", ""),
                "sleep_hours": float(latest.get("sleep_hours", 0) or 0),
                "study_hours": float(latest.get("study_hours", 0) or 0),
                "exercise_minutes": float(latest.get("exercise_minutes", 0) or 0),
                "mood_rating": float(latest.get("mood_rating", 0) or 0),
                "water_intake_liters": float(latest.get("water_intake_liters", 0) or 0),
            },
        }

    def _correlation(self, df, a, b):
        valid = df[[a, b]].dropna()
        if len(valid) < 2:
            return 0.0
        return self._pearson(valid[a].to_numpy(), valid[b].to_numpy())

    def _pearson(self, x, y):
        x = np.array(x, dtype=float)
        y = np.array(y, dtype=float)
        if len(x) != len(y) or len(x) < 2:
            return 0.0
        return float(np.corrcoef(x, y)[0, 1])
