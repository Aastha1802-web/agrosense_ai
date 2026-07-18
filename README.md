# 🌱 AgroSenseAI — Intelligent Irrigation & Crop Advisory System

## 🚜 Problem
Farmers often overuse water and apply pesticides without scientific guidance. This leads to:
- Wastage of water resources 💧
- Soil degradation and reduced crop yield 🌾
- Economic losses for small and medium-scale farmers 💰

## 💡 Solution
**AgroSenseAI** is a smart software-based system that predicts **irrigation requirements** and recommends **pesticide type & dosage** based on crop, soil type, season, and area.  
It uses AI + weather data to make smarter agricultural decisions for farmers.

## ⚙️ Tech Stack
- **Frontend:** HTML, CSS (Bootstrap + Tailwind)
- **Backend:** Flask (Python)
- **Machine Learning:** Scikit-learn (RandomForest)
- **Data Handling:** NumPy, Pandas
- **API Integration:** OpenWeatherMap (for weather-based irrigation tuning)

## 🧠 How It Works
1. User selects crop, soil type, season, and field area.  
2. The trained ML model predicts irrigation amount.  
3. The system calculates pesticide dose and type based on input area.  
4. Optional: integrates with OpenWeather API for real-time weather adjustments.  
5. Results are shown in a user-friendly web interface.

## 🧩 Features
- 🌾 Crop & soil-based irrigation prediction
- 🧪 Smart pesticide recommendation
- ☁️ Real-time weather integration (optional)
- 🧠 Machine Learning powered engine
- 💻 User-friendly web UI

## 🧰 Installation & Setup
1. Clone or unzip the project:
   ```bash
   git clone https://github.com/yourusername/agrosenseai.git
   cd agrosenseai
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. (Optional) Recreate the ML model:
   ```bash
   python train_model.py
   ```
4. Run the app:
   ```bash
   python app.py
   ```
5. Open the browser and visit:
   ```
   http://localhost:5000
   ```

## ⚠️ Disclaimer
This is a **prototype project** created for educational and hackathon purposes.  
Pesticide data and irrigation predictions are synthetic and **must not** be used for real farming without expert validation.

## 🚀 Future Scope
- Collect real crop and soil data for retraining models.  
- Add mobile app support and offline mode.  
- Expand to disease detection via image analysis.  
- Integrate IoT-based sensors for soil moisture tracking.

## 👥 Team
Team Name: **AgroInnovators**  
Members: [Add your team names here]

---
**AgroSenseAI** — Empowering Farmers with Artificial Intelligence 🌿
