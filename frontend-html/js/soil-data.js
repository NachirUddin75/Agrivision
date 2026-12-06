document.addEventListener("DOMContentLoaded", () => {
    const listEl = document.getElementById("soil-data-list");
    const alertEl = document.getElementById("soil-data-alert");
    const searchInput = document.getElementById("soil-search-input");
    const typeFilter = document.getElementById("soil-type-filter");
    const countBadge = document.getElementById("soil-count-badge");

    const editModalEl = document.getElementById("editSoilModal");
    const editModal = editModalEl ? new bootstrap.Modal(editModalEl) : null;
    const editForm = document.getElementById("edit-soil-form");
    const editError = document.getElementById("edit-soil-error");
    const saveBtn = document.getElementById("save-soil-btn");

    const historyModalEl = document.getElementById("historySoilModal");
    const historyModal = historyModalEl ? new bootstrap.Modal(historyModalEl) : null;
    const historyBody = document.getElementById("history-modal-body");

    let allRecords = [];

    const FIELD_LABELS = {
        soil_ph: "Soil pH",
        moisture: "Moisture (%)",
        nitrogen: "Nitrogen (N)",
        phosphorus: "Phosphorus (P)",
        potassium: "Potassium (K)",
        soil_type: "Soil Type",
        location: "Location",
        soil_image: "Soil Image",
    };

    function escapeHtml(val) {
        return String(val ?? "")
            .replaceAll("&", "&amp;")
            .replaceAll("<", "&lt;")
            .replaceAll(">", "&gt;")
            .replaceAll('"', "&quot;")
            .replaceAll("'", "&#39;");
    }

    function formatDateTime(iso) {
        if (!iso) return "—";
        const d = new Date(iso);
        return d.toLocaleString(undefined, {
            year: "numeric",
            month: "short",
            day: "numeric",
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
        });
    }

    function capitalize(val) {
        if (!val) return "Other";
        return String(val).charAt(0).toUpperCase() + String(val).slice(1);
    }

    function showAlert(msg, type = "success") {
        alertEl.className = `alert alert-${type} rounded-4`;
        alertEl.textContent = msg;
        alertEl.classList.remove("d-none");
    }

    async function loadRecords() {
        const reply = await apiRequest("/soil/");
        if (!reply.ok) {
            listEl.replaceChildren();
            const err = document.createElement("div");
            err.className = "agr-workspace-card p-4 text-danger";
            err.textContent = "Unable to load soil records. Please refresh or sign in again.";
            listEl.append(err);
            return;
        }
        allRecords = Array.isArray(reply.data) ? reply.data : (reply.data.results || []);
        renderRecords();
    }

    function renderRecords() {
        const query = (searchInput?.value || "").trim().toLowerCase();
        const selectedType = (typeFilter?.value || "").trim().toLowerCase();

        const filtered = allRecords.filter((rec) => {
            const matchesType = !selectedType || (rec.soil_type || "").toLowerCase() === selectedType;
            const hay = `#${rec.id} ${rec.location || ""} ${rec.soil_type || ""}`.toLowerCase();
            const matchesQuery = !query || hay.includes(query);
            return matchesType && matchesQuery;
        });

        if (countBadge) {
            countBadge.textContent = `${filtered.length} record${filtered.length === 1 ? "" : "s"}`;
        }

        listEl.replaceChildren();

        if (!filtered.length) {
            const empty = document.createElement("div");
            empty.className = "agr-workspace-card p-5 text-center";
            empty.innerHTML = `
                <div class="agr-tile-icon green mx-auto mb-3"><i class="bi bi-database"></i></div>
                <h3 class="h5 fw-bold text-dark">No matching soil records</h3>
                <p class="small text-secondary mb-3">Upload a soil analysis or clear your search filters.</p>
                <a href="soil-analysis.html" class="btn btn-agr">+ Add Soil Analysis</a>
            `;
            listEl.append(empty);
            return;
        }

        for (const rec of filtered) {
            const card = document.createElement("article");
            card.className = "agr-workspace-card p-4";

            const historyCount = Array.isArray(rec.history) ? rec.history.length : 0;

            const top = document.createElement("div");
            top.className = "d-flex flex-column flex-lg-row justify-content-between align-items-lg-start gap-3 pb-3 border-bottom";

            const leftInfo = document.createElement("div");
            const titleRow = document.createElement("div");
            titleRow.className = "d-flex flex-wrap align-items-center gap-2 mb-1";

            const title = document.createElement("h3");
            title.className = "h5 fw-bold text-dark mb-0";
            title.textContent = `#${rec.id} · ${capitalize(rec.soil_type)} Soil`;

            const locBadge = document.createElement("span");
            locBadge.className = "badge bg-light text-dark border";
            locBadge.textContent = rec.location || "No location";

            const histBadge = document.createElement("span");
            histBadge.className = "badge bg-success-subtle text-success-emphasis";
            histBadge.textContent = `${historyCount} update${historyCount === 1 ? "" : "s"}`;

            titleRow.append(title, locBadge, histBadge);

            const timeRow = document.createElement("div");
            timeRow.className = "small text-secondary d-flex flex-wrap gap-3 mt-1";
            timeRow.innerHTML = `
                <span><i class="bi bi-calendar-plus text-success me-1"></i>Uploaded: <strong>${formatDateTime(rec.created_at)}</strong></span>
                <span><i class="bi bi-clock-history text-primary me-1"></i>Last Updated: <strong>${formatDateTime(rec.updated_at)}</strong></span>
            `;

            leftInfo.append(titleRow, timeRow);

            const actions = document.createElement("div");
            actions.className = "d-flex flex-wrap gap-2";

            const editBtn = document.createElement("button");
            editBtn.type = "button";
            editBtn.className = "btn btn-sm btn-success fw-semibold";
            editBtn.innerHTML = `<i class="bi bi-pencil-square me-1"></i>Update`;
            editBtn.addEventListener("click", () => openEditModal(rec));

            const histBtn = document.createElement("button");
            histBtn.type = "button";
            histBtn.className = "btn btn-sm btn-outline-success fw-semibold";
            histBtn.innerHTML = `<i class="bi bi-clock-history me-1"></i>History (${historyCount})`;
            histBtn.addEventListener("click", () => openHistoryModal(rec));

            const recLink = document.createElement("a");
            recLink.href = `crop-recommendation.html?soil_id=${encodeURIComponent(rec.id)}`;
            recLink.className = "btn btn-sm btn-light border fw-semibold";
            recLink.textContent = "Crops →";

            const delBtn = document.createElement("button");
            delBtn.type = "button";
            delBtn.className = "btn btn-sm btn-outline-danger fw-semibold";
            delBtn.innerHTML = `<i class="bi bi-trash"></i>`;
            delBtn.title = "Delete record";
            delBtn.addEventListener("click", () => deleteRecord(rec));

            actions.append(editBtn, histBtn, recLink, delBtn);
            top.append(leftInfo, actions);

            const metrics = document.createElement("div");
            metrics.className = "row g-2 pt-3 align-items-center";

            const metricItems = [
                ["Soil pH", rec.soil_ph ?? "—"],
                ["Moisture", rec.moisture != null ? `${rec.moisture}%` : "—"],
                ["Nitrogen (N)", rec.nitrogen ?? "—"],
                ["Phosphorus (P)", rec.phosphorus ?? "—"],
                ["Potassium (K)", rec.potassium ?? "—"],
            ];

            for (const [label, val] of metricItems) {
                const col = document.createElement("div");
                col.className = "col-6 col-sm-4 col-md-2";
                col.innerHTML = `
                    <div class="p-2 px-3 rounded-3 bg-light border">
                        <div class="text-secondary" style="font-size: 11px; font-weight: 600;">${label}</div>
                        <div class="fw-bold text-dark">${val}</div>
                    </div>
                `;
                metrics.append(col);
            }

            if (rec.soil_image) {
                const imgCol = document.createElement("div");
                imgCol.className = "col-6 col-sm-4 col-md-2 text-md-end";
                const imgLink = document.createElement("a");
                imgLink.href = rec.soil_image;
                imgLink.target = "_blank";
                imgLink.rel = "noopener noreferrer";
                const img = document.createElement("img");
                img.src = rec.soil_image;
                img.alt = `Soil sample #${rec.id}`;
                img.className = "rounded-3 border";
                img.style.width = "64px";
                img.style.height = "52px";
                img.style.objectFit = "cover";
                imgLink.append(img);
                imgCol.append(imgLink);
                metrics.append(imgCol);
            }

            card.append(top, metrics);
            listEl.append(card);
        }
    }

    function openEditModal(rec) {
        if (!editModal) return;
        document.getElementById("edit-soil-id").value = rec.id;
        document.getElementById("edit-soil-id-label").textContent = `#${rec.id}`;
        document.getElementById("edit-soil-ph").value = rec.soil_ph ?? "";
        document.getElementById("edit-moisture").value = rec.moisture ?? "";
        document.getElementById("edit-nitrogen").value = rec.nitrogen ?? "";
        document.getElementById("edit-phosphorus").value = rec.phosphorus ?? "";
        document.getElementById("edit-potassium").value = rec.potassium ?? "";
        document.getElementById("edit-soil-type").value = rec.soil_type || "loamy";
        document.getElementById("edit-location").value = rec.location || "";
        document.getElementById("edit-soil-image").value = "";
        editError.classList.add("d-none");
        editModal.show();
    }

    function openHistoryModal(rec) {
        if (!historyModal || !historyBody) return;
        document.getElementById("history-soil-id-label").textContent = `#${rec.id}`;
        historyBody.replaceChildren();

        const createdBanner = document.createElement("div");
        createdBanner.className = "p-3 rounded-3 bg-light border mb-3 small";
        createdBanner.innerHTML = `
            <i class="bi bi-calendar-check text-success me-1"></i>
            <strong>Originally Uploaded:</strong> ${formatDateTime(rec.created_at)}
        `;
        historyBody.append(createdBanner);

        const entries = Array.isArray(rec.history) ? rec.history : [];
        if (!entries.length) {
            const empty = document.createElement("p");
            empty.className = "text-secondary small mb-0";
            empty.textContent = "No updates recorded yet for this soil analysis.";
            historyBody.append(empty);
        } else {
            const timeline = document.createElement("div");
            timeline.className = "d-flex flex-column gap-3";

            for (const entry of entries) {
                const item = document.createElement("div");
                item.className = "p-3 rounded-3 border bg-white";

                const head = document.createElement("div");
                head.className = "d-flex flex-wrap justify-content-between align-items-center gap-2 mb-2 pb-2 border-bottom";
                head.innerHTML = `
                    <span class="fw-bold text-dark small">
                        <i class="bi bi-clock text-success me-1"></i>
                        ${formatDateTime(entry.updated_at)}
                    </span>
                    <span class="badge bg-light text-secondary border">Updated by ${escapeHtml(entry.changed_by_name || "User")}</span>
                `;

                const changesList = document.createElement("div");
                changesList.className = "d-flex flex-column gap-1 small";

                const changes = entry.changes || {};
                for (const [field, diff] of Object.entries(changes)) {
                    const row = document.createElement("div");
                    row.className = "d-flex flex-wrap align-items-center gap-2";

                    const fieldLabel = document.createElement("span");
                    fieldLabel.className = "fw-semibold text-dark";
                    fieldLabel.textContent = `${FIELD_LABELS[field] || field}:`;

                    const oldSpan = document.createElement("span");
                    oldSpan.className = "badge bg-danger-subtle text-danger-emphasis";
                    oldSpan.textContent = String(diff.old ?? "—");

                    const arrow = document.createElement("span");
                    arrow.textContent = "→";

                    const newSpan = document.createElement("span");
                    newSpan.className = "badge bg-success-subtle text-success-emphasis";
                    newSpan.textContent = String(diff.new ?? "—");

                    row.append(fieldLabel, oldSpan, arrow, newSpan);
                    changesList.append(row);
                }

                item.append(head, changesList);
                timeline.append(item);
            }
            historyBody.append(timeline);
        }

        historyModal.show();
    }

    async function deleteRecord(rec) {
        if (!confirm(`Delete soil analysis #${rec.id}? This will also remove its update history.`)) return;
        const reply = await apiRequest(`/soil/${rec.id}/`, { method: "DELETE" });
        if (reply.ok) {
            showAlert(`Soil analysis #${rec.id} deleted.`, "success");
            await loadRecords();
        } else {
            showAlert(reply.data?.detail || "Could not delete soil record.", "danger");
        }
    }

    if (editForm) {
        editForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            editError.classList.add("d-none");
            saveBtn.disabled = true;
            saveBtn.textContent = "Saving...";

            const id = document.getElementById("edit-soil-id").value;
            const formData = new FormData();
            formData.append("soil_ph", document.getElementById("edit-soil-ph").value);
            formData.append("moisture", document.getElementById("edit-moisture").value);
            formData.append("nitrogen", document.getElementById("edit-nitrogen").value);
            formData.append("phosphorus", document.getElementById("edit-phosphorus").value);
            formData.append("potassium", document.getElementById("edit-potassium").value);
            formData.append("soil_type", document.getElementById("edit-soil-type").value);
            formData.append("location", document.getElementById("edit-location").value);

            const imgInput = document.getElementById("edit-soil-image");
            if (imgInput && imgInput.files && imgInput.files[0]) {
                formData.append("soil_image", imgInput.files[0]);
            }

            const reply = await apiRequest(`/soil/${id}/`, {
                method: "PATCH",
                body: formData,
            });

            saveBtn.disabled = false;
            saveBtn.textContent = "Save Changes";

            if (!reply.ok) {
                editError.textContent = reply.data ? JSON.stringify(reply.data) : "Failed to update record.";
                editError.classList.remove("d-none");
                return;
            }

            editModal.hide();
            showAlert(`Soil analysis #${id} updated and logged to history!`, "success");
            await loadRecords();
        });
    }

    if (searchInput) searchInput.addEventListener("input", renderRecords);
    if (typeFilter) typeFilter.addEventListener("change", renderRecords);

    loadRecords();
});