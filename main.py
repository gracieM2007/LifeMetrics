import os
from pathlib import Path
import requests
from flask import Flask, jsonify, request, render_template, send_file
from utils.data_manager import DataManager
from utils.analytics_engine import AnalyticsEngine

app = Flask(
    __name__,
    static_folder="assets/static",
    static_url_path="/static",
    template_folder="assets/templates",
)


def make_response(success, payload=None, message=""):
    return jsonify({"success": success, "message": message, "payload": payload or {}})


def _get_weather_description(code):
    descriptions = {
        0: "Clear sky",
        1: "Mostly clear",
        2: "Partly cloudy",
        3: "Cloudy",
        45: "Fog",
        48: "Rime fog",
        51: "Light drizzle",
        53: "Drizzle",
        55: "Dense drizzle",
        61: "Light rain",
        63: "Rain",
        65: "Heavy rain",
        71: "Light snow",
        73: "Snow",
        75: "Heavy snow",
        80: "Rain showers",
        81: "Heavy showers",
        82: "Violent showers",
        95: "Thunderstorm",
        96: "Thunderstorm with hail",
        99: "Severe thunderstorm",
    }
    return descriptions.get(code, "Clear")


def _get_weather_icon(code, is_day=True):
    icons = {
        0: "☀️",
        1: "🌤️",
        2: "⛅",
        3: "☁️",
        45: "🌫️",
        48: "🌫️",
        51: "🌦️",
        53: "🌦️",
        55: "🌧️",
        61: "🌧️",
        63: "🌧️",
        65: "🌧️",
        71: "🌨️",
        73: "🌨️",
        75: "❄️",
        80: "🌦️",
        81: "🌧️",
        82: "⛈️",
        95: "⛈️",
        96: "⛈️",
        99: "⛈️",
    }
    if not is_day and code in (0, 1, 2):
        return "🌙"
    return icons.get(code, "🌤️")


def _get_city_from_coords(lat, lon):
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={"format": "jsonv2", "lat": lat, "lon": lon, "zoom": 10},
            headers={"User-Agent": "LifeMetrics/1.0"},
            timeout=8,
        )
        response.raise_for_status()
        data = response.json()
        address = data.get("address", {}) or {}
        for key in ["city", "town", "village", "suburb", "state", "county"]:
            if address.get(key):
                return address[key]
        return data.get("display_name", "Your location")
    except Exception:
        return "Your location"


def _get_location_from_ip():
    try:
        response = requests.get("http://ip-api.com/json/", timeout=8)
        response.raise_for_status()
        data = response.json()
        if data.get("status") == "success":
            return float(data.get("lat", 0)), float(data.get("lon", 0)), data.get("city", "Your location")
    except Exception:
        return None


def _build_weather_payload(lat, lon, city=None):
    try:
        response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code,is_day",
                "timezone": "auto",
            },
            timeout=10,
        )
        response.raise_for_status()
        data = response.json().get("current", {})
        code = int(data.get("weather_code", 0))
        is_day = bool(data.get("is_day", 1))
        return {
            "city": city or _get_city_from_coords(lat, lon),
            "temp": round(float(data.get("temperature_2m", 0))),
            "feels_like": round(float(data.get("apparent_temperature", 0))),
            "description": _get_weather_description(code),
            "humidity": int(data.get("relative_humidity_2m", 0)),
            "wind": round(float(data.get("wind_speed_10m", 0))),
            "icon": _get_weather_icon(code, is_day),
            "is_day": is_day,
        }
    except Exception:
        return {
            "city": city or "Your location",
            "temp": 22,
            "feels_like": 21,
            "description": "Weather unavailable",
            "humidity": 60,
            "wind": 8,
            "icon": "🌤️",
            "is_day": True,
        }


@app.before_request
def init_data():
    if not hasattr(app, "data_manager"):
        app.data_manager = DataManager()
        app.analytics_engine = AnalyticsEngine()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/summary", methods=["GET"])
def summary():
    df = app.data_manager.load_data()
    latest = df.tail(1)
    summary_data = {
        "latest": {},
        "score": 0,
        "recent": [],
    }

    if not latest.empty:
        row = latest.iloc[0]
        summary_data["latest"] = {
            "date": row.get("date", ""),
            "sleep_hours": float(row.get("sleep_hours", 0) or 0),
            "study_hours": float(row.get("study_hours", 0) or 0),
            "exercise_minutes": float(row.get("exercise_minutes", 0) or 0),
            "mood_rating": float(row.get("mood_rating", 0) or 0),
            "water_intake_liters": float(row.get("water_intake_liters", 0) or 0),
        }
        summary_data["score"] = _calculate_score(summary_data["latest"])

    summary_data["recent"] = [
        {
            "date": row.get("date", ""),
            "sleep_hours": float(row.get("sleep_hours", 0) or 0),
            "study_hours": float(row.get("study_hours", 0) or 0),
            "exercise_minutes": float(row.get("exercise_minutes", 0) or 0),
            "mood_rating": float(row.get("mood_rating", 0) or 0),
            "water_intake_liters": float(row.get("water_intake_liters", 0) or 0),
        }
        for _, row in df.tail(5).iterrows()
    ]

    return make_response(True, summary_data)


@app.route("/api/data", methods=["GET"])
def get_data():
    df = app.data_manager.load_data()
    entries = []
    for idx, row in df.iterrows():
        entries.append({
            "id": int(idx),
            "date": row.get("date", ""),
            "sleep_hours": float(row.get("sleep_hours", 0) or 0),
            "study_hours": float(row.get("study_hours", 0) or 0),
            "exercise_minutes": float(row.get("exercise_minutes", 0) or 0),
            "mood_rating": float(row.get("mood_rating", 0) or 0),
            "water_intake_liters": float(row.get("water_intake_liters", 0) or 0),
        })
    return make_response(True, {"entries": entries})


@app.route("/api/insights", methods=["GET"])
def get_insights():
    df = app.data_manager.load_data()
    insights = app.analytics_engine.generate_ai_insights(df)
    return make_response(True, {"insights": insights})


@app.route("/api/weekly-plan", methods=["GET"])
def get_weekly_plan():
    df = app.data_manager.load_data()
    plan = app.analytics_engine.build_weekly_plan(df)
    return make_response(True, plan)


@app.route("/api/metrics", methods=["GET"])
def get_metrics():
    df = app.data_manager.load_data()
    metrics = app.analytics_engine.metric_summary(df)
    return make_response(True, {"metrics": metrics})


@app.route("/api/weather", methods=["GET"])
def weather():
    lat = request.args.get("lat", "").strip()
    lon = request.args.get("lon", "").strip()
    city = None

    if lat and lon:
        try:
            lat = float(lat)
            lon = float(lon)
        except ValueError:
            lat = None
            lon = None

    if lat is None or lon is None:
        ip_location = _get_location_from_ip()
        if ip_location:
            lat, lon, city = ip_location

    if lat is None or lon is None:
        return make_response(True, {
            "city": "Your location",
            "temp": 22,
            "feels_like": 21,
            "description": "Weather unavailable",
            "humidity": 60,
            "wind": 8,
            "icon": "🌤️",
            "is_day": True,
        })

    return make_response(True, _build_weather_payload(lat, lon, city))


@app.route("/api/ai-chat", methods=["POST"])
def ai_chat():
    payload = request.get_json(force=True, silent=True) or {}
    message = payload.get("message", "") or ""
    df = app.data_manager.load_data()
    reply = app.analytics_engine.generate_ai_chat_response(df, message)
    return make_response(True, {"reply": reply})


@app.route("/api/entry", methods=["POST"])
def add_entry():
    payload = request.get_json(force=True, silent=True) or {}
    required = ["date", "sleep_hours", "study_hours", "exercise_minutes", "mood_rating", "water_intake_liters"]
    for field in required:
        if field not in payload or payload[field] in [None, ""]:
            return make_response(False, {}, f"{field.replace('_', ' ').capitalize()} is required."), 400

    try:
        entry = {
            "date": payload["date"],
            "sleep_hours": float(payload["sleep_hours"]),
            "study_hours": float(payload["study_hours"]),
            "exercise_minutes": float(payload["exercise_minutes"]),
            "mood_rating": float(payload["mood_rating"]),
            "water_intake_liters": float(payload["water_intake_liters"]),
        }
        if entry["mood_rating"] < 1 or entry["mood_rating"] > 10:
            raise ValueError("Mood rating must be between 1 and 10.")
        if entry["water_intake_liters"] < 0:
            raise ValueError("Water intake cannot be negative.")
    except ValueError as exc:
        return make_response(False, {}, str(exc)), 400

    app.data_manager.add_entry(entry)
    return make_response(True, {"entry": entry}, "Entry saved.")


@app.route("/api/export", methods=["GET"])
def export_data():
    export_path = Path(app.data_manager.data_path).with_name("habits_export.csv")
    app.data_manager.export_data(export_path)
    return send_file(
        str(export_path),
        as_attachment=True,
        download_name="habits_export.csv",
        mimetype="text/csv",
    )


@app.route("/api/delete", methods=["POST"])
def delete_data():
    payload = request.get_json(force=True, silent=True) or {}
    entry_id = payload.get("id")
    if entry_id is None:
        return make_response(False, {}, "Entry id is required."), 400

    try:
        entry_id = int(entry_id)
    except (TypeError, ValueError):
        return make_response(False, {}, "Invalid entry id."), 400

    df = app.data_manager.load_data()
    if entry_id not in df.index:
        return make_response(False, {}, "Entry not found."), 404

    df = df.drop(entry_id).reset_index(drop=True)
    df.to_csv(app.data_manager.data_path, index=False)
    return make_response(True, {}, "Entry deleted.")


@app.route("/api/reset", methods=["POST"])
def reset_data():
    app.data_manager.reset_data()
    return make_response(True, {}, "Data reset completed.")


def _calculate_score(latest):
    sleep = latest.get("sleep_hours", 0)
    study = latest.get("study_hours", 0)
    exercise = latest.get("exercise_minutes", 0)
    mood = latest.get("mood_rating", 0)
    water = latest.get("water_intake_liters", 0)
    score = (
        min(sleep / 8.0, 1.0) * 100
        + min(study / 4.0, 1.0) * 100
        + min(exercise / 45.0, 1.0) * 100
        + min(mood / 10.0, 1.0) * 100
        + min(water / 2.5, 1.0) * 100
    ) / 5.0
    return round(score)


if __name__ == "__main__":
    import os
    # Get settings from environment variables
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    host = os.getenv("FLASK_HOST", "0.0.0.0")  # 0.0.0.0 = accessible from any device
    port = int(os.getenv("FLASK_PORT", 5000))
    
    print(f"🚀 LifeMetrics running at http://0.0.0.0:{port}")
    print(f"📱 Access from other devices: http://<your-computer-ip>:{port}")
    print(f"💻 Local access: http://localhost:{port}")
    
    app.run(debug=debug, host=host, port=port)
