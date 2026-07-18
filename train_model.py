# train_model.py
"""
Synthetic training script that creates a RandomForest model and saves agro_model.pkl.
This prototype predicts both irrigation and pesticide dose.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
import pickle

# Mappings must match app.py
CROP_MAP = {"wheat": 0, "rice": 1, "maize": 2, "soybean": 3, "cotton": 4}
SOIL_MAP = {"sandy": 0, "loamy": 1, "clay": 2}
SEASON_MAP = {"rabi": 0, "kharif": 1, "summer": 2, "winter": 3}

PESTICIDE_BASE = {  # liters per ha (synthetic baseline)
    0: 1.0,  # wheat
    1: 1.5,  # rice
    2: 1.2,  # maize
    3: 0.8,  # soybean
    4: 1.3,  # cotton
}

PESTICIDE_TYPE = {  # mapping for crop to pesticide type
    0: "Fungicide A",
    1: "Insecticide B",
    2: "Herbicide C",
    3: "Fungicide D",
    4: "Insecticide E",
}

def sample_synthetic(n=2000, random_state=42):
    rng = np.random.RandomState(random_state)
    crops = rng.choice(list(CROP_MAP.values()), n)
    soils = rng.choice(list(SOIL_MAP.values()), n)
    seasons = rng.choice(list(SEASON_MAP.values()), n)
    areas = rng.uniform(0.1, 10.0, n)  # ha
    temps = rng.uniform(10, 35, n)  # deg C
    hums = rng.uniform(20, 100, n)  # %
    precs = rng.uniform(0, 10, n)  # mm

    # Synthetic irrigation liters per day per ha
    crop_base = np.array([6.0, 12.0, 8.0, 7.0, 9.0])
    base = crop_base[crops]
    season_adj = np.array([1.0, 1.3, 1.1, 0.9])[seasons]
    soil_adj = np.array([1.2, 1.0, 0.8])[soils]
    temp_effect = 0.05 * (temps - 20)
    hum_effect = -0.02 * (hums - 50)
    prec_effect = -0.5 * precs

    liters_per_day_per_ha = (base * season_adj * soil_adj) + temp_effect + hum_effect + prec_effect
    liters_per_day_per_ha = liters_per_day_per_ha * 100  # scale up
    liters_per_day_per_ha += rng.normal(0, 30, n)

    # Synthetic pesticide dose per ha
    pesticide_per_ha = np.array([PESTICIDE_BASE[c] for c in crops])
    pesticide_per_ha += rng.normal(0, 0.1, n)  # small noise
    total_pesticide = pesticide_per_ha * areas

    df = pd.DataFrame({
        "crop": crops,
        "soil": soils,
        "season": seasons,
        "area": areas,
        "temp": temps,
        "humidity": hums,
        "precip": precs,
        "liters_per_day_per_ha": liters_per_day_per_ha,
        "pesticide_type": [PESTICIDE_TYPE[c] for c in crops],
        "dose_per_ha": pesticide_per_ha,
        "total_dose": total_pesticide
    })
    return df

def train_and_save(path="agro_model.pkl"):
    df = sample_synthetic()
    # Features for irrigation model
    X = df[["crop","soil","season","area","temp","humidity","precip"]].values
    y = df["liters_per_day_per_ha"].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=7)

    model = RandomForestRegressor(n_estimators=100, random_state=7)
    model.fit(X_train, y_train)

    from sklearn.metrics import mean_absolute_error
    preds = model.predict(X_test)
    print("Irrigation MAE:", mean_absolute_error(y_test, preds))

    # Save model + mapping info
    saved_data = {
        "model": model,
        "CROP_MAP": CROP_MAP,
        "SOIL_MAP": SOIL_MAP,
        "SEASON_MAP": SEASON_MAP,
        "PESTICIDE_BASE": PESTICIDE_BASE,
        "PESTICIDE_TYPE": PESTICIDE_TYPE
    }

    with open(path, "wb") as f:
        pickle.dump(saved_data, f)
    print(f"Saved model and pesticide info to {path}")

if __name__ == "__main__":
    train_and_save()
