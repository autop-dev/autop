# Connect a runner

Use this path when someone else already operates the Autop control plane and console. The runner drives Claude Code, Codex, or Gemini CLI on your machine. Your provider login stays on that machine; the runner does not send it to the control plane.

1. **Prerequisites**

Have a GitHub organisation you own, an organisation-owned Projects v2 board, and at least one of Claude Code, Codex, or Gemini CLI installed and signed in. The repositories you want Autop to use must belong to the organisation, and the board needs Status and Priority fields.

The hosted instance at [app.autop.dev](https://app.autop.dev) is invitation-only during alpha. Your GitHub account must be admitted before you can install the Apps or continue setup. If you have not been admitted, use the sign-in step below to join the waitlist.

Not verified here: 2026-11-29 — requires a GitHub organisation, a Projects v2 board, and a provider CLI login owned by the reader.

2. **Sign in to the console**

Open [app.autop.dev](https://app.autop.dev) and choose **Sign in with GitHub**. If your account has not been admitted, signing in records it on the waitlist; sign-in alone does not grant access. Wait for admission at the console before proceeding to App installation.

Once admitted, continue with the organisation you own. Autop works with organisation-owned boards, not a Projects board on a personal account.

Not verified here: 2026-11-29 — requires browser sign-in to GitHub, hosted alpha admission, and an owned organisation.

3. **Install the three GitHub Apps**

In **Organisations**, install all three Apps on the same organisation and give each access to the repositories the project will use:

- **Autop ATC** receives organisation, repository, issue, pull-request, review, check, workflow, and Projects events and coordinates the board and control plane.
- **Autop Coder** gives runner jobs short-lived publishing access for branches, issues, workflows, checks, and draft pull requests.
- **Autop Reviewer** reads the proposed change and posts the independent review result.

Return to the console and confirm that all three installations are active before continuing.

Not verified here: 2026-11-29 — requires browser-based GitHub App installation by an organisation owner.

4. **Create the project**

Choose **Projects → New project**. Select the organisation, repositories, organisation-owned Projects v2 board, and a control repository in that organisation. Create the project only after the console shows that all three Apps cover every selected repository.

Not verified here: 2026-11-29 — requires browser access to an App-connected organisation and its board.

5. **Install the runner**

On the macOS or Linux machine that will run coding agents, the shortest path is `curl -fsSL https://autop.dev/install.sh | sh`. It installs the `autop-runner` package and continues into `autop runner setup`. You may first download and inspect the script if you do not want to pipe it directly to a shell.

For the manual package path, create a virtual environment with `python3 -m venv .venv`, install with `.venv/bin/pip install autop-runner`, confirm it with `.venv/bin/autop --version`, and inspect the wizard with `.venv/bin/autop runner setup --help`. Then run `.venv/bin/autop runner setup`. The container execution mode is the default; direct-host execution is an explicit opt-in with a weaker confinement boundary.

Verified: 2026-11-29 — the manual path created a Python 3.13.18 virtual environment, installed `autop-runner` 0.2.49, reported `autop 0.2.49`, and displayed `autop runner setup` help. The one-line installer was not run because it continues into interactive enrolment.

6. **Enrol the runner**

In the console choose **Runners → New runner → Create runner** and copy the single-use enrolment value. For the manual package path, run `.venv/bin/autop runner setup` on the runner machine, provide the value only at its hidden prompt, and wait for setup to report that the runner registered. Setup does not ask for provider sign-in; the existing Claude Code, Codex, or Gemini CLI login remains on the runner machine.

Not verified here: 2026-11-29 — requires a browser-created enrolment value, a live control plane, and an interactive runner setup; container mode also requires Docker.

7. **File a first issue**

Create an issue in a repository included in the project. Add it to the configured organisation board, set Status to **Todo**, and apply one supported priority label. The online runner should claim it, work in a local clone, and open a draft pull request for review.

Not verified here: 2026-11-29 — requires a live project, board, repository, runner, and GitHub browser session.

See [verification.md](verification.md) for the command log and the exact point where manual verification must continue.
