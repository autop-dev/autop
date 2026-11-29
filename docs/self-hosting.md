# Self-host Autop

Use this path when you will operate the control plane and console yourself. Independent hosting is not yet packaged: there is no supported installer or release bundle for the control plane and console, so you must build them from the `atc` and `web` source repositories and provide the infrastructure, configuration, TLS, backups, and upgrades.

The runner drives Claude Code, Codex, or Gemini CLI. Their logins stay on each runner machine and must never be placed in the control-plane environment.

1. **Provide the infrastructure**

Provide PostgreSQL 17 and a stable public HTTPS endpoint that GitHub can reach for App webhooks and that runners can reach for API calls. Keep PostgreSQL private to the stack. The endpoint must route the three App webhook paths under `/webhooks/github/` and the control-plane API.

Not verified here: 2026-11-29 — requires Docker or another PostgreSQL 17 deployment and a public HTTPS endpoint.

2. **Register three GitHub Apps**

Register three Apps owned by the host, give each its own private key and webhook secret, and use the public endpoint for its webhook URL. The roles, permissions, and subscribed events below are the registrations inspected by `atc/scripts/setup_github_apps.py`:

| App role | Repository and organisation permissions | Events |
|---|---|---|
| ATC | `actions: read`; `administration: read`; `checks: read`; `contents: write`; `issues: write`; `members: read`; `metadata: read`; `organization_projects: write`; `pull_requests: write`; `statuses: write` | `check_run`; `check_suite`; `issues`; `issue_comment`; `issue_dependencies`; `issue_relates_to`; `membership`; `organization`; `projects_v2`; `projects_v2_item`; `projects_v2_status_update`; `pull_request`; `pull_request_review`; `pull_request_review_comment`; `pull_request_review_thread`; `push`; `repository`; `status`; `sub_issues`; `workflow_run` |
| Coder | `actions: read`; `checks: read`; `contents: write`; `issues: write`; `metadata: read`; `pull_requests: write`; `workflows: write` | No webhook events |
| Reviewer | `checks: read`; `contents: read`; `issues: read`; `metadata: read`; `pull_requests: write` | No webhook events |

Use a distinct webhook path for each role: `/webhooks/github/atc`, `/webhooks/github/coder`, and `/webhooks/github/reviewer`.

Not verified here: 2026-11-29 — requires browser-based GitHub App registration, private keys, webhook secrets, and a public endpoint.

3. **Configure the control plane**

The control plane reads the following setting names from `atc/atc/settings.py`. Supply their values through your secret/configuration system; no values are published here.

| Setting names | Purpose |
|---|---|
| `ATC_DATABASE_URL`, `ATC_PUBLIC_URL`, `ATC_WEB_ORIGIN`, `ATC_SESSION_SECRET` | Database connection, public API origin, console origin, and session signing |
| `ATC_EVENT_RETENTION_DAYS`, `ATC_SESSION_TTL_SECONDS` | Event and session retention |
| `ATC_RUNNER_CLAIM_WAIT_SECONDS`, `ATC_RUNNER_LEASE_SECONDS`, `ATC_RUNNER_HEARTBEAT_SECONDS` | Runner long-polling, leases, and heartbeats |
| `ATC_DB_POOL_SIZE`, `ATC_PROVIDER_FALLBACK_COOLDOWN_SECONDS` | Database pool and provider fallback timing |
| `ATC_SIGNUP_ALLOWLIST`, `ATC_BUILD` | Tenant signup policy and deployed-build identity |
| `ATC_CLIENT_ID`, `ATC_CLIENT_SECRET` | GitHub OAuth for console sign-in |
| `ATC_GITHUB_API_URL`, `ATC_GITHUB_WEB_URL`, `ATC_RUNNER_INDEX_URL` | GitHub API, GitHub web, and runner package-index locations |
| `ATC_APP_ID`, `ATC_APP_SLUG`, `ATC_PRIVATE_KEY_PATH`, `ATC_WEBHOOK_SECRET` | ATC App identity, key path, and webhook verification |
| `ATC_CODER_APP_ID`, `ATC_CODER_APP_SLUG`, `ATC_CODER_PRIVATE_KEY_PATH`, `ATC_CODER_WEBHOOK_SECRET`, `ATC_CODER_BOT_USER_ID` | Coder App identity, key path, webhook verification, and bot account identity |
| `ATC_REVIEWER_APP_ID`, `ATC_REVIEWER_APP_SLUG`, `ATC_REVIEWER_PRIVATE_KEY_PATH`, `ATC_REVIEWER_WEBHOOK_SECRET` | Reviewer App identity, key path, and webhook verification |

Do not put provider API keys, provider CLI logins, personal GitHub tokens, or runner enrolment values in the control-plane environment.

Not verified here: 2026-11-29 — requires host-owned secrets, App registrations, and public origins; this guide intentionally records no setting values.

4. **Start the Compose stack**

From an `atc` source checkout, prepare `deploy/.env` and the three App private-key files, then validate with `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q`. Keep `-q`: resolved configuration can contain secrets. Start it with `docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod up -d`.

The production profile contains PostgreSQL 17, a one-shot schema migration, the ATC API, Caddy for public HTTPS, and encrypted backup support. Migration must succeed before ATC starts; Caddy waits for ATC readiness and is the only service that publishes ports. A separate development profile provides `postgres-dev` on loopback.

Not verified here: 2026-11-29 — Docker was not available in this job, so the Compose file could not be validated or started.

5. **Serve the console against the plane**

From a `web` source checkout, install dependencies with `npm ci`, set `VITE_API_URL` in `.env` to the public control-plane origin, and run `npm run build`. Serve the generated static build over HTTPS, set `ATC_WEB_ORIGIN` to that console origin, and sign in with GitHub to confirm the OAuth return path.

Not verified here: 2026-11-29 — requires dependency installation, a public HTTPS console and plane, GitHub OAuth, and browser sign-in.

6. **Point a runner at the plane**

On a runner machine, set `AUTOP_URL` to the public control-plane origin before using the installer or `autop runner setup`. Create the runner in your console and finish enrolment there. The runner uses the local Claude Code, Codex, or Gemini CLI login; it does not copy that login to the plane.

Not verified here: 2026-11-29 — setup help confirms that `AUTOP_URL` is accepted, but end-to-end enrolment requires the public endpoint, console, App registrations, and browser-created enrolment value.

See [verification.md](verification.md) for the command log and the exact point where manual verification must continue.
