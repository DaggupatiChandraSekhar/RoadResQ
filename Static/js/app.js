/* =================================
   ROADRESQ - MAIN APPLICATION
================================= */

document.addEventListener("DOMContentLoaded", () => {

    const startButton =
        document.getElementById("startMonitoring");

    const stopButton =
        document.getElementById("stopMonitoring");

    const locationButton =
        document.getElementById("getLocation");

    const emergencyButton =
        document.getElementById("emergencyButton");

    const status =
        document.getElementById("monitoringStatus");

    const sensorStatus =
        document.getElementById("sensorStatus");

    // START MONITORING
    if (startButton) {

        startButton.addEventListener("click", async () => {

            try {

                await startSensorMonitoring();

                status.textContent =
                    "Monitoring is active.";

                sensorStatus.textContent =
                    "Sensors: Active";

                startButton.disabled = true;
                stopButton.disabled = false;

            } catch (error) {

                status.textContent =
                    "Unable to start: " + error.message;

                console.error(error);
            }

        });
    }

    // STOP MONITORING
    if (stopButton) {

        stopButton.addEventListener("click", async () => {

            await stopSensorMonitoring();

            status.textContent =
                "Monitoring stopped.";

            sensorStatus.textContent =
                "Sensors: Inactive";

            startButton.disabled = false;
            stopButton.disabled = true;

        });
    }

    // GET GPS LOCATION
    if (locationButton) {

        locationButton.addEventListener("click", async () => {

            try {

                await getCurrentLocation();

            } catch (error) {

                alert("GPS Error: " + error.message);
            }

        });
    }

    // EMERGENCY ALERT
    if (emergencyButton) {

        emergencyButton.addEventListener(
            "click",
            sendEmergencyAlert
        );
    }

});