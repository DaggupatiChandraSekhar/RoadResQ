/* =================================
   ROADRESQ - EMERGENCY ALERTS
================================= */


/* =================================
   MANUAL EMERGENCY ALERT
================================= */

async function sendEmergencyAlert() {

    const confirmed = window.confirm(
        "Are you sure you want to send an emergency alert?"
    );

    if (!confirmed) return;

    const statusElement =
        document.getElementById("alertStatus");

    statusElement.textContent = "Getting GPS location...";

    try {

        const location = await getCurrentLocation();

        statusElement.textContent = "Sending emergency alert...";

        const response = await fetch("/api/alerts", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                event_type: "emergency_alert",
                location: location,
                timestamp_ms: Date.now()
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Backend rejected the alert.");
        }

        statusElement.textContent =
            "Emergency incident registered successfully. ID: " +
            result.incident_id;

    } catch (error) {

        console.error("Emergency alert error:", error);

        statusElement.textContent =
            "Alert could not be sent: " + error.message;
    }
}


/* =================================
   AUTOMATIC ACCIDENT COUNTDOWN
================================= */

let accidentCountdownInterval = null;
let accidentConfirmationActive = false;
let accidentDetectionSuppressedUntil = 0;


function startAccidentCountdown(
    detectionResult,
    sessionId,
    location
) {

    // Prevent multiple countdowns
    if (accidentConfirmationActive) return;

    // Avoid repeatedly reopening after cancellation
    if (Date.now() < accidentDetectionSuppressedUntil) return;

    if (!sessionId) {
        console.error("Cannot confirm accident: Session ID missing.");
        return;
    }

    accidentConfirmationActive = true;

    const overlay = document.getElementById("accidentCountdown");
    const timerDisplay = document.getElementById("countdownTimer");
    const cancelButton = document.getElementById("cancelAccidentAlert");

    if (!overlay || !timerDisplay || !cancelButton) {
        console.error("Accident countdown elements are missing.");
        accidentConfirmationActive = false;
        return;
    }

    let remainingSeconds = 15;

    overlay.hidden = false;
    timerDisplay.textContent = remainingSeconds;

    console.warn("Potential accident detected. Countdown started.");

    accidentCountdownInterval = setInterval(() => {

        remainingSeconds--;

        timerDisplay.textContent = remainingSeconds;

        if (remainingSeconds <= 0) {

            clearInterval(accidentCountdownInterval);
            accidentCountdownInterval = null;

            confirmDetectedAccident(
                detectionResult,
                sessionId,
                location
            );
        }

    }, 1000);


    // Cancel countdown
    cancelButton.onclick = function () {

        clearInterval(accidentCountdownInterval);

        accidentCountdownInterval = null;
        accidentConfirmationActive = false;

        accidentDetectionSuppressedUntil = Date.now() + 30000;

        overlay.hidden = true;

        document.getElementById("monitoringStatus").textContent =
            "Accident alert cancelled. Monitoring continues.";

        console.log("Accident countdown cancelled by user.");
    };
}


/* =================================
   REGISTER CONFIRMED ACCIDENT
================================= */

async function confirmDetectedAccident(
    detectionResult,
    sessionId,
    location
) {

    const overlay = document.getElementById("accidentCountdown");

    const timerDisplay = document.getElementById("countdownTimer");

    timerDisplay.textContent = "Sending...";

    try {

        const response = await fetch("/api/incidents/confirm", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                session_id: sessionId,

                severity: detectionResult.risk_level || "HIGH",

                latitude: location?.latitude ?? null,

                longitude: location?.longitude ?? null,

                timestamp: Date.now() / 1000,

                reason: detectionResult.reason,

                indicators_detected:
                    detectionResult.indicators_detected || [],

                sensor_summary:
                    detectionResult.sensor_summary || {}

            })

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Incident registration failed.");
        }

        if (result.duplicate_suppressed) {

            console.log("Duplicate incident suppressed.");

            document.getElementById("monitoringStatus").textContent =
                "Duplicate incident suppressed by cooldown.";

        } else {

            console.log("Accident incident registered:", result);

            document.getElementById("monitoringStatus").textContent =
                "Accident incident registered successfully. ID: " +
                result.incident_id;
        }

    } catch (error) {

        console.error("Accident confirmation error:", error);

        document.getElementById("monitoringStatus").textContent =
            "Incident registration failed: " + error.message;

    } finally {

        overlay.hidden = true;

        accidentConfirmationActive = false;
    }
}