# Real-Time Food Delivery ETA Prediction System

A real-time backend system that predicts food delivery ETAs by combining restaurant preparation time and rider delivery time using Machine Learning. The system integrates a Node.js backend, FastAPI ML microservice, PostgreSQL, and WebSockets to provide live order tracking and ETA updates.

## Features

- Create and manage food delivery orders
- Predict restaurant preparation time using CatBoost
- Predict rider delivery time using CatBoost
- Compute end-to-end ETA by combining both predictions
- Broadcast live order status updates using WebSockets
- Maintain complete order status history
- Store ML prediction history for each order

---

## 🏗️ Tech Stack

### Backend
- Node.js
- Express.js

### Machine Learning
- FastAPI
- CatBoost
- Python

### Database
- PostgreSQL

### Real-Time Communication
- WebSockets (`ws`)

---

## 📂 Project Structure

```
Real-Time-Delivery-Updates-ETA/
│
├── backend/
│   ├── controllers/
│   │   └── ordersController.js
│   ├── routes/
│   │   └── orders.js
│   ├── services/
│   │   └── mlService.js
│   ├── db.js
│   ├── server.js
│   ├── package.json
│   ├── package-lock.json
│   └── .env.example
│
├── ml_service/
│   ├── main.py
│   ├── requirements.txt
│   └── models/
│       ├── prep_catboost_model.cbm
│       └── delivery_catboost_model.cbm
│
├── data/
│   ├── prep_dataset.csv
│   └── delivery_dataset.csv
│
│
├── generate_data.py
├── train_prep.py
├── train_delivery.py
├── predict_prep.py
├── predict_delivery.py
```

---

## ⚙️ System Architecture

```
                Client
                   │
                   ▼
           Express Backend
                   │
        ┌──────────┼──────────┐
        ▼                     ▼
   FastAPI ML           PostgreSQL
        │
        ▼
 CatBoost Models
 (Prep + Delivery)
        │
        ▼
   ETA Prediction
        │
        ▼
 WebSocket Broadcast
```
---

## 📌 REST APIs

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/orders` | Create a new order |
| PATCH | `/orders/:id/status` | Update order status |
| GET | `/orders/:id` | Fetch order details |
| GET | `/orders/:id/history` | Fetch order status history |

---

## 🗄️ Database Tables

- `orders`
- `order_status_history`
- `order_predictions`

---

## Output: 
<br>
<br>
1. Creating a new order triggers the preparation time prediction model, returning the estimated preparation duration for the restaurant.
<br>
<br>
<img width="789" height="409" alt="Screenshot 2026-07-24 at 1 07 21 PM" src="https://github.com/user-attachments/assets/2f1ae703-d455-44c5-bed1-779d76ba4eea" />
<br>
<br>
2.Updating an order to OUT_FOR_DELIVERY invokes the delivery prediction model and computes the final end-to-end ETA.
<br>
<br>
<img width="780" height="340" alt="Screenshot 2026-07-24 at 1 12 29 PM" src="https://github.com/user-attachments/assets/ab06ffdc-526b-4763-bc4c-810862e5006e" />
<br>
<br>
3.Connected clients receive real-time order status and ETA updates instantly through WebSocket events without client-side polling.
<br>
<br>
<img width="574" height="96" alt="Screenshot 2026-07-24 at 1 15 01 PM" src="https://github.com/user-attachments/assets/9cfe226c-3d09-4bf9-9476-be4c0612e08f" />
<br>
<br>
4.PostgreSQL stores the complete order lifecycle along with predicted preparation, delivery, and total ETA values for persistent tracking.
<br>
<br>
<img width="725" height="178" alt="Screenshot 2026-07-24 at 1 17 56 PM" src="https://github.com/user-attachments/assets/541248fc-31d3-47f0-948e-c499502cd371" />
<br>
<br>
5.FastAPI exposes REST endpoints for preparation, delivery, and combined ETA prediction using trained CatBoost machine learning models.
<br>
<br>
<img width="1336" height="389" alt="Screenshot 2026-07-24 at 1 18 45 PM" src="https://github.com/user-attachments/assets/909b7312-8e74-49c8-b141-b743b02635c9" />



