require("dotenv").config();

const express = require("express");
const http = require("http");
const WebSocket = require("ws");

const pool = require("./db");
const orderRoutes = require("./routes/orders");

const app = express();

const server = http.createServer(app);

const wss = new WebSocket.Server({
  server,
});

app.set("wss", wss);

wss.on("connection", (ws) => {
  console.log("WebSocket client connected");

  ws.send(
    JSON.stringify({
      message: "Connected to Order ETA server",
    })
  );
});

app.use(express.json());

app.use("/orders", orderRoutes);

app.get("/health", async (req, res) => {
  try {

    await pool.query("SELECT NOW()");

    res.json({
      status: "ok",
      database: "connected",
    });

  } catch (err) {

    res.status(500).json({
      status: "error",
      database: "disconnected",
    });

  }
});

const PORT = process.env.PORT || 3000;

server.listen(PORT, () => {
  console.log(`Express server running on port ${PORT}`);
});