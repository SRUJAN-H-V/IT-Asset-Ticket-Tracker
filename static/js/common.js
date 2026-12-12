
function confirmDeletion(message) {

    return new Promise((resolve) => {

        // Prevent multiple dialogs
        if (document.querySelector(".confirmation-dialog")) {
            resolve(false);
            return;
        }

        const dialog = document.createElement("dialog");

        dialog.className = "confirmation-dialog";
        dialog.setAttribute("aria-labelledby", "confirm-title");

        // Static markup only
        dialog.innerHTML = `
            <div class="confirmation-content">

                <div class="confirmation-icon">!</div>

                <h2 id="confirm-title">
                    Confirm deletion
                </h2>

                <p class="confirmation-message"></p>

                <div class="confirmation-actions">

                    <button type="button"
                            class="confirmation-cancel">
                        Cancel
                    </button>

                    <button type="button"
                            class="confirmation-delete">
                        Delete permanently
                    </button>

                </div>

            </div>
        `;

        // Safely display dynamic text
        dialog.querySelector(".confirmation-message")
            .textContent = message;

        const cancelButton = dialog.querySelector(
            ".confirmation-cancel"
        );

        const deleteButton = dialog.querySelector(
            ".confirmation-delete"
        );

        const previousFocus = document.activeElement;

        function finish(result) {

            dialog.close();
            dialog.remove();

            previousFocus?.focus();

            resolve(result);
        }

        cancelButton.addEventListener("click", () => {
            finish(false);
        });

        deleteButton.addEventListener("click", () => {
            finish(true);
        });

        dialog.addEventListener("cancel", (event) => {

            event.preventDefault();

            finish(false);
        });

        document.body.appendChild(dialog);

        dialog.showModal();

        cancelButton.focus();
    });
}


// =========================
// AUTHENTICATED API REQUESTS
// =========================

const originalFetch = window.fetch.bind(window);

window.fetch = async function(resource, options) {

    const request = new Request(resource, options);

    const url = new URL(request.url);

    const sameOrigin =
        url.origin === window.location.origin;

    const protectedMethods = [
        "POST",
        "PUT",
        "PATCH",
        "DELETE"
    ];

    if (
        sameOrigin &&
        protectedMethods.includes(request.method)
    ) {

        const token = document.querySelector(
            'meta[name="csrf-token"]'
        )?.content;

        if (token) {

            request.headers.set(
                "X-CSRF-Token",
                token
            );
        }
    }

    const response = await originalFetch(request);

    if (sameOrigin && response.status === 401) {

        window.location.assign("/login");
    }

    return response;
};
