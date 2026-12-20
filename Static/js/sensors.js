
/* RoadResQ - Sensor Collection and Backend Integration */

const SENSOR_CONFIG = {
    endpoint: "/api/sensors/batch",
    batchWindowMs: 1000
};

let sensorReadings = [];
let sensorTimer = null;
let monitoringActive = false;
let sessionId = null;
let sendingBatch = false;
let currentLocation = null;

function degreesToRadians(value) {
    return value * Math.PI / 180;
}

function updateValue(id, value) {
    const element = document.getElementById(id);
    if (element && Number.isFinite(value)) {
        element.textContent = value.toFixed(2);
    }
}

function collectSensorData(event) {
    if (!monitoringActive) return;
    console.log("Motion event received:", event);
    const acceleration = event.acceleration;
    const fallback = event.accelerationIncludingGravity;
    const rotation = event.rotationRate;

    const selected =
        acceleration &&
            acceleration.x !== null &&
            acceleration.y !== null &&
            acceleration.z !== null
            ? acceleration
            : fallback;

    if (!selected || !rotation) return;

    const ax = selected.x;
    const ay = selected.y;
    const az = selected.z;

    const gx = degreesToRadians(rotation.beta);
    const gy = degreesToRadians(rotation.gamma);
    const gz = degreesToRadians(rotation.alpha);
    console.log("RAW SENSOR VALUES:", {
        acceleration: selected,
        rotation: rotation
    });

    console.log("PROCESSED SENSOR VALUES:", {
        ax, ay, az, gx, gy, gz
    });

    if (![ax, ay, az, gx, gy, gz].every(Number.isFinite)) {
        return;
    }

    updateValue("accX", ax);
    updateValue("accY", ay);
    updateValue("accZ", az);

    updateValue("gyroX", gx);
    updateValue("gyroY", gy);
    updateValue("gyroZ", gz);

    sensorReadings.push({
        timestamp: Date.now() / 1000,
        acceleration: {
            x: ax,
            y: ay,
            z: az
        },
        gyroscope: {
            x: gx,
            y: gy,
            z: gz
        }
    });
}

async function sendSensorBatch() {
    if (sensorReadings.length === 0 || sendingBatch) return;

    sendingBatch = true;

    const batch = sensorReadings;
    sensorReadings = [];

    try {
        const response = await fetch(SENSOR_CONFIG.endpoint, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                session_id: sessionId,
                latitude: currentLocation?.latitude ?? null,
                longitude: currentLocation?.longitude ?? null,
                samples: batch
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Backend request failed");
        }

        console.log("RoadResQ batch processed:", result);

        if (result.potential_accident) {

            startAccidentCountdown(
                result,
                sessionId,
                currentLocation
            );
        }
    } catch (error) {
        console.error("Sensor batch error:", error);

        sensorReadings = [...batch, ...sensorReadings];
    } finally {
        sendingBatch = false;
    }
}

async function startSensorMonitoring() {
    if (monitoringActive) return;

    if (!("DeviceMotionEvent" in window)) {
        throw new Error("Motion sensors are not supported by this device.");
    }

    if (typeof DeviceMotionEvent.requestPermission === "function") {
        const permission = await DeviceMotionEvent.requestPermission();

        if (permission !== "granted") {
            throw new Error("Motion sensor permission denied.");
        }
    }

    sensorReadings = [];
    sessionId = crypto.randomUUID();

    try {
        currentLocation = await getCurrentLocation();
        console.log("Monitoring GPS location:", currentLocation);
    } catch (error) {
        console.warn("GPS unavailable:", error.message);
        currentLocation = null;
    }

    monitoringActive = true;

    window.addEventListener("devicemotion", collectSensorData);

    sensorTimer = setInterval(
        sendSensorBatch,
        SENSOR_CONFIG.batchWindowMs
    );

    console.log("RoadResQ monitoring started.");
}

async function stopSensorMonitoring() {
    if (!monitoringActive) return;

    monitoringActive = false;

    window.removeEventListener("devicemotion", collectSensorData);

    clearInterval(sensorTimer);
    sensorTimer = null;

    await sendSensorBatch();

    console.log("RoadResQ monitoring stopped.");
}
