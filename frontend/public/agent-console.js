(function () {
  "use strict";

  const panel = document.createElement("section");

  panel.style.cssText = `
    margin:16px;
    padding:18px;
    border:1px solid #29343e;
    border-radius:12px;
    background:#10171f;
    color:#e7ebef;
  `;

  panel.innerHTML = `
    <h3 style="color:#5ccfd6;margin:0 0 12px">
      Live AI Agent Console
    </h3>

    <p>Execute a real AI request through AgentGuard.</p>

    <textarea id="agent-prompt"
      maxlength="20000"
      placeholder="Calculate 125 multiplied by 48"
      style="width:100%;min-height:100px;
      box-sizing:border-box;padding:12px;
      background:#0a0e13;color:#e7ebef;
      border:1px solid #29343e;
      border-radius:8px"></textarea>

    <div style="display:flex;gap:10px;
      flex-wrap:wrap;margin:12px 0">
      <button id="preview-route">Preview routing</button>
      <button id="run-chat">Run smart chat</button>
      <button id="run-agent">Run AI agent</button>
    </div>

    <p id="agent-status" role="status">Ready</p>

    <pre id="agent-result"
      style="white-space:pre-wrap;
      overflow-wrap:anywhere;
      padding:12px;background:#0a0e13;
      border-radius:8px"></pre>
  `;

  document.body.appendChild(panel);

  const prompt = document.getElementById("agent-prompt");
  const status = document.getElementById("agent-status");
  const result = document.getElementById("agent-result");
  const buttons = panel.querySelectorAll("button");

  // Prevent Arena keyboard shortcuts while typing.
  panel.addEventListener("keydown", function (event) {
    event.stopPropagation();
  });

  async function execute(path) {
    const value = prompt.value.trim();

    if (!value) {
      status.textContent = "Please enter a prompt.";
      return;
    }

    buttons.forEach(b => b.disabled = true);
    status.textContent = "Processing...";
    status.style.color = "#5ccfd6";
    result.textContent = "";

    try {
      const response = await fetch(
        "/api/agentguard" + path,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({prompt: value}),
          signal: AbortSignal.timeout(160000)
        }
      );

      const data = await response.json();

      if (!response.ok) {
        status.textContent =
          response.status === 403
            ? "Blocked by security policy"
            : "Request failed: HTTP " + response.status;

        status.style.color = "#e5534b";
        result.textContent = JSON.stringify(data, null, 2);
        return;
      }

      status.textContent =
        data.completed === false
          ? "Execution incomplete"
          : "Response received";

      status.style.color =
        data.completed === false ? "#d9a441" : "#74b87e";

      result.textContent = JSON.stringify(data, null, 2);

    } catch (error) {
      status.textContent = "Request unavailable or timed out.";
      status.style.color = "#e5534b";
      result.textContent = error.message;
    } finally {
      buttons.forEach(b => b.disabled = false);
    }
  }

  document.getElementById("preview-route")
    .addEventListener("click", () => execute("/v1/route"));

  document.getElementById("run-chat")
    .addEventListener("click", () => execute("/v1/chat/auto"));

  document.getElementById("run-agent")
    .addEventListener("click", () => execute("/v1/agents/multi"));

})();
