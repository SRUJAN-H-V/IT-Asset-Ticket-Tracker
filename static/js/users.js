
// =========================
// GLOBAL VARIABLES
// =========================

let allUsers = [];

const userForm = document.getElementById("user-form");
const userMessage = document.getElementById("user-message");


// =========================
// DISPLAY MESSAGE
// =========================

function showMessage(message, isError = false) {

    userMessage.textContent = message;

    userMessage.style.color = isError
        ? "#dc2626"
        : "#15803d";
}


// =========================
// LOAD USERS
// =========================

async function loadUsers() {

    try {

        const response = await fetch("/users");

        const users = await response.json();

        if (!response.ok) {
            showMessage(
                users.error || "Failed to load users",
                true
            );
            return;
        }

        allUsers = users;

        filterUsers();

    } catch (error) {

        console.error("Error loading users:", error);

        showMessage("Unable to load users", true);

    }
}


// =========================
// PASSWORD MANAGEMENT
// =========================

const passwordDialog = document.getElementById(
    "password-dialog"
);

const passwordForm = document.getElementById(
    "password-form"
);

const passwordMessage = document.getElementById(
    "password-message"
);

const savePasswordButton = document.getElementById(
    "save-password-btn"
);


// =========================
// OPEN PASSWORD DIALOG
// =========================

function openPasswordDialog(user) {

    passwordForm.reset();

    passwordMessage.textContent = "";

    document.getElementById(
        "password-user-id"
    ).value = user.user_id;

    document.getElementById(
        "password-user-name"
    ).textContent = `${user.name} - ${user.role}`;

    passwordDialog.showModal();

    document.getElementById(
        "admin-password"
    ).focus();
}


// =========================
// CLOSE PASSWORD DIALOG
// =========================

document.getElementById(
    "cancel-password-btn"
).addEventListener("click", function() {

    passwordDialog.close();

});


passwordDialog.addEventListener("close", function() {

    passwordForm.reset();

    passwordMessage.textContent = "";

});


// =========================
// SAVE USER PASSWORD
// =========================

passwordForm.addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();


        const userId = document.getElementById(
            "password-user-id"
        ).value;

        const adminPassword = document.getElementById(
            "admin-password"
        ).value;

        const password = document.getElementById(
            "new-password"
        ).value;

        const confirmPassword = document.getElementById(
            "confirm-password"
        ).value;


        passwordMessage.textContent = "";


        if (
            password.length < 12 ||
            password.length > 128
        ) {

            passwordMessage.textContent =
                "Password must contain 12-128 characters";

            return;
        }


        if (password !== confirmPassword) {

            passwordMessage.textContent =
                "Passwords do not match";

            return;
        }


        savePasswordButton.disabled = true;

        savePasswordButton.textContent = "Saving...";


        try {

            const response = await fetch(

                `/api/auth/users/${userId}/password`,

                {
                    method: "PUT",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        password: password,
                        admin_password: adminPassword
                    })
                }
            );


            const result = await response.json();


            if (!response.ok) {

                throw new Error(
                    result.error ||
                    "Failed to configure password"
                );
            }


            passwordDialog.close();


            if (result.requires_login) {

                window.location.assign("/login");

                return;
            }


            showMessage(
                "Password configured successfully"
            );

        } catch (error) {

            passwordMessage.textContent =
                error.message;

        } finally {

            document.getElementById(
                "admin-password"
            ).value = "";

            savePasswordButton.disabled = false;

            savePasswordButton.textContent =
                "Save Password";
        }

    }
);


// =========================
// DISPLAY USERS
// =========================

function displayUsers(users) {

    const table = document.getElementById("users-table");

    table.replaceChildren();

    if (users.length === 0) {

        const row = document.createElement("tr");

        const cell = document.createElement("td");

        cell.colSpan = 6;

        cell.textContent = "No users found";

        cell.style.textAlign = "center";

        row.appendChild(cell);

        table.appendChild(row);

        return;
    }

    users.forEach(function(user) {

        const row = document.createElement("tr");

        // Display user information safely
        const values = [
            user.user_id,
            user.name,
            user.email,
            user.department,
            user.role
        ];

        values.forEach(function(value, index) {

            const cell = document.createElement("td");

            if (index === 4) {

                const badge = document.createElement("span");

                badge.textContent = value;

                badge.className =
                    "role-badge role-" +
                    String(value).toLowerCase();

                cell.appendChild(badge);

            } else {

                cell.textContent = value ?? "-";

            }

            row.appendChild(cell);

        });


        // Actions column
        const actions = document.createElement("td");


        // Edit button
        const editButton = document.createElement("button");

        editButton.type = "button";

        editButton.textContent = "Edit";

        editButton.className = "edit-ticket-btn";

        editButton.addEventListener("click", function() {

            editUser(user.user_id);

        });


        // Delete button
        const deleteButton = document.createElement("button");

        deleteButton.type = "button";

        deleteButton.textContent = "Delete";

        deleteButton.className = "delete-ticket-btn";

        deleteButton.addEventListener("click", function() {

            deleteUser(user.user_id);

        });


        const passwordButton = document.createElement("button");

        passwordButton.type = "button";

        passwordButton.textContent = "Set Password";

        passwordButton.className = "password-action-btn";

        passwordButton.addEventListener("click", function() {

            openPasswordDialog(user);

        });

        actions.appendChild(editButton);

        actions.appendChild(passwordButton);

        actions.appendChild(deleteButton);

        row.appendChild(actions);

        table.appendChild(row);

    });
}


// =========================
// SEARCH AND FILTER USERS
// =========================

function filterUsers() {

    const search = document
        .getElementById("user-search")
        .value
        .trim()
        .toLowerCase();

    const selectedRole = document
        .getElementById("role-filter")
        .value;


    const filteredUsers = allUsers.filter(function(user) {

        const matchesSearch =

            user.name.toLowerCase().includes(search)

            ||

            user.email.toLowerCase().includes(search)

            ||

            user.department.toLowerCase().includes(search);


        const matchesRole =

            selectedRole === ""

            ||

            user.role === selectedRole;


        return matchesSearch && matchesRole;

    });


    displayUsers(filteredUsers);
}


// =========================
// CREATE / UPDATE USER
// =========================

userForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const userId = document
        .getElementById("edit_user_id")
        .value;


    const userData = {

        name: document
            .getElementById("name")
            .value
            .trim(),

        email: document
            .getElementById("email")
            .value
            .trim(),

        department: document
            .getElementById("department")
            .value
            .trim(),

        role: document
            .getElementById("role")
            .value

    };


    // Basic validation
    if (userData.name.length < 2) {

        showMessage(
            "Name must contain at least 2 characters",
            true
        );

        return;
    }


    if (!userData.email ||
        !userData.department ||
        !userData.role) {

        showMessage("All fields are required", true);

        return;
    }


    const url = userId
        ? `/users/${userId}`
        : "/users";

    const method = userId
        ? "PUT"
        : "POST";


    const submitButton = document
        .getElementById("submit-user-btn");

    submitButton.disabled = true;


    try {

        const response = await fetch(url, {

            method: method,

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(userData)

        });


        const result = await response.json();


        if (!response.ok) {

            showMessage(
                result.error || "Operation failed",
                true
            );

            return;
        }


        resetForm();


        showMessage(

            userId
                ? "User updated successfully"
                : "User created successfully"

        );


        await loadUsers();


    } catch (error) {

        console.error("Error saving user:", error);

        showMessage("Server error", true);

    } finally {

        submitButton.disabled = false;

    }

});


// =========================
// EDIT USER
// =========================

async function editUser(userId) {

    try {

        const response = await fetch(`/users/${userId}`);

        const user = await response.json();


        if (!response.ok) {

            showMessage(
                user.error || "Failed to load user",
                true
            );

            return;
        }


        document.getElementById("edit_user_id").value =
            user.user_id;

        document.getElementById("name").value =
            user.name;

        document.getElementById("email").value =
            user.email;

        document.getElementById("department").value =
            user.department;

        document.getElementById("role").value =
            user.role;


        document.getElementById("form-heading").textContent =
            "Edit User";

        document.getElementById("submit-user-btn").textContent =
            "Update User";

        document.getElementById("cancel-edit-btn").hidden =
            false;


        showMessage("");


        userForm.scrollIntoView({

            behavior: "smooth",

            block: "center"

        });


        document.getElementById("name").focus();


    } catch (error) {

        console.error("Error loading user:", error);

        showMessage("Server error", true);

    }
}


// =========================
// DELETE USER
// =========================

async function deleteUser(userId) {

    const confirmed = await confirmDeletion(

        "Are you sure you want to delete this user?\n\n" +
        "Deleting this user will also delete their submitted tickets " +
        "and remove their existing asset and technician references."

    );


    if (!confirmed) {
        return;
    }


    try {

        const response = await fetch(`/users/${userId}`, {

            method: "DELETE"

        });


        const result = await response.json();


        if (!response.ok) {

            showMessage(
                result.error || "Failed to delete user",
                true
            );

            return;
        }


        const editingId = document
            .getElementById("edit_user_id")
            .value;


        if (Number(editingId) === userId) {

            resetForm();

        }


        showMessage("User deleted successfully");


        await loadUsers();


    } catch (error) {

        console.error("Error deleting user:", error);

        showMessage("Server error", true);

    }
}


// =========================
// RESET FORM
// =========================

function resetForm() {

    userForm.reset();

    document.getElementById("edit_user_id").value =
        "";

    document.getElementById("form-heading").textContent =
        "Add New User";

    document.getElementById("submit-user-btn").textContent =
        "Add User";

    document.getElementById("cancel-edit-btn").hidden =
        true;
}


// =========================
// CANCEL EDIT
// =========================

document
    .getElementById("cancel-edit-btn")
    .addEventListener("click", function() {

        resetForm();

        showMessage("");

    });


// =========================
// SEARCH EVENT
// =========================

document
    .getElementById("user-search")
    .addEventListener("input", filterUsers);


// =========================
// ROLE FILTER EVENT
// =========================

document
    .getElementById("role-filter")
    .addEventListener("change", filterUsers);


// =========================
// INITIAL PAGE LOAD
// =========================

loadUsers();
