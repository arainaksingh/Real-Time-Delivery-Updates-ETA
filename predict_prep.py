import pandas as pd
from catboost import CatBoostRegressor

MODEL_PATH = "models/prep_time_catboost_model.cbm"

model = CatBoostRegressor()
model.load_model(MODEL_PATH)

new_order = {
    "Restaurant ID": "20320607",
    "Restaurant name": "Swaad",
    "Subzone": "Sector 4",
    "City": "Delhi NCR",
    "Delivery": "Zomato Delivery",
    "distance_km": 3.0,
    "item_count": 1,
    "Bill subtotal": 715.0,
    "Packaging charges": 31.75,
    "Restaurant discount (Promo)": 80.0,
    "Restaurant discount (Flat offs, Freebies & others)": 0.0,
    "Gold discount": 0.0,
    "Brand pack discount": 0.0,
    "Total": 666.75,
    "order_hour": 23,
    "order_day_of_week": 1,
    "is_rush_hour": 0,
}

input_df = pd.DataFrame([new_order])

prediction = model.predict(input_df)[0]
actual = 18.35

print("CatBoost preparation-time prediction")
print(f"Predicted KPT: {prediction:.2f} minutes")
print(f"Actual KPT: {actual:.2f} minutes")
print(f"Absolute error: {abs(prediction - actual):.2f} minutes")