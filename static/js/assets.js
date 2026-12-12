// =========================
// LOAD ASSETS
// =========================

async function loadAssets() {

    try {

        const response = await fetch("/assets");

        const assets = await response.json();

        const table = document.getElementById("assets-table");

        table.innerHTML = "";

        assets.forEach(function(asset) {

            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${asset.asset_id}</td>
                <td>${asset.asset_tag}</td>
                <td>${asset.asset_type}</td>
                <td>${asset.brand}</td>
                <td>${asset.model}</td>
                <td>${asset.serial_number}</td>
                <td>${asset.status}</td>
                <td>${asset.assigned_user_id ?? "None"}</td>
            `;

            table.appendChild(row);

        });

    } catch (error) {

        console.error("Error loading assets:", error);

    }
}


// =========================
// ADD ASSET
// =========================

document
    .getElementById("asset-form")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        const assetData = {

            asset_tag:
                document.getElementById("asset_tag").value,

            asset_type:
                document.getElementById("asset_type").value,

            brand:
                document.getElementById("brand").value,

            model:
                document.getElementById("model").value,

            serial_number:
                document.getElementById("serial_number").value,

            purchase_date:
                document.getElementById("purchase_date").value,

            status:
                document.getElementById("status").value,

            assigned_user_id:
                document.getElementById("assigned_user_id").value
                    ? Number(document.getElementById("assigned_user_id").value)
                    : null
        };


        try {

            const response = await fetch("/assets", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(assetData)

            });


            const result = await response.json();


            if (!response.ok) {

                document.getElementById("asset-message").textContent =
                    result.error || "Failed to create asset";

                return;
            }


            document.getElementById("asset-message").textContent =
                "Asset created successfully";


            document.getElementById("asset-form").reset();

            loadAssets();


        } catch (error) {

            console.error("Error creating asset:", error);

            document.getElementById("asset-message").textContent =
                "Server error";

        }

    });


// Load assets when page opens
loadAssets();
