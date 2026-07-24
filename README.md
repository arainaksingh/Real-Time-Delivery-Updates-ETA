# 🚀 Real-Time Food Delivery ETA Prediction System

A real-time backend system that predicts food delivery ETAs by combining restaurant preparation time and rider delivery time using Machine Learning. The system integrates a Node.js backend, FastAPI ML microservice, PostgreSQL, and WebSockets to provide live order tracking and ETA updates.

## ✨ Features

- 📦 Create and manage food delivery orders
- 🤖 Predict restaurant preparation time using CatBoost
- 🚴 Predict rider delivery time using CatBoost
- ⏱️ Compute end-to-end ETA by combining both predictions
- 📡 Broadcast live order status updates using WebSockets
- 🗃️ Maintain complete order status history
- 📊 Store ML prediction history for each order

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
P2/
│
├── backend/
│   ├── controllers/
│   ├── routes/
│   ├── services/
│   ├── server.js
│   ├── db.js
│   └── package.json
│
└── ml_service/
    ├── main.py
    ├── models/
    └── requirements.txt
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

## 🔄 Request Flow

### Create Order

```
Client
   │
POST /orders
   │
   ▼
Express Controller
   │
   ▼
FastAPI (Prep Model)
   │
   ▼
Prediction
   │
   ▼
PostgreSQL
   │
   ▼
Response
```

### Update Order

```
PATCH /orders/:id/status
        │
        ▼
Delivery Prediction
        │
        ▼
Update Database
        │
        ▼
Broadcast WebSocket Event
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

## 🚀 Running the Project

### Clone Repository

```bash
git clone <repository-url>
cd P2
```

### Backend

```bash
cd backend
npm install
npm run dev
```

### ML Service

```bash
cd ml_service
pip install -r requirements.txt
uvicorn main:app --reload
```

### PostgreSQL

Create the required database and tables.

Update the `.env` file with your PostgreSQL credentials.

---

## 🧪 Sample API

### Create Order

```http
POST /orders
```

Response

```json
{
  "orderId": "...",
  "status": "PLACED",
  "predictedPrepMinutes": 17.81
}
```

---

### Update Order

```http
PATCH /orders/:id/status
```

Response

```json
{
  "status": "OUT_FOR_DELIVERY",
  "predictedDeliveryMinutes": 17.7,
  "predictedTotalEtaMinutes": 35.51
}
```

---

## 📡 WebSocket Event

```json
{
  "type": "order.updated",
  "orderId": "...",
  "status": "OUT_FOR_DELIVERY",
  "predictedDeliveryMinutes": 17.7,
  "predictedTotalEtaMinutes": 35.51
}
```

---

## 🎯 Future Improvements

- Authentication & Authorization
- Docker Deployment
- Redis Caching
- Kubernetes Deployment
- CI/CD Pipeline
- Monitoring & Logging

---

## 👤 Author

**Araina Singh**