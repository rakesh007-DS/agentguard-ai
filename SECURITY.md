# Security policy

## Reporting a vulnerability

Please do not open a public issue for security problems. Use GitHub's private reporting: open the **Security** tab of this repository and choose **Report a vulnerability**. Include the affected endpoint or file, steps to reproduce and the impact you observed. You will get an acknowledgement as soon as possible.

## Scope

In scope: the FastAPI backend, the Next.js frontend, the Docker configuration and the GitHub Actions workflows in this repository.

## Handling secrets

- Never commit real keys. `.env` is git-ignored and `.env.example` ships with empty values.
- Set `AGENTGUARD_AUTH_REQUIRED=true` and a strong `AGENTGUARD_ACCESS_KEY` for any deployment reachable from the internet.
- Enable `AGENTGUARD_RATE_LIMIT_ENABLED` for public deployments.
- Rotate any key that was ever pasted into a prompt. The firewall flags Groq, OpenRouter and GitHub tokens in prompts, but flagged is not the same as safe.

## Design notes

See the [security model](README.md#security-model) in the README for the request checks, the default-deny tool policy and the human approval flow.
