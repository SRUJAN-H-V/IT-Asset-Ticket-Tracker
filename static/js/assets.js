
// =========================
// GLOBAL VARIABLES
// =========================

let allAssets = [];
let allUsers = [];

const assetForm = document.getElementById("asset-form");
const assetMessage = document.getElementById("asset-message");


// =========================
// DISPLAY MESSAGE
// =========================

function showMessage(message, isError = false) {

    assetMessage.textContent = message;

    assetMessage.style.color = isError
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
            throw new Error(
                users.error || "Failed to load users"
            );
        }

        allUsers = users;

        const select = document
            .getElementById("assigned_user_id");

        const selectedValue = select.value;

        select.replaceChildren(
            new Option("Not Assigned", "")
        );

        users.forEach(function(user) {

            const option = document.createElement("option");

            option.value = user.user_id;

            option.textContent =
                `${user.name} - ${user.department}`;

            select.appendChild(option);

        });

        select.value = selectedValue;

        return true;

    } catch (error) {

        console.error("Error loading users:", error);

        showMessage("Unable to load users", true);

        return false;
    }
}


// =========================
// GET ASSIGNED USER NAME
// =========================

function getUserName(userId) {

    if (userId === null || userId === undefined) {
        return "Not Assigned";
    }

    const user = allUsers.find(function(user) {

        return Number(user.user_id) === Number(userId);

    });

    return user
        ? user.name
        : `User #${userId}`;
}


// =========================
// LOAD ASSETS
// =========================

async function loadAssets() {

    try {

        const response = await fetch("/assets");
        const assets = await response.json();

        if (!response.ok) {

            showMessage(
                assets.error || "Failed to load assets",
                true
            );

            return;
        }

        allAssets = assets;

        populateFilters();

        filterAssets();

    } catch (error) {

        console.error("Error loading assets:", error);

        showMessage("Unable to load assets", true);
    }
}


// =========================
// POPULATE DYNAMIC FILTERS
// =========================

function populateFilters() {

    const typeFilter = document
        .getElementById("asset-type-filter");

    const brandFilter = document
        .getElementById("asset-brand-filter");


    const selectedType = typeFilter.value;
    const selectedBrand = brandFilter.value;


    const assetTypes = [...new Set(
        allAssets.map(asset => asset.asset_type)
    )].filter(Boolean).sort();


    const brands = [...new Set(
        allAssets.map(asset => asset.brand)
    )].filter(Boolean).sort();


    typeFilter.replaceChildren(
        new Option("All Asset Types", "")
    );

    brandFilter.replaceChildren(
        new Option("All Brands", "")
    );


    assetTypes.forEach(function(type) {

        typeFilter.appendChild(
            new Option(type, type)
        );

    });


    brands.forEach(function(brand) {

        brandFilter.appendChild(
            new Option(brand, brand)
        );

    });


    typeFilter.value = assetTypes.includes(selectedType)
        ? selectedType
        : "";

    brandFilter.value = brands.includes(selectedBrand)
        ? selectedBrand
        : "";
}


// =========================
// DISPLAY ASSETS
// =========================

function displayAssets(assets) {

    const table = document
        .getElementById("assets-table");

    table.replaceChildren();


    // Empty table message
    if (assets.length === 0) {

        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 10;
        cell.textContent = "No assets found";
        cell.style.textAlign = "center";

        row.appendChild(cell);
        table.appendChild(row);

        return;
    }


    assets.forEach(function(asset) {

        const row = document.createElement("tr");


        // Safely display asset information
        const values = [

            asset.asset_id,
            asset.asset_tag,
            asset.asset_type,
            asset.brand,
            asset.model,
            asset.serial_number,
            asset.purchase_date || "Not specified",
            asset.status,
            getUserName(asset.assigned_user_id)

        ];


        values.forEach(function(value, index) {

            const cell = document.createElement("td");

            if (index === 7) {

                const badge = document.createElement("span");

                badge.textContent = value;

                badge.className =
                    "status-badge status-" +
                    String(value)
                        .toLowerCase()
                        .replace(/\s+/g, "-");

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

            editAsset(asset.asset_id);

        });


        // Delete button
        const deleteButton = document.createElement("button");

        deleteButton.type = "button";
        deleteButton.textContent = "Delete";
        deleteButton.className = "delete-ticket-btn";

        deleteButton.addEventListener("click", function() {

            deleteAsset(asset.asset_id);

        });


        actions.appendChild(editButton);
        actions.appendChild(deleteButton);

        row.appendChild(actions);

        table.appendChild(row);

    });
}


// =========================
// SEARCH AND FILTER ASSETS
// =========================

function filterAssets() {

    const search = document
        .getElementById("asset-search")
        .value
        .trim()
        .toLowerCase();


    const selectedStatus = document
        .getElementById("asset-status-filter")
        .value;


    const selectedType = document
        .getElementById("asset-type-filter")
        .value;


    const selectedBrand = document
        .getElementById("asset-brand-filter")
        .value;


    const filteredAssets = allAssets.filter(function(asset) {


        // Keyword search
        const searchableValues = [

            asset.asset_id,
            asset.asset_tag,
            asset.asset_type,
            asset.brand,
            asset.model,
            asset.serial_number,
            getUserName(asset.assigned_user_id)

        ];


        const matchesSearch = searchableValues.some(
            function(value) {

                return String(value ?? "")
                    .toLowerCase()
                    .includes(search);

            }
        );


        // Status filter
        const matchesStatus =
            selectedStatus === "" ||
            asset.status === selectedStatus;


        // Asset type filter
        const matchesType =
            selectedType === "" ||
            asset.asset_type === selectedType;


        // Brand filter
        const matchesBrand =
            selectedBrand === "" ||
            asset.brand === selectedBrand;


        return (
            matchesSearch &&
            matchesStatus &&
            matchesType &&
            matchesBrand
        );

    });


    displayAssets(filteredAssets);
}


// =========================
// CREATE / UPDATE ASSET
// =========================

assetForm.addEventListener("submit", async function(event) {

    event.preventDefault();


    const assetId = document
        .getElementById("edit_asset_id")
        .value;


    const assignedUser = document
        .getElementById("assigned_user_id")
        .value;


    const assetData = {

        asset_tag: document
            .getElementById("asset_tag")
            .value.trim(),

        asset_type: document
            .getElementById("asset_type")
            .value.trim(),

        brand: document
            .getElementById("brand")
            .value.trim(),

        model: document
            .getElementById("model")
            .value.trim(),

        serial_number: document
            .getElementById("serial_number")
            .value.trim(),

        purchase_date: document
            .getElementById("purchase_date")
            .value,

        status: document
            .getElementById("status")
            .value,

        assigned_user_id: assignedUser
            ? Number(assignedUser)
            : null

    };


    // Required field validation
    if (
        !assetData.asset_tag ||
        !assetData.asset_type ||
        !assetData.brand ||
        !assetData.model ||
        !assetData.serial_number ||
        !assetData.purchase_date ||
        !assetData.status
    ) {

        showMessage(
            "Please complete all required fields",
            true
        );

        return;
    }


    // Assignment validation
    if (
        assetData.status === "Assigned" &&
        assetData.assigned_user_id === null
    ) {

        showMessage(
            "Please select a user for the assigned asset",
            true
        );

        return;
    }


    if (
        ["Available", "Retired"].includes(assetData.status) &&
        assetData.assigned_user_id !== null
    ) {

        showMessage(
            "Available or retired assets cannot be assigned to a user",
            true
        );

        return;
    }


    const url = assetId
        ? `/assets/${assetId}`
        : "/assets";


    const method = assetId
        ? "PUT"
        : "POST";


    const submitButton = document
        .getElementById("submit-asset-btn");

    submitButton.disabled = true;


    try {

        const response = await fetch(url, {

            method: method,

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(assetData)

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

            assetId
                ? "Asset updated successfully"
                : "Asset created successfully"

        );


        await loadAssets();

    } catch (error) {

        console.error("Error saving asset:", error);

        showMessage("Server error", true);

    } finally {

        submitButton.disabled = false;

    }
});


// =========================
// EDIT ASSET
// =========================

async function editAsset(assetId) {

    try {

        const response = await fetch(`/assets/${assetId}`);

        const asset = await response.json();


        if (!response.ok) {

            showMessage(
                asset.error || "Failed to load asset",
                true
            );

            return;
        }


        // Refresh users before editing
        const usersLoaded = await loadUsers();

        if (!usersLoaded) {
            return;
        }


        document.getElementById("edit_asset_id").value =
            asset.asset_id;

        document.getElementById("asset_tag").value =
            asset.asset_tag;

        document.getElementById("asset_type").value =
            asset.asset_type;

        document.getElementById("brand").value =
            asset.brand;

        document.getElementById("model").value =
            asset.model || "";

        document.getElementById("serial_number").value =
            asset.serial_number;

        document.getElementById("purchase_date").value =
            asset.purchase_date || "";

        document.getElementById("status").value =
            asset.status;

        document.getElementById("assigned_user_id").value =
            asset.assigned_user_id ?? "";


        document.getElementById("asset-form-heading")
            .textContent = "Edit Asset";


        document.getElementById("submit-asset-btn")
            .textContent = "Update Asset";


        document.getElementById("cancel-asset-edit-btn")
            .hidden = false;


        showMessage("");


        assetForm.scrollIntoView({

            behavior: "smooth",
            block: "center"

        });


        document.getElementById("asset_tag").focus();

    } catch (error) {

        console.error("Error loading asset:", error);

        showMessage("Server error", true);
    }
}


// =========================
// DELETE ASSET
// =========================

async function deleteAsset(assetId) {

    const confirmed = await confirmDeletion(

        "Are you sure you want to delete this asset?\n\n" +
        "Related tickets will remain, but their asset reference " +
        "will be removed. Associated maintenance records will be deleted."

    );


    if (!confirmed) {
        return;
    }


    try {

        const response = await fetch(`/assets/${assetId}`, {

            method: "DELETE"

        });


        const result = await response.json();


        if (!response.ok) {

            showMessage(
                result.error || "Failed to delete asset",
                true
            );

            return;
        }


        const editingId = document
            .getElementById("edit_asset_id")
            .value;


        if (Number(editingId) === assetId) {

            resetForm();

        }


        showMessage("Asset deleted successfully");


        await loadAssets();

    } catch (error) {

        console.error("Error deleting asset:", error);

        showMessage("Server error", true);

    }
}


// =========================
// RESET FORM
// =========================

function resetForm() {

    assetForm.reset();


    document.getElementById("edit_asset_id")
        .value = "";


    document.getElementById("asset-form-heading")
        .textContent = "Add New Asset";


    document.getElementById("submit-asset-btn")
        .textContent = "Add Asset";


    document.getElementById("cancel-asset-edit-btn")
        .hidden = true;
}


// =========================
// CANCEL EDIT
// =========================

document
    .getElementById("cancel-asset-edit-btn")
    .addEventListener("click", function() {

        resetForm();

        showMessage("");

    });


// =========================
// SEARCH AND FILTER EVENTS
// =========================

document
    .getElementById("asset-search")
    .addEventListener("input", filterAssets);


document
    .getElementById("asset-status-filter")
    .addEventListener("change", filterAssets);


document
    .getElementById("asset-type-filter")
    .addEventListener("change", filterAssets);


document
    .getElementById("asset-brand-filter")
    .addEventListener("change", filterAssets);


// =========================
// INITIAL PAGE LOAD
// =========================

async function initializePage() {

    await loadUsers();

    await loadAssets();

}

initializePage();
