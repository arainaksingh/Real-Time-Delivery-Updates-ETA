from pathlib import Path
import re

import pandas as pd
from catboost import CatBoostRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

DATA_PATH = "data/raw/restaurant_orders.csv"
MODEL_PATH = "models/prep_time_catboost_model.cbm"

df = pd.read_csv(DATA_PATH)

# Keep valid completed orders with a known preparation duration.
df = df[
    (df["Order Status"] == "Delivered")
    & df["KPT duration (minutes)"].notna()
].copy()

# Turn "3km" into 3.0.
df["distance_km"] = (
    df["Distance"].astype(str).str.extract(r"([\d.]+)")[0].astype(float)
)

df["order_placed_at"] = pd.to_datetime(
    df["Order Placed At"],
    format="%I:%M %p, %B %d %Y",
    errors="coerce",
)

df = df[df["order_placed_at"].notna()].copy()

df["order_hour"] = df["order_placed_at"].dt.hour
df["order_day_of_week"] = df["order_placed_at"].dt.dayofweek
df["is_rush_hour"] = df["order_hour"].isin([12, 13, 19, 20, 21]).astype(int)

def item_count(items):
    matches = re.findall(r"(\d+)\s*x", str(items))
    return sum(int(match) for match in matches) if matches else 1

df["item_count"] = df["Items in order"].apply(item_count)

features = [
    "Restaurant ID",
    "Restaurant name",
    "Subzone",
    "City",
    "Delivery",
    "distance_km",
    "item_count",
    "Bill subtotal",
    "Packaging charges",
    "Restaurant discount (Promo)",
    "Restaurant discount (Flat offs, Freebies & others)",
    "Gold discount",
    "Brand pack discount",
    "Total",
    "order_hour",
    "order_day_of_week",
    "is_rush_hour",
]

target = "KPT duration (minutes)"

categorical_features = [
    "Restaurant ID",
    "Restaurant name",
    "Subzone",
    "City",
    "Delivery",
]

for column in categorical_features:
    df[column] = df[column].fillna("Unknown").astype(str)

# Train on older orders and test on newer orders.
df = df.sort_values("order_placed_at").reset_index(drop=True)
split_index = int(len(df) * 0.8)

X_train = df[features].iloc[:split_index]
X_test = df[features].iloc[split_index:]
y_train = df[target].iloc[:split_index]
y_test = df[target].iloc[split_index:]

model = CatBoostRegressor(
    loss_function="RMSE",
    eval_metric="MAE",
    iterations=500,
    learning_rate=0.06,
    depth=7,
    l2_leaf_reg=5,
    random_seed=42,
    thread_count=-1,
    od_type="Iter",
    od_wait=50,
    verbose=50,
)

model.fit(
    X_train,
    y_train,
    cat_features=categorical_features,
    eval_set=(X_test, y_test),
    early_stopping_rounds=50,
)

predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
rmse = mean_squared_error(y_test, predictions) ** 0.5
r2 = r2_score(y_test, predictions)

Path("models").mkdir(exist_ok=True)
model.save_model(MODEL_PATH)

print("\nCatBoost prep-model results")
print(f"Training rows: {len(X_train)}")
print(f"Test rows: {len(X_test)}")
print(f"MAE: {mae:.2f} minutes")
print(f"RMSE: {rmse:.2f} minutes")
print(f"R²: {r2:.3f}")
print(f"Model saved to: {MODEL_PATH}")