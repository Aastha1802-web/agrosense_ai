AgroSenseAI – Smart Irrigation & Pesticide Advisory (Flask Prototype)

Project Structure:
AgroSenseAI/
├─ app.py             : Flask application
├─ train_model.py     : Builds synthetic RandomForest model and saves agro_model.pkl
├─ agro_model.pkl     : Model file (irrigation + pesticide info)
├─ templates/
│   ├─ index.html     : Input form
│   └─ result.html    : Recommendations
├─ owm_key.txt        : (optional) OpenWeatherMap API key
├─ requirements.txt   : Python dependencies
└─ README.txt         : This file

Quick Start:

1. Setup virtual environment
   python -m venv venv
   # Linux/Mac
   source venv/bin/activate
   # Windows
   venv\Scripts\activate

2. Install dependencies
   pip install -r requirements.txt

3. Train demo model
   python train_model.py
   - Generates agro_model.pkl containing irrigation model, crop/soil/season mappings, and pesticide doses/types.
   ⚠️ Synthetic data; replace with real agricultural datasets for production.

4. (Optional) Add OpenWeatherMap API Key
   - Create owm_key.txt in project root with your key, OR
   - Set environment variable:
     export OPENWEATHER_API_KEY="your_key_here"   # Linux/Mac
     setx OPENWEATHER_API_KEY "your_key_here"     # Windows

5. Run the app
   python app.py
   - Visit http://localhost:5000

Features:
- Farm & Weather Input: Crop, soil, area, season; auto/manual weather data
- Irrigation Plan: Liters/day/ha, total water, recommended irrigation hours
- Pesticide Advisory: Type, dose per hectare, total farm dose
- Dark/Light Mode for easy viewing

Notes:
- Irrigation hours use example pump flow of 2000 L/hr per hectare. Adjust in app.py for your system.
- Replace synthetic RandomForest model with real data for accurate recommendations.

Dependencies:
- Python 3.9+
- Flask, scikit-learn, pandas, numpy, requests
Install via:
   pip install -r requirements.txt
