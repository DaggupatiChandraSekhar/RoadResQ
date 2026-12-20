/* =================================
   ROADRESQ - DASHBOARD
================================= */

let incidentMap = null;
let incidentMarkers = null;

function initializeIncidentMap() {

    if (incidentMap) return;

    incidentMap = L.map("incidentMap").setView(
        [17.385, 78.486],
        6
    );

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors"
    }).addTo(incidentMap);

    incidentMarkers = L.layerGroup().addTo(incidentMap);
}


function updateIncidentMap(incidents) {

    initializeIncidentMap();

    incidentMarkers.clearLayers();

    const validLocations = [];

    incidents.forEach(incident => {

        const latitude = Number(incident.latitude);
        const longitude = Number(incident.longitude);

        if (
            !Number.isFinite(latitude) ||
            !Number.isFinite(longitude) ||
            latitude < -90 ||
            latitude > 90 ||
            longitude < -180 ||
            longitude > 180
        ) {
            return;
        }

        const marker = L.marker([latitude, longitude]);

        const popup = document.createElement("div");

        const title = document.createElement("strong");
        title.textContent = `Incident #${incident.id}`;

        const reason = document.createElement("p");
        reason.textContent = incident.reason || "Accident reported";

        const severity = document.createElement("p");
        severity.textContent = `Severity: ${incident.severity || "Unknown"}`;

        const status = document.createElement("p");
        status.textContent = `Status: ${incident.status || "Unknown"}`;

        popup.append(title, reason, severity, status);

        marker.bindPopup(popup);
        marker.addTo(incidentMarkers);

        validLocations.push([latitude, longitude]);

    });

    if (validLocations.length > 0) {

        incidentMap.fitBounds(
            L.latLngBounds(validLocations),
            { padding: [30, 30], maxZoom: 13 }
        );

    }
}
async function loadDashboard() {

    const accidentsElement = document.getElementById("totalAccidents");
    const statusElement = document.getElementById("systemStatus");
    const activityTable = document.getElementById("activityTable");

    try {

        const response = await fetch("/api/incidents");

        if (!response.ok) {
            throw new Error("Unable to load incidents.");
        }

        const incidents = await response.json();
        updateIncidentMap(incidents);

        // Total registered incidents
        accidentsElement.textContent = incidents.length;

        // System status
        statusElement.textContent = "Online";

        activityTable.innerHTML = "";

        if (incidents.length === 0) {
            activityTable.innerHTML = `
                <tr>
                    <td colspan="3">No incidents recorded yet.</td>
                </tr>
            `;
            return;
        }

        // Display latest incidents first
        incidents.forEach(incident => {

            const row = document.createElement("tr");

            const eventCell = document.createElement("td");
            eventCell.textContent =
                incident.reason || "Potential accident detected";

            const timeCell = document.createElement("td");

            const timestamp = Number(incident.timestamp);

            if (Number.isFinite(timestamp) && timestamp > 0) {
                timeCell.textContent =
                    new Date(timestamp * 1000).toLocaleString();
            } else {
                timeCell.textContent = "--";
            }

            const statusCell = document.createElement("td");
            statusCell.textContent =
                incident.status || "Unknown";

            row.append(eventCell, timeCell, statusCell);

            activityTable.appendChild(row);

        });

    } catch (error) {

        console.error("Dashboard error:", error);

        statusElement.textContent = "Unavailable";

        activityTable.innerHTML = `
            <tr>
                <td colspan="3">
                    Unable to load incident data.
                </td>
            </tr>
        `;
    }
}


document.addEventListener("DOMContentLoaded", () => {

    loadDashboard();

    // Manual refresh
    document.getElementById("refreshDashboard")
        ?.addEventListener("click", loadDashboard);

    // Automatically refresh every 5 seconds
    setInterval(loadDashboard, 5000);

});