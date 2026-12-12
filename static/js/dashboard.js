
// =========================
// DISPLAY DASHBOARD MESSAGE
// =========================

function showDashboardMessage(message) {

    const element = document.getElementById(
        "dashboard-message"
    );

    element.textContent = message;

    element.hidden = !message;
}


// =========================
// UPDATE STATISTIC
// =========================

function updateStatistic(elementId, value) {

    const element = document.getElementById(elementId);

    if (element) {

        element.textContent = value ?? 0;

    }
}


// =========================
// DISPLAY REPORT TABLE
// =========================

function displayReport(tableId, data) {

    const table = document.getElementById(tableId);

    table.replaceChildren();

    const entries = Object.entries(data || {});


    // Empty table message
    if (entries.length === 0) {

        const row = document.createElement("tr");

        const cell = document.createElement("td");

        cell.colSpan = 2;

        cell.textContent = "No records available";

        cell.style.textAlign = "center";

        row.appendChild(cell);

        table.appendChild(row);

        return;
    }


    // Safely render report values
    entries.forEach(function(entry) {

        const [name, count] = entry;

        const row = document.createElement("tr");

        const nameCell = document.createElement("td");

        const countCell = document.createElement("td");


        nameCell.textContent = name;

        countCell.textContent = count;


        row.appendChild(nameCell);

        row.appendChild(countCell);

        table.appendChild(row);

    });
}


// =========================
// RENDER STATUS CHART
// =========================

function renderStatusChart(elementId, items) {

    const container = document.getElementById(elementId);

    container.replaceChildren();


    const total = items.reduce(

        (sum, item) => sum + Number(item.value || 0),

        0

    );


    // Empty chart message
    if (total === 0) {

        const message = document.createElement("p");

        message.className = "chart-empty";

        message.textContent = "No records available";

        container.appendChild(message);

        return;
    }


    // Generate chart rows
    items.forEach(function(item) {

        const percentage =
            (Number(item.value || 0) / total) * 100;


        const chartRow = document.createElement("div");

        chartRow.className = "chart-row";


        const header = document.createElement("div");

        header.className = "chart-row-header";


        const label = document.createElement("span");

        label.textContent = item.label;


        const count = document.createElement("span");

        count.textContent =
            `${item.value} (${percentage.toFixed(1)}%)`;


        header.appendChild(label);

        header.appendChild(count);


        const track = document.createElement("div");

        track.className = "chart-track";


        const bar = document.createElement("div");

        bar.className = "chart-bar";

        bar.style.width = `${percentage}%`;

        bar.style.backgroundColor = item.color;


        track.appendChild(bar);


        chartRow.appendChild(header);

        chartRow.appendChild(track);


        container.appendChild(chartRow);

    });
}


// =========================
// LOAD DASHBOARD
// =========================

async function loadDashboard() {

    const refreshButton = document.getElementById(
        "refresh-dashboard-btn"
    );

    const lastUpdated = document.getElementById(
        "last-updated"
    );


    // Prevent overlapping refresh requests
    if (refreshButton.disabled) {

        return;
    }


    // Disable button while loading
    refreshButton.disabled = true;

    refreshButton.textContent = "Refreshing...";


    try {

        showDashboardMessage("");


        const response = await fetch("/api/dashboard", {

            cache: "no-store"

        });


        const data = await response.json();


        if (!response.ok) {

            throw new Error(
                data.error || "Failed to load dashboard"
            );
        }


        // =========================
        // ASSET STATISTICS
        // =========================

        updateStatistic(
            "total-assets",
            data.assets.total
        );

        updateStatistic(
            "assigned-assets",
            data.assets.assigned
        );

        updateStatistic(
            "available-assets",
            data.assets.available
        );

        updateStatistic(
            "repair-assets",
            data.assets.under_repair
        );

        updateStatistic(
            "retired-assets",
            data.assets.retired
        );


        // =========================
        // TICKET STATISTICS
        // =========================

        updateStatistic(
            "total-tickets",
            data.tickets.total
        );

        updateStatistic(
            "open-tickets",
            data.tickets.open
        );

        updateStatistic(
            "assigned-tickets",
            data.tickets.assigned
        );

        updateStatistic(
            "progress-tickets",
            data.tickets.in_progress
        );

        updateStatistic(
            "resolved-tickets",
            data.tickets.resolved
        );

        updateStatistic(
            "closed-tickets",
            data.tickets.closed
        );

        updateStatistic(
            "high-priority-tickets",
            data.tickets.high_priority
        );


        // =========================
        // REPORT TABLES
        // =========================

        displayReport(
            "asset-type-table",
            data.assets.by_type
        );

        displayReport(
            "department-table",
            data.tickets.by_department
        );


        // =========================
        // ASSET STATUS CHART
        // =========================

        renderStatusChart("asset-status-chart", [

            {
                label: "Available",
                value: data.assets.available,
                color: "#059669"
            },

            {
                label: "Assigned",
                value: data.assets.assigned,
                color: "#7c3aed"
            },

            {
                label: "Under Repair",
                value: data.assets.under_repair,
                color: "#d97706"
            },

            {
                label: "Retired",
                value: data.assets.retired,
                color: "#64748b"
            }

        ]);


        // =========================
        // TICKET STATUS CHART
        // =========================

        renderStatusChart("ticket-status-chart", [

            {
                label: "Open",
                value: data.tickets.open,
                color: "#2563eb"
            },

            {
                label: "Assigned",
                value: data.tickets.assigned,
                color: "#7c3aed"
            },

            {
                label: "In Progress",
                value: data.tickets.in_progress,
                color: "#d97706"
            },

            {
                label: "Resolved",
                value: data.tickets.resolved,
                color: "#059669"
            },

            {
                label: "Closed",
                value: data.tickets.closed,
                color: "#64748b"
            }

        ]);


        // =========================
        // LAST UPDATED TIMESTAMP
        // =========================

        lastUpdated.textContent =
            "Updated: " + new Date().toLocaleTimeString();


    } catch (error) {

        console.error(
            "Error loading dashboard:",
            error
        );


        showDashboardMessage(

            "Unable to load dashboard statistics. " +
            "Please refresh the dashboard and try again."

        );


        lastUpdated.textContent = "Refresh failed";


    } finally {

        // Re-enable button even if an error occurs
        refreshButton.disabled = false;

        refreshButton.textContent = "Refresh Dashboard";

    }
}


// =========================
// REFRESH BUTTON EVENT
// =========================

document
    .getElementById("refresh-dashboard-btn")
    .addEventListener("click", loadDashboard);


// =========================
// INITIAL PAGE LOAD
// =========================

loadDashboard();
