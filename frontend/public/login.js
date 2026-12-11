"use strict";

const form = document.getElementById("login-form");
const status = document.getElementById("status");
const button = document.getElementById("submit");

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    button.disabled = true;
    status.textContent = "Authenticating...";

    try {
        const response = await fetch(
            "/api/agentguard/v1/auth/login",
            {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    username: document.getElementById("username").value,
                    password: document.getElementById("password").value
                }),
                cache: "no-store"
            }
        );

        if (response.ok) {
            window.location.replace("/admin.html");
        } else if (response.status === 401) {
            status.textContent = "Invalid username or password.";
        } else if (response.status === 429) {
            status.textContent = "Too many attempts. Try again later.";
        } else {
            status.textContent = "Authentication unavailable.";
        }

    } catch {
        status.textContent = "Unable to connect to the server.";
    } finally {
        document.getElementById("password").value = "";
        button.disabled = false;
    }
});
