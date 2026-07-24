const axios = require("axios");

const ML_SERVICE = "http://127.0.0.1:8000";

async function predictPrep(data) {
    console.log("Calling FastAPI Prep...");

    const response = await axios.post(
        `${ML_SERVICE}/predict/prep`,
        data
    );

    return response.data;
}

async function predictDelivery(data) {
    console.log("Calling FastAPI Delivery...");

    const response = await axios.post(
        `${ML_SERVICE}/predict/delivery`,
        data
    );

    return response.data;
}

module.exports = {
    predictPrep,
    predictDelivery,
};