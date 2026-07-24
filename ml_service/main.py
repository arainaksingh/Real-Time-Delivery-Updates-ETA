from pathlib import Path

import pandas as pd
from catboost import CatBoostRegressor
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Order ETA ML Service")

BASE_DIR = Path(__file__).resolve().parent.parent

prep_model = CatBoostRegressor()
prep_model.load_model(BASE_DIR / "models/prep_time_catboost_model.cbm")

delivery_model = CatBoostRegressor()
delivery_model.load_model(BASE_DIR / "models/delivery_time_catboost_v2_model.cbm")

PREP_FEATURES = [
    "Restaurant ID", "Restaurant name", "Subzone", "City", "Delivery",
    "distance_km", "item_count", "Bill subtotal", "Packaging charges",
    "Restaurant discount (Promo)",
    "Restaurant discount (Flat offs, Freebies & others)",
    "Gold discount", "Brand pack discount", "Total",
    "order_hour", "order_day_of_week", "is_rush_hour",
]

DELIVERY_FEATURES = [
    "rider_id", "first_mile_distance", "last_mile_distance",
    "alloted_orders", "delivered_orders", "undelivered_orders",
    "lifetime_order_count", "reassigned_order",
    "reassignment_method", "reassignment_reason", "session_time",
    "pickup_hour", "pickup_day_of_week",
    "rider_previous_delivery_count",
    "rider_historical_avg_minutes",
    "rider_last_10_avg_minutes",
]

PREP_CATEGORIES = [
    "Restaurant ID", "Restaurant name", "Subzone", "City", "Delivery",
]

DELIVERY_CATEGORIES = [
    "rider_id", "reassignment_method", "reassignment_reason",
]


def make_input(payload, features, categories):
    missing = [field for field in features if field not in payload]
    if missing:
        raise HTTPException(400, f"Missing fields: {', '.join(missing)}")

    frame = pd.DataFrame([{field: payload[field] for field in features}])

    for field in categories:
        frame[field] = frame[field].fillna("Unknown").astype(str)

    return frame


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict/prep")
def predict_prep(payload: dict):
    frame = make_input(payload, PREP_FEATURES, PREP_CATEGORIES)
    minutes = float(prep_model.predict(frame)[0])

    return {
        "model": "prep-catboost",
        "predictedPrepMinutes": round(minutes, 2),
    }


@app.post("/predict/delivery")
def predict_delivery(payload: dict):
    frame = make_input(payload, DELIVERY_FEATURES, DELIVERY_CATEGORIES)
    minutes = float(delivery_model.predict(frame)[0])

    return {
        "model": "delivery-catboost-v2",
        "predictedDeliveryMinutes": round(minutes, 2),
    }

@app.post("/predict/eta")
def predict_eta(payload: dict):
    if "prep" not in payload or "delivery" not in payload:
        raise HTTPException(
            status_code=400,
            detail="Payload must contain 'prep' and 'delivery' sections."
        )

    prep_frame = make_input(
        payload["prep"],
        PREP_FEATURES,
        PREP_CATEGORIES,
    )

    delivery_frame = make_input(
        payload["delivery"],
        DELIVERY_FEATURES,
        DELIVERY_CATEGORIES,
    )

    prep_minutes = float(prep_model.predict(prep_frame)[0])
    delivery_minutes = float(delivery_model.predict(delivery_frame)[0])

    total = prep_minutes + delivery_minutes

    return {
        "predictedPrepMinutes": round(prep_minutes, 2),
        "predictedDeliveryMinutes": round(delivery_minutes, 2),
        "predictedTotalETAMinutes": round(total, 2),
    }