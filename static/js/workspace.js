
const workspaceMessage = document.getElementById(
    "workspace-message"
);


// =========================
// SHOW MESSAGE
// =========================

function showWorkspaceMessage(message, isError = false) {

    workspaceMessage.textContent = message;

    workspaceMessage.className = isError
        ? "workspace-error"
        : "workspace-success";

    workspaceMessage.hidden = !message;
}


// Restore successful messages after reloading
const savedMessage = sessionStorage.getItem(
    "workspace-message"
);

if (savedMessage) {

    showWorkspaceMessage(savedMessage);

    sessionStorage.removeItem(
        "workspace-message"
    );
}


// =========================
// API REQUEST
// =========================

async function workspaceRequest(url, options = {}) {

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
// CREATE PERSONAL TICKET
// =========================

const personalTicketForm = document.getElementById(
    "personal-ticket-form"
);

personalTicketForm.addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();

        const submitButton = document.getElementById(
            "submit-personal-ticket"
        );

        const assetId = document.getElementById(
            "asset_id"
        ).value;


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

            asset_id: assetId
                ? Number(assetId)
                : null

        };


        if (!ticketData.title || !ticketData.description) {

            showWorkspaceMessage(
                "Title and description are required",
                true
            );

            return;
        }


        submitButton.disabled = true;

        submitButton.textContent = "Submitting...";


        try {

            const result = await workspaceRequest(
                "/api/workspace/tickets",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify(ticketData)
                }
            );

            sessionStorage.setItem(
                "workspace-message",
                result.message
            );

            window.location.reload();

        } catch (error) {

            showWorkspaceMessage(
                error.message,
                true
            );

        } finally {

            submitButton.disabled = false;

            submitButton.textContent = "Submit Ticket";
        }

    }
);


// =========================
// TECHNICIAN STATUS UPDATE
// =========================

document.querySelectorAll(".work-action")
    .forEach(function(button) {

        button.addEventListener(
            "click",
            async function() {

                const ticketId = button.dataset.ticketId;

                const status = button.dataset.status;

                button.disabled = true;


                try {

                    const result = await workspaceRequest(

                        `/api/workspace/tickets/${ticketId}/status`,

                        {
                            method: "PATCH",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body: JSON.stringify({
                                status: status
                            })
                        }

                    );


                    sessionStorage.setItem(
                        "workspace-message",
                        result.message
                    );

                    window.location.reload();

                } catch (error) {

                    showWorkspaceMessage(
                        error.message,
                        true
                    );

                    button.disabled = false;

                }

            }
        );

    });
