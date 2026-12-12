# Contributing

Thanks for taking a look. Keep changes small, tested and easy to review.

## Setup

```bash
pip install -r backend/requirements.txt
python -m pytest backend/tests -q
```

## Workflow

1. Branch from `main` (`feature/...`, `fix/...`, `docs/...`).
2. Add or update tests for behaviour you change.
3. Run `python -m pytest backend/tests -q` and, for container changes, `docker compose build`.
4. Use conventional commit messages such as `feat: ...`, `fix: ...`, `docs: ...` or `ci: ...`.
5. Open a pull request that says what changed and why. CI must pass before merge.

## Ground rules

- Security-sensitive changes (auth, firewall, tool policy, approvals) need a test for the blocked case as well as the allowed case.
- Do not commit secrets, `.env` files, model artifacts or generated training outputs.
