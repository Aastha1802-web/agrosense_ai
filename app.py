import os
import pickle
from flask import Flask, render_template, request, redirect, url_for, flash
import numpy as np
import requests
import io
import base64
import matplotlib.pyplot as plt

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "change_me_for_prod")

MODEL_PATH = "agro_model.pkl"

# Load model + pesticide info
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"{MODEL_PATH} not found. Run `train_model.py` to create it.")
with open(MODEL_PATH, "rb") as f:
    saved_data = pickle.load(f)

model = saved_data["model"]
CROP_MAP = saved_data["CROP_MAP"]
SOIL_MAP = saved_data["SOIL_MAP"]
SEASON_MAP = saved_data["SEASON_MAP"]
PESTICIDE_BASE = saved_data["PESTICIDE_BASE"]
PESTICIDE_TYPE = saved_data["PESTICIDE_TYPE"]

DEFAULT_FLOW_LPH_PER_HA = 2000  # liters/hour per hectare example

def encode_inputs(crop, soil, area_ha, season, temp_c, humidity, precip_mm):
    crop_v = CROP_MAP.get(crop.lower(), 0)
    soil_v = SOIL_MAP.get(soil.lower(), 0)
    season_v = SEASON_MAP.get(season.lower(), 0)
    return np.array([[crop_v, soil_v, season_v, float(area_ha), float(temp_c), float(humidity), float(precip_mm)]])

def fetch_weather_openweathermap(city, api_key):
    try:
        params = {"q": city, "appid": api_key, "units": "metric"}
        r = requests.get("https://api.openweathermap.org/data/2.5/weather", params=params, timeout=8)
        r.raise_for_status()
        data = r.json()
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        rain_mm = float(data.get("rain", {}).get("1h", 0.0))
        return {"temp_c": temp, "humidity": humidity, "precip_mm": rain_mm}
    except Exception:
        return None

def generate_temp_graph(city_name, temp_c):
    # Simple 7-day trend (mocked)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    temps = [temp_c] * 7  # same temp for demo

    plt.figure(figsize=(6,3))
    plt.plot(days, temps, marker='o', color='orange')
    plt.title(f"Temperature Trend for {city_name}")
    plt.xlabel("Day")
    plt.ylabel("Temperature (°C)")
    plt.tight_layout()

    img = io.BytesIO()
    plt.savefig(img, format='png')
    plt.close()
    img.seek(0)
    graph_url = base64.b64encode(img.getvalue()).decode()
    return 'data:image/png;base64,' + graph_url

# Landing Page
@app.route("/")
def landing():
    return render_template("landing.html")

# Prediction Form + Result
@app.route("/predict", methods=["GET", "POST"])
def predict():
    if request.method == "POST":
        crop = request.form.get("crop", "").strip()
        soil = request.form.get("soil", "").strip()
        area = request.form.get("area", "").strip()
        city = request.form.get("city", "").strip()
        season = request.form.get("season", "").strip()

        manual_temp = request.form.get("manual_temp", "").strip()
        manual_humidity = request.form.get("manual_humidity", "").strip()
        manual_precip = request.form.get("manual_precip", "").strip()
        use_manual = request.form.get("use_manual", "off") == "on"

        if not (crop and soil and area and season):
            flash("Please fill crop, soil, area and season fields.", "danger")
            return redirect(url_for("predict"))

        # Weather fetch
        weather = None
        owm_key = None
        if os.path.exists("owm_key.txt"):
            try:
                with open("owm_key.txt") as kf:
                    owm_key = kf.read().strip()
            except Exception:
                owm_key = None

        if not owm_key:
            owm_key = os.environ.get("OPENWEATHER_API_KEY", None)

        if not owm_key:
            owm_key = "273a0dfc86090f1f525e821da51572da"

        if not use_manual and city and owm_key:
            weather = fetch_weather_openweathermap(city, owm_key)

        if use_manual or weather is None:
            if not (manual_temp and manual_humidity and manual_precip):
                flash("No weather data available and manual inputs missing.", "danger")
                return redirect(url_for("predict"))
            try:
                temp_c = float(manual_temp)
                humidity = float(manual_humidity)
                precip_mm = float(manual_precip)
                weather = {"temp_c": temp_c, "humidity": humidity, "precip_mm": precip_mm}
            except ValueError:
                flash("Manual weather inputs must be numbers.", "danger")
                return redirect(url_for("predict"))

        # Encode features and predict irrigation
        features = encode_inputs(crop, soil, area, season, weather["temp_c"], weather["humidity"], weather["precip_mm"])
        pred_liters_per_day_per_ha = float(model.predict(features)[0])
        liters_per_day_total = pred_liters_per_day_per_ha * float(area)
        flow = DEFAULT_FLOW_LPH_PER_HA * float(area)
        hours_needed = liters_per_day_total / flow if flow > 0 else None

        # Pesticide calculation
        crop_key = CROP_MAP.get(crop.lower(), 0)
        pesticide_type = PESTICIDE_TYPE.get(crop_key, "Unknown")
        dose_per_ha = PESTICIDE_BASE.get(crop_key, 0)
        total_dose = dose_per_ha * float(area)

        # Generate temperature graph
        graph_url = generate_temp_graph(city if city else "Manual Input", weather["temp_c"])

        result = {
            "crop": crop,
            "soil": soil,
            "area_ha": area,
            "season": season,
            "city": city,
            "temp_c": weather["temp_c"],
            "humidity": weather["humidity"],
            "precip_mm": weather["precip_mm"],
            "pred_liters_per_day_per_ha": round(pred_liters_per_day_per_ha, 2),
            "liters_per_day_total": round(liters_per_day_total, 2),
            "recommended_hours_per_day": round(hours_needed, 2) if hours_needed else None,
            "flow_lph_per_ha_example": DEFAULT_FLOW_LPH_PER_HA,
            "pesticide_type": pesticide_type,
            "dose_per_ha": round(dose_per_ha, 2),
            "total_dose": round(total_dose, 2),
            "temp_graph": graph_url
        }

        return render_template("result.html", result=result)

    # GET → show input form
    return render_template(
        "index.html",
        crops=list(CROP_MAP.keys()),
        soils=list(SOIL_MAP.keys()),
        seasons=list(SEASON_MAP.keys())
    )

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
