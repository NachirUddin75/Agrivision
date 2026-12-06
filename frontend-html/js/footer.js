document.addEventListener("DOMContentLoaded", function () {
    const footerContainer = document.getElementById("footer-container");
    if (!footerContainer) return;

    const currentYear = new Date().getFullYear();

    footerContainer.innerHTML = `
        <footer style="background: #072417; color: #ffffff;" class="mt-auto">
            <div class="container py-5">
                <div class="row g-4 justify-content-between">
                    <div class="col-lg-5">
                        <a href="home.html" class="text-decoration-none d-inline-flex align-items-center gap-3">
                            <div class="agr-logo">🌱</div>
                            <div>
                                <div class="h5 fw-bold text-white mb-0">Agrivision</div>
                                <div class="text-uppercase fw-semibold" style="font-size: 9px; letter-spacing: 0.18em; color: rgba(134, 239, 172, 0.7);">
                                    Analyze Soil. Grow Smarter.
                                </div>
                            </div>
                        </a>
                        <p class="small lh-lg mt-3 mb-0" style="max-width: 420px; color: rgba(220, 252, 231, 0.65);">
                            Soil screening, rule-based crop suitability, live Open-Meteo weather forecasts,
                            and Google Gemini educational guidance in one simple workspace.
                        </p>
                    </div>

                    <div class="col-6 col-md-3 col-lg-2">
                        <h3 class="h6 fw-bold text-white mb-3">Explore</h3>
                        <ul class="list-unstyled d-flex flex-column gap-2 mb-0 small">
                            <li><a href="home.html" class="text-decoration-none" style="color: rgba(220, 252, 231, 0.7);">Home</a></li>
                            <li><a href="home.html#features" class="text-decoration-none" style="color: rgba(220, 252, 231, 0.7);">Features</a></li>
                            <li><a href="home.html#how-it-works" class="text-decoration-none" style="color: rgba(220, 252, 231, 0.7);">How It Works</a></li>
                            <li><a href="home.html#why-agrivision" class="text-decoration-none" style="color: rgba(220, 252, 231, 0.7);">About</a></li>
                        </ul>
                    </div>

                    <div class="col-6 col-md-3 col-lg-2">
                        <h3 class="h6 fw-bold text-white mb-3">Account</h3>
                        <ul class="list-unstyled d-flex flex-column gap-2 mb-0 small">
                            <li><a href="login.html" class="text-decoration-none" style="color: rgba(220, 252, 231, 0.7);">Login</a></li>
                            <li><a href="register.html" class="text-decoration-none" style="color: rgba(220, 252, 231, 0.7);">Register</a></li>
                            <li>
                                <button type="button" class="btn btn-link p-0 text-decoration-none border-0 text-start"
                                    style="color: rgba(220, 252, 231, 0.7); font-size: inherit;"
                                    data-bs-toggle="modal" data-bs-target="#contactUsModal">
                                    Contact Us
                                </button>
                            </li>
                        </ul>
                    </div>
                </div>

                <div class="border-top mt-5 pt-4 d-flex flex-column flex-md-row justify-content-between gap-2 small" style="border-color: rgba(255,255,255,0.1) !important; color: rgba(220, 252, 231, 0.55);">
                    <span>© ${currentYear} Agrivision. All rights reserved.</span>
                    <span>Smart Farming • Soil Intelligence • Gemini AI</span>
                </div>
            </div>
        </footer>
    `;

    if (!document.getElementById("contactUsModal")) {
        const modalWrap = document.createElement("div");
        modalWrap.innerHTML = `
            <div class="modal fade" id="contactUsModal" tabindex="-1" aria-labelledby="contactUsModalLabel" aria-hidden="true">
                <div class="modal-dialog modal-dialog-centered">
                    <div class="modal-content border-0 shadow-lg rounded-4 overflow-hidden">
                        <div class="modal-header border-0 text-white px-4 py-3" style="background: linear-gradient(135deg, #14532d 0%, #2e7d32 100%);">
                            <div>
                                <h5 class="modal-title fw-bold mb-0" id="contactUsModalLabel">🌱 Contact Agrivision</h5>
                                <div class="small" style="color: rgba(220, 252, 231, 0.85);">Send us your question, feedback, or farm inquiry</div>
                            </div>
                            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close"></button>
                        </div>
                        <form id="contactUsForm" class="modal-body p-4">
                            <div id="contactUsAlert" class="alert d-none rounded-3 small py-2 px-3" role="alert"></div>

                            <div class="mb-3">
                                <label for="contactEmail" class="form-label fw-semibold small text-dark">Email Address</label>
                                <input type="email" class="form-control rounded-3" id="contactEmail" placeholder="you@example.com" required maxlength="254">
                            </div>

                            <div class="mb-3">
                                <label for="contactTitle" class="form-label fw-semibold small text-dark">Title</label>
                                <input type="text" class="form-control rounded-3" id="contactTitle" placeholder="Subject of your message" required maxlength="200">
                            </div>

                            <div class="mb-3">
                                <label for="contactAddress" class="form-label fw-semibold small text-dark">Address</label>
                                <input type="text" class="form-control rounded-3" id="contactAddress" placeholder="Village, City, State" required maxlength="300">
                            </div>

                            <div class="mb-4">
                                <label for="contactDescription" class="form-label fw-semibold small text-dark">Description</label>
                                <textarea class="form-control rounded-3" id="contactDescription" rows="4" placeholder="Write your message in detail..." required maxlength="3000"></textarea>
                            </div>

                            <div class="d-flex justify-content-end gap-2">
                                <button type="button" class="btn btn-light border fw-semibold px-3" data-bs-dismiss="modal">Cancel</button>
                                <button type="submit" id="contactSubmitBtn" class="btn btn-success fw-semibold px-4">
                                    Send Message →
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            </div>
        `;
        document.body.appendChild(modalWrap.firstElementChild);

        const modalEl = document.getElementById("contactUsModal");
        const form = document.getElementById("contactUsForm");
        const alertEl = document.getElementById("contactUsAlert");
        const submitBtn = document.getElementById("contactSubmitBtn");

        function showAlert(type, text) {
            alertEl.className = `alert alert-${type} rounded-3 small py-2 px-3`;
            alertEl.textContent = text;
        }

        modalEl.addEventListener("hidden.bs.modal", function () {
            form.reset();
            alertEl.className = "alert d-none rounded-3 small py-2 px-3";
            alertEl.textContent = "";
        });

        form.addEventListener("submit", async function (e) {
            e.preventDefault();
            alertEl.className = "alert d-none rounded-3 small py-2 px-3";

            const payload = {
                email: document.getElementById("contactEmail").value.trim(),
                title: document.getElementById("contactTitle").value.trim(),
                address: document.getElementById("contactAddress").value.trim(),
                description: document.getElementById("contactDescription").value.trim(),
            };

            submitBtn.disabled = true;
            submitBtn.textContent = "Sending...";

            try {
                const res = await fetch("/api/support/contact/", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(payload),
                });
                let data = {};
                try { data = await res.json(); } catch {}

                if (res.ok) {
                    showAlert("success", data.message || "Your message has been sent!");
                    form.reset();
                } else {
                    const firstErr = data.message || data.detail || Object.values(data).flat()[0] || `Could not send message (HTTP ${res.status}). Please try again.`;
                    showAlert("danger", String(firstErr));
                }
            } catch {
                showAlert("danger", "Unable to connect to Agrivision server.");
            } finally {
                submitBtn.disabled = false;
                submitBtn.textContent = "Send Message →";
            }
        });
    }
});
