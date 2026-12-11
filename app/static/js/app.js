document.addEventListener("DOMContentLoaded", () => {
    document.addEventListener("click", (event) => {
        const addButton = event.target.closest("[data-add-step]");
        const removeButton = event.target.closest("[data-remove-step]");

        if (addButton) {
            const container = document.getElementById("test-steps");

            if (!container) return;

            const row = document.createElement("div");
            row.className = "step-row";

            row.innerHTML = `
                <input type="text" name="step"
                       placeholder="Enter test step" required>
                <button type="button" data-remove-step>
                    Remove
                </button>
            `;

            container.appendChild(row);
        }

        if (removeButton) {
            const row = removeButton.closest(".step-row");
            const rows = document.querySelectorAll(".step-row");

            if (row && rows.length > 1) {
                row.remove();
            }
        }
    });

    document.addEventListener("submit", (event) => {
        const message = event.target.dataset.confirm;

        if (message && !window.confirm(message)) {
            event.preventDefault();
        }
    });
});