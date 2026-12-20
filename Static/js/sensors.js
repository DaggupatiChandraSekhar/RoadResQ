/* =========================================
   ROADRESQ - SMARTPHONE SENSOR COLLECTION
   Accelerometer + Gyroscope
========================================= */

const SENSOR_CONFIG = {
    endpoint: "/api/sensor-batches",
    batchWindowMs: 1000
};

let sensorReadings = [];
let sensorTimer = null;
let monitoringActive = false;
let batchNumber = 0;
let sessionId = null;
let sendingBatch = false;

// Convert degrees/second to radians/second
function degreesToRadians(value) {
    if (value === null || value === undefined) {
        return null;
    }

    return value * Math.PI / 180;
}

// Collect smartphone motion sensor readings
function collectSensorData(event) {

    if (!monitoringActive) return;

    const acceleration = event.acceleration;
    const accelerationGravity =
        event.accelerationIncludingGravity;

    const rotation = event.rotationRate;

    // Prefer acceleration without gravity
    const selectedAcceleration =
        acceleration &&
        acceleration.x !== null &&
        acceleration.y !== null &&
        acceleration.z !== null
            ? acceleration
            : accelerationGravity;

    if (!selectedAcceleration || !rotation) return;

    const ax = selectedAcceleration.x;
    const ay = selectedAcceleration.y;
    const az = selectedAcceleration.z;

    const gx = degreesToRadians(rotation.beta);
    const gy = degreesToRadians(rotation.gamma);
    const gz = degreesToRadians(rotation.alpha);

    // Ignore incomplete readings
    if (![ax, ay, az, gx, gy, gz].every(
        value => Number.isFinite(value)
    )) {
        return;
    }

    // Store one complete sensor reading
    sensorReadings.push({

        timestamp_ms: Date.now(),

        acceleration: {
            x: ax,
            y: ay,
            z: az
        },

        gyroscope: {
            x: gx,
            y: gy,
            z: gz
        },

        acceleration_includes_gravity:
            selectedAcceleration === accelerationGravity

    });
}


// Send collected readings in batches
async function sendSensorBatch() {

    if (sensorReadings.length === 0 || sendingBatch) {
        return;
    }

    sendingBatch = true;

    const currentBatch = sensorReadings;
    sensorReadings = [];

    const firstTime = currentBatch[0].timestamp_ms;
    const lastTime =
        currentBatch[currentBatch.length - 1].timestamp_ms;

    const elapsedSeconds = Math.max(
        (lastTime - firstTime) / 1000,
        0.001
    );

    const payload = {

        session_id: sessionId,

        batch_id: `batch-${batchNumber + 1}`,

        sampling_rate_hz:
            currentBatch.length / elapsedSeconds,

        duration_ms: SENSOR_CONFIG.batchWindowMs,

        units: {
            acceleration: "m/s^2",
            gyroscope: "rad/s",
            timestamp: "unix_epoch_ms"
        },

        readings: currentBatch

    };

    try {

        const response = await fetch(
            SENSOR_CONFIG.endpoint,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(payload)
            }
        );

        if (!response.ok) {
            throw new Error(
                `HTTP error: ${response.status}`
            );
        }

        batchNumber++;

        console.log(
            "Sensor batch successfully sent:",
            payload
        );

    } catch (error) {

        console.error(
            "Sensor batch transmission failed:",
            error
        );

        // Retain failed readings for the next attempt
        sensorReadings = [
            ...currentBatch,
            ...sensorReadings
        ];

    } finally {
        sendingBatch = false;
    }
}


// Start continuous sensor monitoring
async function startSensorMonitoring() {

    if (monitoringActive) return;

    if (!("DeviceMotionEvent" in window)) {
        throw new Error(
            "Device motion sensors are not supported."
        );
    }

    // Request permission on supported iOS devices
    if (
        typeof DeviceMotionEvent.requestPermission ===
        "function"
    ) {

        const permission =
            await DeviceMotionEvent.requestPermission();

        if (permission !== "granted") {
            throw new Error(
                "Motion sensor permission denied."
            );
        }
    }

    sensorReadings = [];
    batchNumber = 0;
    sessionId = crypto.randomUUID();

    monitoringActive = true;

    window.addEventListener(
        "devicemotion",
        collectSensorData
    );

    sensorTimer = setInterval(
        sendSensorBatch,
        SENSOR_CONFIG.batchWindowMs
    );

    console.log("RoadResQ sensor monitoring started.");
}


// Stop sensor monitoring
async function stopSensorMonitoring() {

    if (!monitoringActive) return;

    monitoringActive = false;

    window.removeEventListener(
        "devicemotion",
        collectSensorData
    );

    clearInterval(sensorTimer);

    sensorTimer = null;

    // Send remaining readings
    await sendSensorBatch();

    console.log("RoadResQ sensor monitoring stopped.");
}