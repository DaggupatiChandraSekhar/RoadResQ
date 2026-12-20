/* =================================
   ROADRESQ - EMERGENCY ALERTS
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

        if (!response.ok) {
            throw new Error("Backend rejected the alert.");
        }

        statusElement.textContent =
            "Alert request accepted by backend.";

    } catch (error) {

        console.error("Emergency alert error:", error);

        statusElement.textContent =
            "Alert could not be sent: " + error.message;
    }
}