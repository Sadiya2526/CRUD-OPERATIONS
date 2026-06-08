const form = document.getElementById("item-form");
const itemIdInput = document.getElementById("item-id");
const itemNameInput = document.getElementById("item-name");
const itemEmailInput = document.getElementById("item-email");
const itemCourseInput = document.getElementById("item-course");
const cancelButton = document.getElementById("cancel-edit");
const itemsTable = document.getElementById("items");

async function loadItems() {
    const response = await fetch("/items");
    const items = await response.json();

    itemsTable.innerHTML = "";
    items.forEach((item, index) => {
        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${index + 1}</td>
            <td>${escapeHtml(item.name)}</td>
            <td>${escapeHtml(item.email)}</td>
            <td>${escapeHtml(item.course)}</td>
            <td class="actions">
                <button type="button" onclick="editItem(${item.id})">Edit</button>
                <button type="button" onclick="deleteItem(${item.id})">Delete</button>
            </td>
        `;
        itemsTable.appendChild(row);
    });
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const id = itemIdInput.value;
    const name = itemNameInput.value.trim();
    const email = itemEmailInput.value.trim();
    const course = itemCourseInput.value.trim();
    const url = id ? `/items/${id}` : "/items";
    const method = id ? "PUT" : "POST";

    await fetch(url, {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email, course }),
    });

    resetForm();
    loadItems();
});

async function editItem(id) {
    const response = await fetch("/items");
    const items = await response.json();
    const item = items.find((currentItem) => currentItem.id === id);

    if (!item) {
        return;
    }

    itemIdInput.value = id;
    itemNameInput.value = item.name;
    itemEmailInput.value = item.email;
    itemCourseInput.value = item.course;
    itemNameInput.focus();
}

async function deleteItem(id) {
    await fetch(`/items/${id}`, { method: "DELETE" });
    loadItems();
}

function resetForm() {
    itemIdInput.value = "";
    itemNameInput.value = "";
    itemEmailInput.value = "";
    itemCourseInput.value = "";
}

function escapeHtml(value) {
    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

cancelButton.addEventListener("click", resetForm);
loadItems();
