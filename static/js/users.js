async function loadUsers() {

    try {

        const response = await fetch("/users");

        const users = await response.json();

        const table = document.getElementById("users-table");

        table.innerHTML = "";

        users.forEach(function(user) {

            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${user.user_id}</td>
                <td>${user.name}</td>
                <td>${user.email}</td>
                <td>${user.department}</td>
                <td>${user.role}</td>
            `;

            table.appendChild(row);

        });

    } catch (error) {

        console.error("Error loading users:", error);

    }
}

loadUsers();
