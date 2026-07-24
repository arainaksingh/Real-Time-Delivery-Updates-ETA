from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
ROWS = 5000

restaurant_avg_prep = rng.uniform(10, 30, ROWS)
distance_km = rng.uniform(1, 12, ROWS)
order_hour = rng.integers(8, 23, ROWS)
day_of_week = rng.integers(0, 7, ROWS)  # 0 = Monday
courier_availability = rng.uniform(0.3, 1.0, ROWS)
confirmation_minutes = rng.uniform(1, 8, ROWS)

# Rush periods and weekends generally take longer.
is_rush_hour = np.isin(order_hour, [12, 13, 19, 20, 21]).astype(int)
is_weekend = np.isin(day_of_week, [5, 6]).astype(int)

# This is the realistic relationship that the future model will learn.
actual_delivery_minutes = (
    confirmation_minutes
    + restaurant_avg_prep
    + (distance_km * 3.2)
    + (is_rush_hour * 6)
    + (is_weekend * 2)
    + ((1 - courier_availability) * 12)
    + rng.normal(0, 3, ROWS)  # real-world unpredictability
)

actual_delivery_minutes = np.clip(actual_delivery_minutes, 12, None)

orders = pd.DataFrame(
    {
        "order_id": [f"ORD-{i:05d}" for i in range(1, ROWS + 1)],
        "distance_km": distance_km.round(2),
        "order_hour": order_hour,
        "day_of_week": day_of_week,
        "restaurant_avg_prep_minutes": restaurant_avg_prep.round(2),
        "confirmation_minutes": confirmation_minutes.round(2),
        "courier_availability": courier_availability.round(2),
        "actual_delivery_minutes": actual_delivery_minutes.round(2),
    }
)

output_dir = Path("data")
output_dir.mkdir(exist_ok=True)

output_path = output_dir / "historical_orders.csv"
orders.to_csv(output_path, index=False)

print(f"Created {len(orders)} simulated completed orders.")
print(f"Saved dataset to: {output_path}")
print()
print(orders.head().to_string(index=False))