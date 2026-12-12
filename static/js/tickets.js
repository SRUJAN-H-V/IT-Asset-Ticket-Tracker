let allTickets = [];


// =========================
// LOAD TICKETS
// =========================

async function loadTickets() {

    try {

        const response = await fetch("/tickets");

        const tickets = await response.json();

        if (!response.ok) {

            console.error(
                tickets.error || "Failed to load tickets"
            );

            return;
        }

        allTickets = tickets;

        displayTickets(allTickets);

    } catch (error) {

        console.error(
            "Error loading tickets:",
            error
        );

    }
}


// =========================
// DISPLAY TICKETS
// =========================

function displayTickets(tickets) {

    const table = document.getElementById("tickets-table");

    table.innerHTML = "";


    tickets.forEach(function(ticket) {

        const row = document.createElement("tr");


        row.innerHTML = `
            <td>${ticket.ticket_id}</td>

            <td>${ticket.title}</td>

            <td>${ticket.description}</td>

            <td>
                <span class="priority-badge priority-${ticket.priority.toLowerCase()}">
                    ${ticket.priority}
                </span>
            </td>

            <td>
                <span class="status-badge status-${ticket.status.toLowerCase().replace(/\s+/g, "-")}">
                    ${ticket.status}
                </span>
            </td>

            <td>${ticket.user_id}</td>

            <td>${ticket.technician_id ?? "None"}</td>

            <td>${ticket.asset_id ?? "None"}</td>

            <td>
                <button
                    class="edit-ticket-btn"
                    onclick="editTicket(${ticket.ticket_id})">
                    Edit
                </button>

                <button
                    class="delete-ticket-btn"
                    onclick="deleteTicket(${ticket.ticket_id})">
                    Delete
                </button>
            </td>
        `;


        table.appendChild(row);

    });

}


// =========================
// FILTER TICKETS
// =========================

function filterTickets() {

    const searchInput =
        document.getElementById("ticket-search");

    const statusFilter =
        document.getElementById("status-filter");

    const priorityFilter =
        document.getElementById("priority-filter");


    const search =
        searchInput.value
            .trim()
            .toLowerCase();

    const selectedStatus =
        statusFilter.value;

    const selectedPriority =
        priorityFilter.value;


    const filteredTickets =
        allTickets.filter(function(ticket) {


            // Search by title or description
            const matchesSearch =
                ticket.title
                    .toLowerCase()
                    .includes(search)

                ||

                ticket.description
                    .toLowerCase()
                    .includes(search);


            // Filter by status
            const matchesStatus =
                selectedStatus === ""
                ||
                ticket.status === selectedStatus;


            // Filter by priority
            const matchesPriority =
                selectedPriority === ""
                ||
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
// CREATE TICKET
// =========================

const ticketForm =
    document.getElementById("ticket-form");


if (ticketForm) {

    ticketForm.addEventListener(
        "submit",
        async function(event) {

            event.preventDefault();


            const ticketData = {

                title:
                    document
                        .getElementById("title")
                        .value
                        .trim(),

                description:
                    document
                        .getElementById("description")
                        .value
                        .trim(),

                priority:
                    document
                        .getElementById("priority")
                        .value,

                user_id:
                    Number(
                        document
                            .getElementById("user_id")
                            .value
                    ),

                asset_id:
                    Number(
                        document
                            .getElementById("asset_id")
                            .value
                    ),

                technician_id:
                    Number(
                        document
                            .getElementById("technician_id")
                            .value
                    )

            };


            try {

                const response = await fetch(
                    "/tickets",
                    {

                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(ticketData)

                    }
                );


                const result =
                    await response.json();


                if (!response.ok) {

                    document
                        .getElementById(
                            "ticket-message"
                        )
                        .textContent =
                            result.error ||
                            "Failed to create ticket";

                    return;

                }


                document
                    .getElementById(
                        "ticket-message"
                    )
                    .textContent =
                        "Ticket created successfully";


                ticketForm.reset();


                // Reload tickets
                await loadTickets();

            } catch (error) {

                console.error(
                    "Error creating ticket:",
                    error
                );


                document
                    .getElementById(
                        "ticket-message"
                    )
                    .textContent =
                        "Server error";

            }

        }
    );

}


// =========================
// EDIT TICKET
// =========================

async function editTicket(ticketId) {

    try {

        // Get existing ticket
        const getResponse =
            await fetch(`/tickets/${ticketId}`);


        const ticket =
            await getResponse.json();


        if (!getResponse.ok) {

            alert(
                ticket.error ||
                "Failed to load ticket"
            );

            return;

        }


        // Edit title
        const title =
            prompt(
                "Enter ticket title:",
                ticket.title
            );


        if (title === null) {
            return;
        }


        // Edit description
        const description =
            prompt(
                "Enter ticket description:",
                ticket.description
            );


        if (description === null) {
            return;
        }


        // Edit priority
        const priority =
            prompt(
                "Enter priority (Low, Medium, High, Critical):",
                ticket.priority
            );


        if (priority === null) {
            return;
        }


        // Edit status
        const status =
            prompt(
                "Enter status (Open, Assigned, In Progress, Resolved, Closed):",
                ticket.status
            );


        if (status === null) {
            return;
        }


        // Keep existing relationships
        const ticketData = {

            title:
                title.trim(),

            description:
                description.trim(),

            priority:
                priority.trim(),

            status:
                status.trim(),

            user_id:
                ticket.user_id,

            asset_id:
                ticket.asset_id,

            technician_id:
                ticket.technician_id

        };


        // Update ticket
        const response =
            await fetch(
                `/tickets/${ticketId}`,
                {

                    method: "PUT",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify(ticketData)

                }
            );


        const result =
            await response.json();


        if (!response.ok) {

            alert(
                result.error ||
                "Failed to update ticket"
            );

            return;

        }


        alert(
            "Ticket updated successfully"
        );


        await loadTickets();

    } catch (error) {

        console.error(
            "Error updating ticket:",
            error
        );


        alert("Server error");

    }

}


// =========================
// DELETE TICKET
// =========================

async function deleteTicket(ticketId) {

    const confirmed =
        confirm(
            "Are you sure you want to delete this ticket?"
        );


    if (!confirmed) {
        return;
    }


    try {

        const response =
            await fetch(
                `/tickets/${ticketId}`,
                {
                    method: "DELETE"
                }
            );


        const result =
            await response.json();


        if (!response.ok) {

            alert(
                result.error ||
                "Failed to delete ticket"
            );

            return;

        }


        alert(
            "Ticket deleted successfully"
        );


        await loadTickets();

    } catch (error) {

        console.error(
            "Error deleting ticket:",
            error
        );


        alert("Server error");

    }

}


// =========================
// LOAD USERS
// =========================

async function loadUsers() {

    try {

        const response =
            await fetch("/users");


        const users =
            await response.json();


        if (!response.ok) {

            console.error(
                users.error ||
                "Failed to load users"
            );

            return;

        }


        const select =
            document.getElementById("user_id");


        if (!select) {
            return;
        }


        // Keep default option
        select.innerHTML =
            `<option value="">Select User</option>`;


        users.forEach(function(user) {

            const option =
                document.createElement("option");


            option.value =
                user.user_id;


            option.textContent =
                `${user.name} - ${user.department}`;


            select.appendChild(option);

        });

    } catch (error) {

        console.error(
            "Error loading users:",
            error
        );

    }

}


// =========================
// LOAD ASSETS
// =========================

async function loadAssetsForTickets() {

    try {

        const response =
            await fetch("/assets");


        const assets =
            await response.json();


        if (!response.ok) {

            console.error(
                assets.error ||
                "Failed to load assets"
            );

            return;

        }


        const select =
            document.getElementById("asset_id");


        if (!select) {
            return;
        }


        // Keep default option
        select.innerHTML =
            `<option value="">Select Asset</option>`;


        assets.forEach(function(asset) {

            const option =
                document.createElement("option");


            option.value =
                asset.asset_id;


            option.textContent =
                `${asset.asset_tag} - ${asset.asset_type} - ${asset.brand}`;


            select.appendChild(option);

        });

    } catch (error) {

        console.error(
            "Error loading assets:",
            error
        );

    }

}


// =========================
// LOAD TECHNICIANS
// =========================

async function loadTechnicians() {

    try {

        const response =
            await fetch("/users");


        const users =
            await response.json();


        if (!response.ok) {

            console.error(
                users.error ||
                "Failed to load technicians"
            );

            return;

        }


        const select =
            document.getElementById(
                "technician_id"
            );


        if (!select) {
            return;
        }


        // Keep default option
        select.innerHTML =
            `<option value="">Select Technician</option>`;


        users
            .filter(function(user) {

                return user.role === "Technician";

            })
            .forEach(function(user) {

                const option =
                    document.createElement("option");


                option.value =
                    user.user_id;


                option.textContent =
                    `${user.name} - ${user.department}`;


                select.appendChild(option);

            });

    } catch (error) {

        console.error(
            "Error loading technicians:",
            error
        );

    }

}


// =========================
// SEARCH EVENT
// =========================

const ticketSearch =
    document.getElementById(
        "ticket-search"
    );


if (ticketSearch) {

    ticketSearch.addEventListener(
        "input",
        filterTickets
    );

}


// =========================
// STATUS FILTER EVENT
// =========================

const statusFilter =
    document.getElementById(
        "status-filter"
    );


if (statusFilter) {

    statusFilter.addEventListener(
        "change",
        filterTickets
    );

}


// =========================
// PRIORITY FILTER EVENT
// =========================

const priorityFilter =
    document.getElementById(
        "priority-filter"
    );


if (priorityFilter) {

    priorityFilter.addEventListener(
        "change",
        filterTickets
    );

}


// =========================
// LOAD DATA ON PAGE LOAD
// =========================

loadUsers();

loadAssetsForTickets();

loadTechnicians();

loadTickets();
