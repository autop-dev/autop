# Autop

Autop is a development autopilot: put an issue on your GitHub Projects board, a coding agent on your own machine implements it, a second model reviews it, the agent revises, and you get a pull request that is ready to merge.

You decide what gets merged and when something needs your attention.

## Demo: one issue, from the board to a merged pull request

This is a demo with fictional names. It shows the stages a real issue goes through.

1. **Board.** The issue `acme/shop#42`, “Add CSV export to the invoices page”, sits on the `acme` organisation's Projects board with Status `Todo` and a priority label. Autop picks Todo cards in priority order.

2. **Implementation.** The runner on your machine claims the job, creates a worktree, and runs your coding-agent CLI on it. The agent implements the change, reviews its own diff, and runs the repository's gates.

3. **Draft pull request.** The agent pushes a branch and opens a draft pull request, `acme/shop#43`, as the Autop Coder app.

4. **Review.** A second model reviews the draft. Its findings are graded blocking, should or nit, and the verdict is posted on the pull request as the Autop Reviewer app.

5. **Revision.** The agent addresses the blocking findings and pushes again; the new head is reviewed again. In this demo, the first review finds that the export ignores the date filter; the revision fixes it and adds a test.

6. **Ready.** When no blocker remains, the pull request is marked ready for review. Required checks and approvals still gate the merge.

7. **Merge.** You merge it, or Autop merges it if you turned automerge on for the project. If something needs a decision only you can make, the issue is labelled `needs-human` and waits for you.

## Works alongside your team

You don't have to change how your team works to try Autop. It runs in parallel with the process you already have, on the same board, repositories and pull requests, and you decide how much of the path it handles.

- **Same board, same repositories.** Autop picks only `Todo` cards that carry a priority label, and never one labelled `human-task`. Everything else stays with your team. Its work arrives as ordinary pull requests, so people and Autop can work in the same repositories at the same time.
- **Your reviewers.** People review an Autop pull request like any other. By default the agent addresses review comments from anyone with write access to the repository, and you can add the review bots you already trust as feedback sources.
- **Your gates.** The agent runs the repository's own checks before it publishes, and your required checks and approvals still gate the merge. You also set how strict Autop's own review is, per repository: which finding severity (blocking, should or nit) holds a pull request back.
- **Your merge rules.** Nothing merges automatically until you add a rule. Rules are per target branch and can require the Autop Reviewer's approval, a named person's approval, or both, or hand the merge to GitHub's own auto-merge. Changes to restricted paths such as workflows, migrations and deployment files wait for a person.

## Why I built Autop

I built Autop for my own projects. I wanted to be able to put an issue on my GitHub board, let a coding agent on my machine pick it up, and come back to a pull request that had already been through review and revision. I still wanted to decide what gets merged and when something needs my attention.

I use Autop for my own work, and that's enough reason for me to keep building it. I'm opening the source because I'd like other developers to be able to run it, see how it works, and change the parts that don't fit how they work. I'm also curious what I've missed by building it around my own projects.

Suggestions and feature ideas are welcome, even if you don't plan to write the code yourself. If you try Autop and get stuck, I'd like to know where. If you want it to do something new, tell me what you were trying to get done and how you handle it today. That gives me something concrete to design around.

## How it fits together

```
 GitHub (your organisation)
   issues · Projects board · pull requests
        │  webhooks                      ▲  push / pull request / review verdict
        ▼                                │  as the Autop GitHub Apps
 Control plane (atc)                     │
   schedules jobs · holds leases · moves the board
   posts review verdicts · merges · no model calls, no clones
        ▲
        │  outbound long-poll (the runner only connects out)
        │
 Your machine (runner, `autop`)
   clones and worktrees · your coding-agent CLI · hooks and command guards
   your provider login stays here
```

**On your machine.** The runner (`autop`), the repository clones and worktrees, and the coding-agent CLI you already use—Claude Code, Codex or Gemini CLI—run on your machine. Every model call happens here.

**In the control plane.** Scheduling, leases, the board, review-verdict posting, merges, and the private keys of the three GitHub Apps live in the control plane. It never clones a repository and never calls a model. State lives in PostgreSQL.

**Where credentials stay.** Your provider CLI login and keys stay on your machine; the runner does not read, copy or proxy them, and they are never sent to the control plane. Publishing uses short-lived, per-job GitHub App tokens that the runner fetches on demand and does not store.

## Repositories

| Repository | Role |
|---|---|
| [`autop`](https://github.com/autop-dev/autop) | Start here: docs, architecture, feedback |
| [`runner`](https://github.com/autop-dev/runner) | runs the jobs on your machine |
| [`atc`](https://github.com/autop-dev/atc) | control plane and API |
| [`web`](https://github.com/autop-dev/web) | console |
| [`landing`](https://github.com/autop-dev/landing) | public site |
| [`skills`](https://github.com/autop-dev/skills) | skills for filing work from your own agent |
| [`control`](https://github.com/autop-dev/control) | how Autop develops itself |

## Getting started

There are two paths: connect a runner on your machine to an existing Autop instance, or host Autop independently from source.

- [Connect a runner](docs/connect-a-runner.md) for the shortest path to an existing Autop instance.
- [Self-host Autop](docs/self-hosting.md) to operate the control plane and console from source.
- [Guide verification](docs/verification.md) shows the last verified and first unverified step of each path.

## Feedback

Ideas, missing workflows and setup problems are welcome at the [feedback home](https://github.com/autop-dev/autop/issues/new/choose). A short description is enough. See [CONTRIBUTING.md](CONTRIBUTING.md) for feedback and code contribution routes.

## Security

Please report suspected vulnerabilities through the [private security channel](https://github.com/autop-dev/autop/security/advisories/new). See [SECURITY.md](SECURITY.md) for what to include. Do not open a public issue.
