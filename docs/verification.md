# Guide verification

This page records what the 2026-11-29 headless documentation job actually ran. A verification marker proves only the command or source check it names; it does not stand in for browser sign-in, GitHub App registration, a public endpoint, or a live first run.

## `docs/connect-a-runner.md`

- Last verified step: **5. Install the runner**. The manual package path completed with Python 3.13.18 and `autop-runner` 0.2.49.
- First unverified step: **1. Prerequisites**. Continue with an owned GitHub organisation, its Projects v2 board, and a signed-in provider CLI.

Command log:

```text
Verified: 2026-11-29 — python3 -m venv .autop/verification-venv; Python 3.13.18.
Verified: 2026-11-29 — .autop/verification-venv/bin/pip install autop-runner; installed autop-runner 0.2.49 from pypi.org.
Verified: 2026-11-29 — .autop/verification-venv/bin/autop --version; observed autop 0.2.49.
Verified: 2026-11-29 — .autop/verification-venv/bin/autop runner setup --help; autop 0.2.49 showed options including --url and container/direct-host execution.
```

## `docs/self-hosting.md`

- Last verified step: **none in this environment**. Source requirements were inspected, but no numbered self-hosting step completed end to end.
- First unverified step: **1. Provide the infrastructure**. Continue with PostgreSQL 17, Docker or an equivalent deployment, and a public HTTPS endpoint.

Compose log:

```text
Not verified here: 2026-11-29 — docker was not on PATH, so docker compose -f deploy/compose.yml --env-file deploy/.env --profile prod config -q was not run.
```
