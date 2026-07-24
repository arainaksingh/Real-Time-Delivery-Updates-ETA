const pool = require("../db");
const { v4: uuidv4 } = require("uuid");
const { predictPrep, predictDelivery } = require("../services/mlService");
const WebSocket = require("ws");

async function createOrder(req, res) {
  try {
    const order = req.body;
    const orderId = uuidv4();

    const prediction = await predictPrep(order);
    const prepMinutes = prediction.predictedPrepMinutes;

    await pool.query(
      `INSERT INTO orders
      (id, restaurant_id, rider_id, status, predicted_prep_minutes)
      VALUES ($1,$2,$3,$4,$5)`,
      [
        orderId,
        order.restaurant_id,
        order.rider_id,
        "PLACED",
        prepMinutes,
      ]
    );

    await pool.query(
      `INSERT INTO order_status_history
      (order_id, status)
      VALUES($1,$2)`,
      [orderId, "PLACED"]
    );

    await pool.query(
      `INSERT INTO order_predictions
      (order_id, model_type, prediction_minutes)
      VALUES($1,$2,$3)`,
      [orderId, "prep", prepMinutes]
    );

    res.status(201).json({
      orderId,
      status: "PLACED",
      predictedPrepMinutes: prepMinutes,
    });

  } catch (err) {
    console.error(err);
    res.status(500).json({
      error: err.message,
    });
  }
}

async function updateOrderStatus(req, res) {
  try {

    const { id } = req.params;
    const { status, ...deliveryData } = req.body;

    let predictedDeliveryMinutes = null;
    let predictedTotalEtaMinutes = null;

    if (status === "OUT_FOR_DELIVERY") {

      const prediction = await predictDelivery(deliveryData);

      predictedDeliveryMinutes =
        prediction.predictedDeliveryMinutes;

      const result = await pool.query(
        `SELECT predicted_prep_minutes
         FROM orders
         WHERE id=$1`,
        [id]
      );

      const prepMinutes =
        Number(result.rows[0].predicted_prep_minutes);

      predictedTotalEtaMinutes =
        prepMinutes + predictedDeliveryMinutes;

      await pool.query(
        `UPDATE orders
         SET status=$1,
             predicted_delivery_minutes=$2,
             predicted_total_eta_minutes=$3
         WHERE id=$4`,
        [
          status,
          predictedDeliveryMinutes,
          predictedTotalEtaMinutes,
          id,
        ]
      );

      await pool.query(
        `INSERT INTO order_predictions
        (order_id, model_type, prediction_minutes)
        VALUES($1,$2,$3)`,
        [
          id,
          "delivery",
          predictedDeliveryMinutes,
        ]
      );

    } else {

      await pool.query(
        `UPDATE orders
         SET status=$1
         WHERE id=$2`,
        [status, id]
      );

    }

    await pool.query(
      `INSERT INTO order_status_history
      (order_id,status)
      VALUES($1,$2)`,
      [id, status]
    );

    // ============================
    // WebSocket Broadcast
    // ============================

    const wss = req.app.get("wss");

    if (wss) {

      const payload = JSON.stringify({
        type: "order.updated",
        orderId: id,
        status,
        predictedDeliveryMinutes,
        predictedTotalEtaMinutes,
      });

      wss.clients.forEach((client) => {
        if (client.readyState === WebSocket.OPEN) {
          client.send(payload);
        }
      });

    }

    // ============================

    res.json({
      orderId: id,
      status,
      predictedDeliveryMinutes,
      predictedTotalEtaMinutes,
    });

  } catch (err) {
    console.error(err);

    res.status(500).json({
      error: err.message,
    });
  }
}

async function getOrder(req, res) {
  try {

    const { id } = req.params;

    const result = await pool.query(
      `SELECT * FROM orders WHERE id=$1`,
      [id]
    );

    if (result.rows.length === 0) {
      return res.status(404).json({
        error: "Order not found",
      });
    }

    res.json(result.rows[0]);

  } catch (err) {
    console.error(err);

    res.status(500).json({
      error: err.message,
    });
  }
}

async function getOrderHistory(req, res) {
  try {

    const { id } = req.params;

    const result = await pool.query(
      `SELECT status, created_at
       FROM order_status_history
       WHERE order_id=$1
       ORDER BY created_at`,
      [id]
    );

    res.json(result.rows);

  } catch (err) {
    console.error(err);

    res.status(500).json({
      error: err.message,
    });
  }
}

module.exports = {
  createOrder,
  updateOrderStatus,
  getOrder,
  getOrderHistory,
};