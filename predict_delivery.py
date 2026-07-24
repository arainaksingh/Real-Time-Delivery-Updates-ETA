import pandas as pd
from catboost import CatBoostRegressor

DATA_PATH = "data/raw/delivery_orders.csv"
MODEL_PATH = "models/delivery_time_catboost_v2_model.cbm"
ORDER_ID = 556753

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

# These steps exactly match v2 training feature generation.
df = df.sort_values("pickup_time").reset_index(drop=True)

df["pickup_hour"] = df["pickup_time"].dt.hour
df["pickup_day_of_week"] = df["pickup_time"].dt.dayofweek

df["rider_previous_delivery_count"] = df.groupby("rider_id").cumcount()

df["rider_historical_avg_minutes"] = (
    df.groupby("rider_id")["delivery_minutes"]
    .transform(lambda values: values.shift().expanding(min_periods=1).mean())
)

df["rider_last_10_avg_minutes"] = (
    df.groupby("rider_id")["delivery_minutes"]
    .transform(lambda values: values.shift().rolling(10, min_periods=1).mean())
)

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

for column in ["rider_id", "reassignment_method", "reassignment_reason"]:
    df[column] = df[column].fillna("Unknown").astype(str)

order = df[df["order_id"] == ORDER_ID].iloc[0]
input_df = pd.DataFrame([order[features]])

model = CatBoostRegressor()
model.load_model(MODEL_PATH)

prediction = model.predict(input_df)[0]
actual = order["delivery_minutes"]

print("CatBoost v2 delivery-time prediction")
print(f"Order ID: {ORDER_ID}")
print(f"Predicted delivery time: {prediction:.2f} minutes")
print(f"Actual delivery time: {actual:.2f} minutes")
print(f"Absolute error: {abs(prediction - actual):.2f} minutes")