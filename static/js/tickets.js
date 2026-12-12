
// =========================
// GLOBAL VARIABLES
// =========================

let allTickets = [];
let allUsers = [];
let allAssets = [];

const ticketForm = document.getElementById("ticket-form");
const ticketMessage = document.getElementById("ticket-message");


// =========================
// DISPLAY MESSAGE
// =========================

function showMessage(message, isError = false) {

    ticketMessage.textContent = message;

    ticketMessage.style.color = isError
        ? "#dc2626"
        : "#15803d";
}


// =========================
// API REQUEST
// =========================

async function apiRequest(url, options = {}) {

    const response = await fetch(url, options);

    const data = await response.json();

    if (!response.ok) {

        throw new Error(
            data.error || "Request failed"
        );
    }

    return data;
}


// =========================
// LOAD RELATED DATA
// =========================

async function loadRelatedData() {

    const [users, assets] = await Promise.all([

        apiRequest("/users"),

        apiRequest("/assets")

    ]);

    allUsers = users;
    allAssets = assets;

    populateDropdowns();
}


// =========================
// POPULATE DROPDOWNS
// =========================

function populateDropdowns() {

    const userSelect =
        document.getElementById("user_id");

    const assetSelect =
        document.getElementById("asset_id");

    const technicianSelect =
        document.getElementById("technician_id");

    const selectedUser = userSelect.value;
    const selectedAsset = assetSelect.value;
    const selectedTechnician = technicianSelect.value;


    userSelect.replaceChildren(
        new Option("Select User", "")
    );

    assetSelect.replaceChildren(
        new Option("No Asset", "")
    );

    technicianSelect.replaceChildren(
        new Option("Not Assigned", "")
    );


    allUsers.forEach(function(user) {

        userSelect.appendChild(

            new Option(
                `${user.name} - ${user.department}`,
                user.user_id
            )

        );


        if (user.role === "Technician") {

            technicianSelect.appendChild(

                new Option(
                    `${user.name} - ${user.department}`,
                    user.user_id
                )

            );
        }

    });


    allAssets.forEach(function(asset) {

        assetSelect.appendChild(

            new Option(
                `${asset.asset_tag} - ${asset.asset_type} - ${asset.brand}`,
                asset.asset_id
            )

        );

    });


    userSelect.value = selectedUser;
    assetSelect.value = selectedAsset;
    technicianSelect.value = selectedTechnician;

    if (userSelect.selectedIndex === -1) {
        userSelect.value = "";
    }

    if (assetSelect.selectedIndex === -1) {
        assetSelect.value = "";
    }

    if (technicianSelect.selectedIndex === -1) {
        technicianSelect.value = "";
    }
}


// =========================
// GET USER NAME
// =========================

function getUserName(userId) {

    if (userId === null || userId === undefined) {

        return "Not Assigned";
    }

    const user = allUsers.find(

        user => Number(user.user_id) === Number(userId)

    );

    return user
        ? user.name
        : `User #${userId}`;
}


// =========================
// GET ASSET NAME
// =========================

function getAssetName(assetId) {

    if (assetId === null || assetId === undefined) {

        return "No Asset";
    }

    const asset = allAssets.find(

        asset => Number(asset.asset_id) === Number(assetId)

    );

    return asset
        ? `${asset.asset_tag} - ${asset.asset_type}`
        : `Asset #${assetId}`;
}


// =========================
// LOAD TICKETS
// =========================

async function loadTickets() {

    try {

        allTickets = await apiRequest("/tickets");

        filterTickets();

    } catch (error) {

        showMessage(error.message, true);

        console.error("Error loading tickets:", error);
    }
}


// =========================
// CREATE TABLE CELL
// =========================

function createCell(value) {

    const cell = document.createElement("td");

    cell.textContent = value ?? "-";

    return cell;
}


// =========================
// CREATE BADGE CELL
// =========================

function createBadgeCell(value, type) {

    const cell = document.createElement("td");

    const badge = document.createElement("span");

    badge.textContent = value;

    badge.className =
        `${type}-badge ${type}-${value.toLowerCase().replace(/\s+/g, "-")}`;

    cell.appendChild(badge);

    return cell;
}


// =========================
// DISPLAY TICKETS
// =========================

function displayTickets(tickets) {

    const table =
        document.getElementById("tickets-table");

    table.replaceChildren();


    if (tickets.length === 0) {

        const row = document.createElement("tr");

        const cell = createCell("No tickets found");

        cell.colSpan = 9;

        cell.style.textAlign = "center";

        row.appendChild(cell);

        table.appendChild(row);

        return;
    }


    tickets.forEach(function(ticket) {

        const row = document.createElement("tr");


        row.appendChild(
            createCell(ticket.ticket_id)
        );

        row.appendChild(
            createCell(ticket.title)
        );

        row.appendChild(
            createCell(ticket.description)
        );

        row.appendChild(
            createBadgeCell(ticket.priority, "priority")
        );

        row.appendChild(
            createBadgeCell(ticket.status, "status")
        );

        row.appendChild(
            createCell(getUserName(ticket.user_id))
        );

        row.appendChild(
            createCell(getUserName(ticket.technician_id))
        );

        row.appendChild(
            createCell(getAssetName(ticket.asset_id))
        );


        // Actions column
        const actions = document.createElement("td");


        // Edit button
        const editButton = document.createElement("button");

        editButton.type = "button";

        editButton.textContent = "Edit";

        editButton.className = "edit-ticket-btn";

        editButton.addEventListener("click", function() {

            editTicket(ticket.ticket_id);

        });


        // Delete button
        const deleteButton = document.createElement("button");

        deleteButton.type = "button";

        deleteButton.textContent = "Delete";

        deleteButton.className = "delete-ticket-btn";

        deleteButton.addEventListener("click", function() {

            deleteTicket(ticket.ticket_id);

        });


        actions.appendChild(editButton);

        actions.appendChild(deleteButton);

        row.appendChild(actions);

        table.appendChild(row);

    });
}


// =========================
// SEARCH AND FILTER
// =========================

function filterTickets() {

    const search = document
        .getElementById("ticket-search")
        .value.trim().toLowerCase();

    const selectedStatus = document
        .getElementById("status-filter")
        .value;

    const selectedPriority = document
        .getElementById("priority-filter")
        .value;


    const filteredTickets = allTickets.filter(function(ticket) {

        const searchableValues = [

            ticket.ticket_id,
            ticket.title,
            ticket.description,
            getUserName(ticket.user_id),
            getUserName(ticket.technician_id),
            getAssetName(ticket.asset_id)

        ];


        const matchesSearch = searchableValues.some(

            value => String(value ?? "")
                .toLowerCase()
                .includes(search)

        );


        const matchesStatus =
            selectedStatus === "" ||
            ticket.status === selectedStatus;


        const matchesPriority =
            selectedPriority === "" ||
            ticket.priority === selectedPriority;


        return (
            matchesSearch &&
            matchesStatus &&
            matchesPriority
        );

    });

    displayTickets(filteredTickets);
}


// =========================
// AUTOMATIC STATUS HANDLING
// =========================

document
    .getElementById("technician_id")
    .addEventListener("change", function() {

        const technicianId = this.value;

        const statusSelect =
            document.getElementById("status");


        if (technicianId && statusSelect.value === "Open") {

            statusSelect.value = "Assigned";
        }


        if (
            !technicianId &&
            ["Assigned", "In Progress"].includes(statusSelect.value)
        ) {

            statusSelect.value = "Open";
        }

    });


// =========================
// CREATE / UPDATE TICKET
// =========================

ticketForm.addEventListener("submit", async function(event) {

    event.preventDefault();


    const ticketId =
        document.getElementById("edit_ticket_id").value;

    const userId =
        document.getElementById("user_id").value;

    const assetId =
        document.getElementById("asset_id").value;

    const technicianId =
        document.getElementById("technician_id").value;


    const ticketData = {

        title: document
            .getElementById("title")
            .value.trim(),

        description: document
            .getElementById("description")
            .value.trim(),

        priority: document
            .getElementById("priority")
            .value,

        status: document
            .getElementById("status")
            .value,

        user_id: userId
            ? Number(userId)
            : null,

        asset_id: assetId
            ? Number(assetId)
            : null,

        technician_id: technicianId
            ? Number(technicianId)
            : null

    };


    // Required field validation
    if (
        !ticketData.title ||
        !ticketData.description ||
        !ticketData.user_id
    ) {

        showMessage(
            "Title, description and user are required",
            true
        );

        return;
    }


    // Technician validation
    if (
        ["Assigned", "In Progress"].includes(ticketData.status)
        && ticketData.technician_id === null
    ) {

        showMessage(
            "A technician is required for this ticket status",
            true
        );

        return;
    }


    const url = ticketId
        ? `/tickets/${ticketId}`
        : "/tickets";

    const method = ticketId
        ? "PUT"
        : "POST";


    const submitButton =
        document.getElementById("submit-ticket-btn");

    submitButton.disabled = true;


    try {

        await apiRequest(url, {

            method: method,

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(ticketData)

        });


        resetForm();


        showMessage(

            ticketId
                ? "Ticket updated successfully"
                : "Ticket created successfully"

        );


        await loadTickets();

    } catch (error) {

        showMessage(error.message, true);

        console.error("Error saving ticket:", error);

    } finally {

        submitButton.disabled = false;
    }

});


// =========================
// EDIT TICKET
// =========================

async function editTicket(ticketId) {

    try {

        await loadRelatedData();

        const ticket = await apiRequest(
            `/tickets/${ticketId}`
        );


        document.getElementById("edit_ticket_id").value =
            ticket.ticket_id;

        document.getElementById("title").value =
            ticket.title;

        document.getElementById("description").value =
            ticket.description;

        document.getElementById("priority").value =
            ticket.priority;

        document.getElementById("status").value =
            ticket.status;

        document.getElementById("user_id").value =
            ticket.user_id;

        document.getElementById("asset_id").value =
            ticket.asset_id ?? "";

        document.getElementById("technician_id").value =
            ticket.technician_id ?? "";


        document.getElementById("ticket-form-heading")
            .textContent = "Edit Ticket";

        document.getElementById("submit-ticket-btn")
            .textContent = "Update Ticket";

        document.getElementById("cancel-ticket-edit-btn")
            .hidden = false;


        showMessage("");


        ticketForm.scrollIntoView({

            behavior: "smooth",

            block: "center"

        });


        document.getElementById("title").focus();

    } catch (error) {

        showMessage(error.message, true);

        console.error("Error loading ticket:", error);
    }
}


// =========================
// DELETE TICKET
// =========================

async function deleteTicket(ticketId) {

    try {

        // Custom confirmation dialog
        const confirmed = await confirmDeletion(

            "Are you sure you want to delete this ticket?\n\n" +
            "This action cannot be undone."

        );

        if (!confirmed) {

            return;
        }


        await apiRequest(`/tickets/${ticketId}`, {

            method: "DELETE"

        });


        const editingId = document
            .getElementById("edit_ticket_id")
            .value;


        if (Number(editingId) === ticketId) {

            resetForm();
        }


        showMessage("Ticket deleted successfully");


        await loadTickets();

    } catch (error) {

        showMessage(error.message, true);

        console.error("Error deleting ticket:", error);
    }
}


// =========================
// RESET FORM
// =========================

function resetForm() {

    ticketForm.reset();


    document.getElementById("edit_ticket_id").value = "";

    document.getElementById("priority").value = "Medium";

    document.getElementById("status").value = "Open";


    document.getElementById("ticket-form-heading")
        .textContent = "Create New Ticket";

    document.getElementById("submit-ticket-btn")
        .textContent = "Create Ticket";

    document.getElementById("cancel-ticket-edit-btn")
        .hidden = true;
}


// =========================
// CANCEL EDIT
// =========================

document
    .getElementById("cancel-ticket-edit-btn")
    .addEventListener("click", function() {

        resetForm();

        showMessage("");

    });


// =========================
// SEARCH AND FILTER EVENTS
// =========================

document
    .getElementById("ticket-search")
    .addEventListener("input", filterTickets);


document
    .getElementById("status-filter")
    .addEventListener("change", filterTickets);


document
    .getElementById("priority-filter")
    .addEventListener("change", filterTickets);


// =========================
// INITIAL PAGE LOAD
// =========================

async function initializePage() {

    try {

        await loadRelatedData();

        await loadTickets();

    } catch (error) {

        showMessage(error.message, true);

        console.error("Initialization error:", error);
    }
}

initializePage();
