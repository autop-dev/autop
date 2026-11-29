# Launch claims

Checked against the component integration branches on 2026-11-29. No contract claim was removed from the launch copy.

| Claim | Finding | Supporting source |
|---|---|---|
| the runner only makes outbound connections | Supported. The runner long-polls the plane and its public description explicitly limits it to outbound connections. | `runner/README.md`; `runner/autop_runner/client.py` |
| provider login is never read, copied or proxied | Supported. Provider CLIs inherit their own login untouched; the runner refuses a backend that would copy a provider credential. | `runner/AGENTS.md`; `runner/autop_runner/executor/runtime.py`; `runner/autop_runner/executor/external.py`; `runner/tests/test_provider_auth.py` |
| the control plane never clones and never calls a model | Supported. Those are explicit control-plane boundaries and model execution remains on runners. | `atc/AGENTS.md`; `atc/atc/settings.py`; `atc/atc/` |
| which coding-agent CLIs are driven (expected: Claude Code, Codex, Gemini CLI) | Supported: Claude Code is the native runtime; Codex and Gemini CLI are the supported external runtimes. | `runner/autop_runner/executor/runtime.py`; `runner/autop_runner/executor/external.py`; `runner/AGENTS.md` |
| a second model reviews and the agent revises | Supported. The documented lifecycle schedules independent pre-review, repair and fresh review before a pull request becomes ready. | `runner/README.md`; `runner/autop_runner/executor/pre_review.py`; `runner/autop_runner/executor/address_review.py` |
| Todo cards with a priority label are eligible and picked in priority order | Supported. Todo is a pickable board status, and eligible cards are ordered by priority before available agent slots are filled. | `atc/atc/flows/boardrules.py`; `atc/tests/test_sweep.py` |
| epics use native sub-issues and blocked-by links set work order | Supported. The plane reads GitHub's parent and sub-issue endpoints, reads native blocked-by dependencies, and orders dependency roots first. | `atc/atc/github/reads.py`; `atc/atc/flows/boardsnap.py`; `atc/atc/flows/boardrules.py` |
| control-plane leases use PostgreSQL fencing epochs | Supported. Lease epochs are strictly increasing attempt ordinals allocated under a PostgreSQL row lock, and each runner transition checks the live epoch. | `atc/atc/store/jobs.py`; `atc/atc/store/leases.py`; `atc/db/migrations/0001_control_plane.sql` |
| the control plane uses FastAPI and PostgreSQL | Supported. FastAPI serves the control-plane API and PostgreSQL is its persistent store. | `atc/pyproject.toml`; `atc/atc/api/app.py`; `atc/deploy/compose.yml` |
| the console uses React and TypeScript | Supported. The console is a TypeScript application built with React. | `web/package.json`; `web/tsconfig.json`; `web/src/main.tsx` |
| automerge is optional and per project | Supported. Project configuration uses per-target automerge rules; empty targets and a null epic finalizer disable it. | `atc/atc/projectconfig/policy.py`; `atc/atc/projectconfig/starter.json` |
| three GitHub Apps and what each does | Supported. ATC coordinates the board and plane, Coder publishes job changes and draft pull requests, and Reviewer reads changes and posts review results. | `atc/scripts/setup_github_apps.py`; `atc/atc/settings.py` |
| how someone gets access to the hosted instance (open sign-in, or waitlist) | Waitlist: access is by invitation during alpha; an unadmitted GitHub sign-in records the account for admission. | `web/src/pages/SignIn.tsx`; `web/src/pages/AdminWaitlist.tsx`; `atc/tests/test_admin_waitlist.py` |
| what is and is not packaged for independent hosting | The source contains a Compose stack and console build instructions, but no supported installer or release bundle for an independent control plane and console. | `atc/deploy/compose.yml`; `atc/deploy/README.md`; `web/README.md` |
| Autop is open source under the Apache-2.0 licence | Supported. The canonical repository and every public component carry the Apache-2.0 licence. | `LICENSE`; `runner/LICENSE`; `atc/LICENSE`; `web/LICENSE`; `landing/LICENSE`; `skills/LICENSE`; `control/LICENSE` |
| issues needing a human decision are labelled and wait | Supported. The lifecycle assigns the `needs-human` label when work requires a decision only a person can make and leaves the issue waiting. | `runner/README.md`; `control/AGENTS.md` |
