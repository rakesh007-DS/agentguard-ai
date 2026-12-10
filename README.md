# AgentGuard AI

> Intelligent Control Plane for Autonomous AI Agents.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![License](https://img.shields.io/badge/License-Apache%202.0-green)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)

## Overview

AgentGuard AI is an open-source AI infrastructure
platform designed to make autonomous AI agents
more reliable, secure, observable and cost-efficient.

## Development Roadmap

- [x] Project initialization
- [x] FastAPI backend foundation
- [ ] Multi-provider LLM gateway
- [ ] Intelligent model routing
- [ ] MCP integration
- [ ] Autonomous GitHub agent
- [ ] Automated agent evaluations
- [ ] Machine learning cost optimization
- [ ] Security and human approval
- [ ] Real-time observability
- [ ] Developer dashboard
- [ ] Cloud deployment

## Technology Stack

### Backend
- Python 3.12
- FastAPI
- HTTPX
- Pydantic

### Planned Infrastructure
- PostgreSQL
- Redis
- Docker
- GitHub Actions
- OpenTelemetry

### Planned Frontend
- Next.js
- TypeScript
- Tailwind CSS

## Getting Started

Create a Python 3.12 environment and install dependencies:

    pip install -r backend/requirements.txt

Start the backend:

    python -m uvicorn backend.app.main:app --reload

API documentation:

    http://127.0.0.1:8000/docs

## Testing

    python -m pytest backend/tests -v

## License

Apache License 2.0

## Project Status

Currently under active development.
