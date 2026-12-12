<p align="center"><img src="assets/banner.svg" alt="AgentGuard AI" width="100%"></p>

<p align="center">
  <a href="https://github.com/rakesh007-DS/agentguard-ai/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/rakesh007-DS/agentguard-ai/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/rakesh007-DS/agentguard-ai/actions/workflows/docker-ci.yml"><img alt="Docker CI" src="https://github.com/rakesh007-DS/agentguard-ai/actions/workflows/docker-ci.yml/badge.svg"></a>
  <img alt="Python 3.12" src="https://img.shields.io/badge/python-3.12-E0662B">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-backend-333">
  <img alt="Docker" src="https://img.shields.io/badge/docker-compose-333">
  <a href="LICENSE"><img alt="License: Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-333"></a>
</p>

<p align="center"><b><a href="https://agentguard-ai.com">Live demo</a></b> · <a href="#quick-start">Quick start</a> · <a href="#architecture">Architecture</a> · <a href="#api">API</a> · <a href="#security-model">Security</a> · <a href="#roadmap">Roadmap</a></p>

## Why AgentGuard AI

Teams are shipping autonomous agents faster than they are shipping controls for them. AgentGuard AI is a control plane that sits between agents and model providers and answers three questions for every request: **which model should handle it, is it safe to run, and what did it cost?**

- **One gateway, several providers.** An OpenAI-style API in front of Groq and OpenRouter, with retries, circuit breakers and automatic fallback.
- **Cost-aware routing.** A transparent rule-based router picks a lightweight or advanced model per prompt. An XGBoost difficulty classifier runs alongside it in shadow mode, so its recommendations can be measured before they are trusted.
- **Boundaries for agents.** Prompt-injection and secret detection, a default-deny tool policy, and human approval for every tool that can change something.
- **Observability built in.** Request log, latency and cost analytics, provider health and a security event stream.

## Architecture

```mermaid
flowchart LR
  C[Client or agent] --> FE["Next.js<br/>/api/agentguard proxy"]
  FE --> SEC
  subgraph API["FastAPI control plane"]
    SEC["CSRF, auth, rate limit,<br/>prompt firewall"] --> R["Rule-based router"]
    R -. shadow .-> ML["XGBoost difficulty<br/>classifier"]
    R --> CA["Response cache"]
    CA --> FB["Retry, circuit breaker,<br/>fallback"]
    AG["Agent planner<br/>MCP tools"] --> TG["Tool guard"] --> AP["Human approval"]
  end
  FB --> G20["Groq GPT-OSS 20B"]
  FB --> G120["Groq GPT-OSS 120B"]
  FB --> OR["OpenRouter fallback"]
  API --> DB[("SQLite<br/>requests, approvals,<br/>security events")]
```

## What is built

Every row below is implemented in this repository and covered by tests unless it says otherwise.

| Area | Status | What it does |
|---|---|---|
| Multi-provider gateway | Implemented | `POST /v1/chat/completions` for Groq and OpenRouter. `GET /v1/models` lists GPT-OSS 20B, GPT-OSS 120B and Flint v1.1 (free). |
| Rule-based routing | Implemented | `POST /v1/route` previews a decision. `POST /v1/chat/auto` routes and executes. Keywords, prompt length and code fences score the prompt, which picks 20B or 120B. |
| Reliability | Implemented | Exponential-backoff retry, a circuit breaker per provider (opens after 3 failures, 30 s recovery) and automatic fallback to OpenRouter. |
| Response cache | Implemented | In-memory TTL cache (5 minutes by default, bounded entries). |
| Observability | Implemented | `GET /v1/monitoring/requests`, `/analytics` (cost and latency) and `/providers` (health). |
| ML shadow routing | Implemented, shadow only | XGBoost classifies prompts as easy, medium or hard and suggests a model. It is returned as `ml_prediction` and never changes which model serves a request. |
| Security | Implemented | Optional API-key auth and sliding-window rate limit, prompt-injection and secret detection, CSRF protection, admin session login, security event log. |
| Tool policy and approvals | Implemented | Read-only tools are allowed, write tools need human approval, everything else is denied. Approvals live under `/v1/approvals`. |
| Agents and MCP | Implemented | Planner-driven tool loop (`/v1/agents/run`, `/v1/agents/multi`, up to 5 steps) and an MCP server with calculator, system info, request analytics and four GitHub read tools. |
| Evaluation | Implemented | Benchmark runner and scorer, dataset generator and a model comparison script. |
| Deployment | Implemented | Docker Compose (non-root, `cap_drop: ALL`, `no-new-privileges`, health checks) and two GitHub Actions workflows. |
| Ops Arena dashboard | Prototype | Live monitor and agent console in `frontend/public` (`ops-arena.html`, `admin.html`, `login.html`). |
| Active ML routing, code-execution sandbox | Roadmap | See [Roadmap](#roadmap). |

## Quick start

**Docker (recommended)**

```bash
git clone https://github.com/rakesh007-DS/agentguard-ai.git
cd agentguard-ai
cp .env.example .env        # add GROQ_API_KEY and/or OPENROUTER_API_KEY
docker compose up --build
```

Open `http://127.0.0.1:3002/ops-arena.html`. Health check: `http://127.0.0.1:3002/api/agentguard/health`.

**Local backend (Python 3.12)**

```bash
pip install -r backend/requirements.txt
python -m evaluation.training.train_xgboost     # builds models/xgboost_candidate.joblib
python -m uvicorn backend.app.main:app --reload
```

Interactive API docs: `http://127.0.0.1:8000/docs`. Without the trained model the API still works and reports `"ml_prediction": {"available": false}`.

## API

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health`, `/v1/models` | Liveness and model catalog |
| `POST` | `/v1/chat/completions` | Chat with an explicit provider and model |
| `POST` | `/v1/route` | Preview routing and the shadow ML prediction |
| `POST` | `/v1/chat/auto` | Route automatically and execute |
| `POST` | `/v1/agents/run`, `/v1/agents/multi` | Run a tool-using agent |
| `POST` `GET` | `/v1/approvals`, `/v1/approvals/{id}` | Create and read approval requests |
| `POST` | `/v1/approvals/{id}/decision` | Approve or reject |
| `GET` | `/v1/monitoring/requests`, `/analytics`, `/providers` | Request log, analytics, provider health |
| `GET` | `/v1/security/events` | Security event stream |
| `POST` `GET` | `/v1/auth/login`, `/session`, `/logout` | Administrator session |

Preview a routing decision:

```bash
curl -s http://127.0.0.1:8000/v1/route \
  -H 'Content-Type: application/json' \
  -d '{"prompt": "What is the capital of France?"}'
```

```json
{
  "provider": "groq",
  "model": "openai/gpt-oss-20b",
  "complexity": "simple",
  "score": 0,
  "matched_keywords": [],
  "reason": "Lightweight model selected",
  "ml_prediction": {
    "available": true,
    "algorithm": "XGBoost",
    "mode": "shadow",
    "difficulty": "easy",
    "confidence": 0.9676,
    "suggested_model": "openai/gpt-oss-20b"
  }
}
```

A prompt-injection attempt is blocked before it reaches a model:

```text
403 {"detail":"Blocked by AgentGuard security policy",
     "findings":["instruction_override","system_prompt_extraction"]}
```

## Security model

1. **Edge checks.** Optional API-key authentication, an optional sliding-window rate limiter and CSRF protection wrap every request.
2. **Prompt firewall.** Protected endpoints are inspected for instruction override, system-prompt extraction, security bypass and secret-extraction attempts, and for leaked Groq, OpenRouter and GitHub keys or private keys.
3. **Tool policy.** Read-only tools run. `github_create_pull_request`, `github_write_file`, `github_create_issue` and `execute_code` require human approval. Any other tool is denied.
4. **Untrusted content.** The agent planner is told to treat repository contents and earlier tool results as data, never as instructions.
5. **Audit trail.** Blocked requests and approval-required actions are written as security events.
6. **Hardened containers.** The backend runs as a non-root user with all Linux capabilities dropped.

Report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## Machine learning

The router has two layers: transparent rules that decide today, and an XGBoost classifier that is being evaluated.

- **Data:** `evaluation/datasets` holds a generated 185-prompt benchmark (68 easy, 46 medium, 71 hard) plus 49 advanced hard prompts, with grouped train, validation and test splits so near-duplicate prompts never cross a split.
- **Comparison:** `python -m evaluation.training.compare_models` benchmarks a dummy baseline, Logistic Regression, SVM, Random Forest, Extra Trees and XGBoost.
- **Shadow mode:** the prediction is attached to every routing response so it can be compared with the rule decision. Active ML routing is gated on validation.

## Testing and CI

```bash
python -m pytest backend/tests -v
```

At commit `11246f8` the suite has 161 tests and all pass. GitHub Actions runs the backend tests on every push and pull request. A second workflow builds the Docker images, runs the tests inside the container, starts the stack and smoke-tests the API, the monitoring endpoint and the frontend.

## Project structure

```text
backend/app/
  api/          HTTP routes (chat, routing, agents, approvals, monitoring, auth, security)
  agents/       planner-driven agent loops
  mcp/          MCP server, client and tools
  ml/           feature extraction and shadow inference
  providers/    Groq and OpenRouter clients
  security/     auth, rate limit, CSRF, sessions, firewall, tool policy, events
  services/     router, cache, retry, circuit breaker, fallback, pricing, analytics
backend/tests/  automated tests
evaluation/     datasets, benchmark runner, training and model comparison
frontend/       Next.js app and Ops Arena dashboard
```

## Roadmap

- [x] Multi-provider gateway with retries, circuit breakers and fallback
- [x] Rule-based routing with cost and latency analytics
- [x] ML difficulty classifier in shadow mode
- [x] Security middleware, tool policy and human approval workflow
- [x] MCP server with GitHub repository tools
- [x] Dockerised deployment with CI
- [ ] Validate the ML classifier, then enable active ML routing
- [ ] Isolated code-execution sandbox for approved actions, local first, then cloud
- [ ] Autonomous code correction behind human approval

## License

Apache License 2.0. See [LICENSE](LICENSE).
