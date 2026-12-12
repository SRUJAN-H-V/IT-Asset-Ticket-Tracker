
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
// LOAD DASHBOARD
// =========================

async function loadDashboard() {

    try {

        showDashboardMessage("");


        const response = await fetch("/api/dashboard");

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


    } catch (error) {

        console.error(
            "Error loading dashboard:",
            error
        );

        showDashboardMessage(
            "Unable to load dashboard statistics. " +
            "Please refresh the page and try again."
        );

    }
}


// =========================
// INITIAL PAGE LOAD
// =========================

loadDashboard();
