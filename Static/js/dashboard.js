/* =================================
   ROADRESQ - DASHBOARD
================================= */

async function loadDashboard() {

    const sessionsElement =
        document.getElementById("totalSessions");

    const accidentsElement =
        document.getElementById("totalAccidents");

    const statusElement =
        document.getElementById("systemStatus");

    const activityTable =
        document.getElementById("activityTable");

    try {

        const response = await fetch("/api/dashboard/stats");

        if (!response.ok) {
            throw new Error("Unable to load dashboard data.");
        }

        const data = await response.json();

        sessionsElement.textContent =
            data.total_sessions ?? 0;

        accidentsElement.textContent =
            data.total_accidents ?? 0;

        statusElement.textContent =
            data.system_status ?? "Unknown";

        activityTable.innerHTML = "";

        const activities = data.recent_activity ?? [];

        if (activities.length === 0) {

            activityTable.innerHTML = `
                <tr>
                    <td colspan="3">No recent activity.</td>
                </tr>
            `;

            return;
        }

        activities.forEach(activity => {

            const row = document.createElement("tr");

            const eventCell = document.createElement("td");
            eventCell.textContent = activity.event ?? "Unknown";

            const timeCell = document.createElement("td");
            timeCell.textContent = activity.time ?? "--";

            const statusCell = document.createElement("td");
            statusCell.textContent = activity.status ?? "--";

            row.append(eventCell, timeCell, statusCell);

            activityTable.appendChild(row);

        });

    } catch (error) {

        console.error("Dashboard error:", error);

        statusElement.textContent = "Unavailable";

        activityTable.innerHTML = `
            <tr>
                <td colspan="3">
                    Dashboard backend is not connected yet.
                </td>
            </tr>
        `;
    }
}

document.addEventListener("DOMContentLoaded", () => {

    if (document.getElementById("totalSessions")) {

        loadDashboard();

        document.getElementById("refreshDashboard")
            .addEventListener("click", loadDashboard);
    }

});