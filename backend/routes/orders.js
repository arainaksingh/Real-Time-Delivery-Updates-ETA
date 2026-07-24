const express = require("express");
const router = express.Router();

const controller = require("../controllers/ordersController");

router.post("/", controller.createOrder);

router.patch("/:id/status", controller.updateOrderStatus);

router.get("/:id/history", controller.getOrderHistory);

router.get("/:id", controller.getOrder);

console.log(
  router.stack
    .filter(layer => layer.route)
    .map(layer => ({
      path: layer.route.path,
      methods: layer.route.methods,
    }))
);

module.exports = router;