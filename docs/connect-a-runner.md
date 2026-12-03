# Connect a runner

Use this path when someone else already operates the Autop control plane and console. The runner drives Claude Code, Codex, or Gemini CLI on your machine. Your provider login stays on that machine; the runner does not send it to the control plane.

1. **Prerequisites**

Have a GitHub organisation you own, an organisation-owned Projects v2 board, and at least one of Claude Code, Codex, or Gemini CLI installed and signed in. The repositories you want Autop to use must belong to the organisation, and the board needs Status and Priority fields.

The hosted instance at [app.autop.dev](https://app.autop.dev) is invitation-only during alpha. Your GitHub account must be admitted before you can install the Apps or continue setup. If you have not been admitted, use the sign-in step below to join the waitlist.

Verified: 2026-12-03 — the maintainer's own setup meets these prerequisites: the `autop-dev` organisation, its organisation-owned Projects v2 board, and a signed-in provider CLI on the runner machine. This and the following markers record a setup in daily use, not a walk-through from a new account.

2. **Sign in to the console**

Open [app.autop.dev](https://app.autop.dev) and choose **Sign in with GitHub**. If your account has not been admitted, signing in records it on the waitlist; sign-in alone does not grant access. Wait for admission at the console before proceeding to App installation.

Once admitted, continue with the organisation you own. Autop works with organisation-owned boards, not a Projects board on a personal account.

Verified: 2026-12-03 — the maintainer signs in to the hosted console with GitHub and works there with the `autop-dev` organisation. The waitlist path for an account that has not been admitted was not exercised.

3. **Install the three GitHub Apps**

In **Organisations**, install all three Apps on the same organisation and give each access to the repositories the project will use:

- **Autop ATC** receives organisation, repository, issue, pull-request, review, check, workflow, and Projects events and coordinates the board and control plane.
- **Autop Coder** gives runner jobs short-lived publishing access for branches, issues, workflows, checks, and draft pull requests.
- **Autop Reviewer** reads the proposed change and posts the independent review result.

Return to the console and confirm that all three installations are active before continuing.

Verified: 2026-12-03 — all three Apps are installed on the `autop-dev` organisation with access to all of its repositories, read back from GitHub's installation list.

4. **Create the project**

Choose **Projects → New project**. Select the organisation, repositories, organisation-owned Projects v2 board, and a control repository in that organisation. Create the project only after the console shows that all three Apps cover every selected repository.

Verified: 2026-12-03 — the maintainer's project on the hosted instance selects the `autop-dev` organisation, its repositories, its board and a control repository; its repository selection was changed in the console on this date.

5. **Install the runner**

On the macOS or Linux machine that will run coding agents, the shortest path is `curl -fsSL https://autop.dev/install.sh | sh`. It installs the `autop-runner` package and continues into `autop runner setup`. You may first download and inspect the script if you do not want to pipe it directly to a shell.

For the manual package path, create a virtual environment with `python3 -m venv .venv`, install with `.venv/bin/pip install autop-runner`, confirm it with `.venv/bin/autop --version`, and inspect the wizard with `.venv/bin/autop runner setup --help`. Then run `.venv/bin/autop runner setup`. The container execution mode is the default; direct-host execution is an explicit opt-in with a weaker confinement boundary.

Verified: 2026-12-03 — the manual path created a Python 3.13.14 virtual environment, installed `autop-runner` 0.2.63, reported `autop 0.2.63`, and displayed `autop runner setup` help. The one-line installer was not run in this check because it continues into interactive enrolment.

6. **Enrol the runner**

In the console choose **Runners → New runner → Create runner** and copy the single-use enrolment value. For the manual package path, run `.venv/bin/autop runner setup` on the runner machine, provide the value only at its hidden prompt, and wait for setup to report that the runner registered. Setup does not ask for provider sign-in; the existing Claude Code, Codex, or Gemini CLI login remains on the runner machine.

Verified: 2026-12-03 — the maintainer's enrolled runner is registered with the hosted instance and claimed and completed jobs on this date. Enrolment itself was done earlier and was not repeated for this check.

7. **File a first issue**

Create an issue in a repository included in the project. Add it to the configured organisation board, set Status to **Todo**, and apply one supported priority label. The online runner should claim it, work in a local clone, and open a draft pull request for review.

Verified: 2026-12-03 — on this date issues on the `autop-dev` board were claimed by the runner, implemented in a local clone, opened as draft pull requests, reviewed and merged.

See [verification.md](verification.md) for the command log and the exact point where manual verification must continue.
