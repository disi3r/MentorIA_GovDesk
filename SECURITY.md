# Security Policy

GovDesk is meant to handle requests from citizens to their government, so security and privacy reports are taken seriously even while the project is in alpha.

## Reporting a vulnerability

Please **do not open a public issue**. Use GitHub's private reporting: on this repository go to **Security → Report a vulnerability**. Include the affected version or commit, steps to reproduce, and the impact you expect.

You should receive an acknowledgement within 7 days. Please allow up to 90 days for a fix before public disclosure; credit is given in the changelog unless you prefer otherwise.

## Scope

In scope: anything in `src/govdesk`, including
- personal data reaching the audit log or a status lookup,
- ways to make the agent show an answer without a valid citation, or file a request without confirmation,
- tampering with the audit log that `audit-verify` does not detect,
- flaws in the bundled HTTP server.

Out of scope: the fictional sample data, and deployments that expose the demo server directly to the internet. The bundled server has no authentication, rate limiting or TLS and must sit behind a reverse proxy that provides them.

## Supported versions

Only the latest commit on `main` is supported until the first tagged release.
