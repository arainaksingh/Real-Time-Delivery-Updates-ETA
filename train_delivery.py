from pathlib import Path

import pandas as pd
from catboost import CatBoostRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

DATA_PATH = "data/raw/delivery_orders.csv"
MODEL_PATH = "models/delivery_time_catboost_v2_model.cbm"

df = pd.read_csv(DATA_PATH)

for column in ["pickup_time", "delivered_time"]:
    df[column] = pd.to_datetime(df[column], errors="coerce")

df = df[
    (df["cancelled"] == 0)
    & df["pickup_time"].notna()
    & df["delivered_time"].notna()
].copy()

df["delivery_minutes"] = (
    (df["delivered_time"] - df["pickup_time"]).dt.total_seconds() / 60
)

df = df[
    (df["delivery_minutes"] > 0)
    & (df["delivery_minutes"] <= 180)
].copy()

# Sort first: every historical value below uses only earlier deliveries.
df = df.sort_values("pickup_time").reset_index(drop=True)

df["pickup_hour"] = df["pickup_time"].dt.hour
df["pickup_day_of_week"] = df["pickup_time"].dt.dayofweek

# Rider history before this order — never use the current order's actual outcome.
df["rider_previous_delivery_count"] = df.groupby("rider_id").cumcount()

df["rider_historical_avg_minutes"] = (
    df.groupby("rider_id")["delivery_minutes"]
    .transform(lambda values: values.shift().expanding(min_periods=1).mean())
)

df["rider_last_10_avg_minutes"] = (
    df.groupby("rider_id")["delivery_minutes"]
    .transform(lambda values: values.shift().rolling(10, min_periods=1).mean())
)

# Fallback for riders with no past deliveries: prior global delivery average.
df["prior_global_avg_minutes"] = (
    df["delivery_minutes"].shift().expanding(min_periods=1).mean()
)

for column in ["rider_historical_avg_minutes", "rider_last_10_avg_minutes"]:
    df[column] = df[column].fillna(df["prior_global_avg_minutes"]).fillna(30.0)

features = [
    "rider_id",
    "first_mile_distance",
    "last_mile_distance",
    "alloted_orders",
    "delivered_orders",
    "undelivered_orders",
    "lifetime_order_count",
    "reassigned_order",
    "reassignment_method",
    "reassignment_reason",
    "session_time",
    "pickup_hour",
    "pickup_day_of_week",
    "rider_previous_delivery_count",
    "rider_historical_avg_minutes",
    "rider_last_10_avg_minutes",
]

target = "delivery_minutes"

categorical_features = [
    "rider_id",
    "reassignment_method",
    "reassignment_reason",
]

for column in categorical_features:
    df[column] = df[column].fillna("Unknown").astype(str)

# Train on old deliveries, test on newer deliveries.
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
    depth=8,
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

print("\nCatBoost v2 delivery-model results")
print(f"Training rows: {len(X_train)}")
print(f"Test rows: {len(X_test)}")
print(f"MAE: {mae:.2f} minutes")
print(f"RMSE: {rmse:.2f} minutes")
print(f"R²: {r2:.3f}")
print(f"Model saved to: {MODEL_PATH}")