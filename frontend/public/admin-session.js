"use strict";

(async function () {
    const API = "/api/agentguard/v1/auth";

    try {
        const response = await fetch(API + "/session", {
            credentials: "same-origin",
            cache: "no-store"
        });

        if (!response.ok) {
            window.location.replace("/login.html");
            return;
        }

        const bar = document.createElement("section");

        bar.style.cssText = `
            display:flex;
            align-items:center;
            justify-content:space-between;
            gap:16px;
            padding:16px 24px;
            margin:16px;
            background:#10171f;
            border:1px solid #29343e;
            color:#e7ebef;
        `;

        bar.innerHTML = `
            <span style="color:#39d0d8">
                Authenticated operator
            </span>
            <button id="operator-logout">
                Sign out
            </button>
        `;

        document.body.appendChild(bar);

        document.getElementById("operator-logout")
            .addEventListener("click", async () => {
                try {
                    const response = await fetch(API + "/logout", {
                        method: "POST",
                        credentials: "same-origin",
                        cache: "no-store"
                    });

                    if (!response.ok) {
                        throw new Error("Logout failed");
                    }

                    window.location.replace("/login.html");
                } catch {
                    alert("Unable to sign out. Please try again.");
                }
            });

        for (const source of [
            "/live-monitor.js",
            "/agent-console.js"
        ]) {
            const script = document.createElement("script");
            script.src = source;
            document.body.appendChild(script);
        }

    } catch {
        window.location.replace("/login.html");
    }
})();
