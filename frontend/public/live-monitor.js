(function () {
  "use strict";

  const API = "/api/agentguard";

  const panel = document.createElement("section");

  panel.style.cssText = `
    margin: 16px;
    padding: 18px;
    border: 1px solid #29343e;
    border-radius: 12px;
    background: #10171f;
    color: #e7ebef;
    font-family: inherit;
  `;

  panel.innerHTML = `
    <h3 style="color:#5ccfd6;margin:0 0 12px">
      Live Backend Telemetry
    </h3>
    <p id="backend-status">Connecting...</p>
    <div id="backend-metrics"
      style="display:grid;
      grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
      gap:12px">
    </div>
    <p id="backend-updated"
      style="font-size:12px;opacity:.65">
    </p>
  `;

  document.body.appendChild(panel);

  const status = document.getElementById("backend-status");
  const metrics = document.getElementById("backend-metrics");
  const updated = document.getElementById("backend-updated");

  async function get(path) {
    const response = await fetch(API + path, {
      cache: "no-store",
      signal: AbortSignal.timeout(8000)
    });

    if (!response.ok) {
      throw new Error("HTTP " + response.status);
    }

    return response.json();
  }

  function metric(label, value) {
    const box = document.createElement("div");

    box.style.cssText = `
      padding:12px;
      border:1px solid #29343e;
      border-radius:8px;
    `;

    const name = document.createElement("div");
    name.style.cssText = "font-size:12px;opacity:.65";
    name.textContent = label;

    const number = document.createElement("div");
    number.style.cssText =
      "font-size:22px;color:#5ccfd6;margin-top:6px";
    number.textContent = String(value);

    box.append(name, number);
    return box;
  }

  async function refresh() {
    try {
      const [health, analytics, providers, security, approvals] =
        await Promise.all([
          get("/health"),
          get("/v1/monitoring/analytics"),
          get("/v1/monitoring/providers"),
          get("/v1/security/events"),
          get("/v1/approvals")
        ]);

      const s = analytics.summary;

      status.textContent =
        health.status === "healthy"
          ? "● Backend connected"
          : "Backend status: " + health.status;

      status.style.color = "#74b87e";

      metrics.replaceChildren(
        metric("Recorded requests", s.total_requests),
        metric("Success rate", s.success_rate + "%"),
        metric("Average latency",
          s.average_latency_ms == null
            ? "N/A"
            : s.average_latency_ms + " ms"),
        metric("Total tokens", s.total_tokens),
        metric("Cache hits", s.cache_hits ?? 0),
        metric("Cache hit rate",
          (s.cache_hit_rate ?? 0) + "%"),
        metric("Fallback requests", s.fallback_requests),
        metric("Security events (recent)", security.count),
        metric("Approval records (recent)", approvals.count),
        metric("Estimated recorded cost",
          s.estimated_cost_usd == null
            ? "Not recorded"
            : "$" + s.estimated_cost_usd.toFixed(6)),
        metric("Groq circuit", providers.groq.state),
        metric("OpenRouter circuit", providers.openrouter.state)
      );

      updated.textContent =
        "Real API data · Updated " +
        new Date().toLocaleTimeString();

    } catch (error) {
      status.textContent = "● Backend connection unavailable";
      status.style.color = "#e5534b";
      updated.textContent = "Live data unavailable or stale.";
    } finally {
      setTimeout(refresh, 5000);
    }
  }

  refresh();
})();
