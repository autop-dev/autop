# Guide verification

This page records what was actually run or observed for each guide. A verification marker proves only the command, source check or observation it names.

## `docs/connect-a-runner.md`

- Last verified step: **7. File a first issue**. Steps 1 to 4, 6 and 7 are verified from the maintainer's own setup on the hosted instance, which Autop uses every day to develop itself; step 5 was run again with Python 3.13.14 and `autop-runner` 0.2.63.
- First unverified step: **none**. Not exercised: a walk-through from a new GitHub account, the waitlist path, a repeat of runner enrolment, and the one-line installer.

Command log:

```text
Verified: 2026-12-03 — python3.13 -m venv venv; Python 3.13.14.
Verified: 2026-12-03 — venv/bin/pip install autop-runner; installed autop-runner 0.2.63 from pypi.org.
Verified: 2026-12-03 — venv/bin/autop --version; observed autop 0.2.63.
Verified: 2026-12-03 — venv/bin/autop runner setup --help; autop 0.2.63 showed options including --url and container/direct-host execution.
Verified: 2026-12-03 — GitHub installation list for the autop-dev organisation; the three Apps are installed with access to all repositories.
Verified: 2026-12-03 — maintainer's running project and runner on the hosted instance; issues on the board were claimed, implemented, reviewed and merged.
```

Earlier log, from the 2026-11-29 headless documentation job:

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
