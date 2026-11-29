# Launch release

## Existing tags

Tags found with `git tag --list` in the integration-branch sibling checkouts:

| Repository | Existing tags |
|---|---|
| `autop` | None |
| `runner` | `v0.1.0`, `v0.1.1`, `v0.1.2`, `v0.1.3`, `v0.1.4`, `v0.1.5`, `v0.1.6`, `v0.1.7`, `v0.1.8`, `v0.2.0`, `v0.2.1`, `v0.2.2`, `v0.2.3`, `v0.2.4`, `v0.2.5`, `v0.2.6`, `v0.2.7`, `v0.2.8`, `v0.2.9`, `v0.2.10`, `v0.2.11`, `v0.2.12`, `v0.2.13`, `v0.2.14`, `v0.2.15`, `v0.2.16`, `v0.2.17`, `v0.2.18`, `v0.2.19`, `v0.2.20`, `v0.2.21`, `v0.2.22`, `v0.2.23`, `v0.2.24`, `v0.2.25`, `v0.2.26`, `v0.2.27`, `v0.2.29`, `v0.2.30`, `v0.2.31`, `v0.2.32`, `v0.2.33`, `v0.2.34`, `v0.2.35`, `v0.2.36`, `v0.2.37`, `v0.2.38`, `v0.2.39`, `v0.2.40`, `v0.2.41`, `v0.2.42`, `v0.2.43`, `v0.2.44`, `v0.2.45`, `v0.2.46`, `v0.2.47`, `v0.2.48`, `v0.2.49` |
| `atc` | None |
| `web` | None |
| `landing` | None |
| `skills` | None |
| `control` | None |

## Recommendation

Tag the launch release on `autop-dev/autop` as `2026.12`. The date tag identifies the coordinated open-source launch while each component keeps its own versioning, including the runner's `v0.2.x` series.

## Release title

Autop is open source

## Release notes

Autop is now open source under the Apache-2.0 licence.

Autop is a development autopilot. You put an issue on your GitHub Projects
board. A coding agent on your own machine implements it, a second model reviews
the pull request, the agent revises, and you decide what gets merged.

## Why I built it, and why I'm opening it

I built Autop for my own projects. I wanted to put an issue on my board, let a
coding agent on my machine pick it up, and come back to a pull request that had
already been through review and revision. I use it for my own work, and that is
enough reason for me to keep building it.

I'm opening the source because I'd like other developers to be able to run it,
see how it works, and change the parts that don't fit how they work. I'm also
curious what I've missed by building it around my own projects.

## What is in this release

- [runner](https://github.com/autop-dev/runner) 0.2.48: runs the jobs on your machine with the coding-agent CLI you already use (Claude Code, Codex and Gemini CLI). It only connects out.
- [atc](https://github.com/autop-dev/atc) at `bdfc724`: the control plane. It schedules jobs, holds leases, moves the board, posts review verdicts and merges. It never clones a repository and never calls a model.
- [web](https://github.com/autop-dev/web) at `7b5ac8d`: the console.
- [skills](https://github.com/autop-dev/skills): skills for filing issues and epics from your own coding agent.
- [control](https://github.com/autop-dev/control): the playbook and specifications Autop's own agents work from.

Your provider login stays on your machine. The runner does not read, copy or
proxy it.

## Try it

- [Connect a runner to an existing Autop instance](https://github.com/autop-dev/autop/blob/main/docs/connect-a-runner.md)
- [Host Autop yourself](https://github.com/autop-dev/autop/blob/main/docs/self-hosting.md)

Each step in the guides says whether it was verified and how. Independent hosting is not yet packaged: there is no supported installer or release bundle for the control plane and console, so you must build them from the `atc` and `web` source repositories and provide the infrastructure, configuration, TLS, backups, and upgrades.

## Tell me what is missing

Suggestions and feature ideas are welcome, even if you don't plan to write the
code. If you get stuck, I'd like to know where:
https://github.com/autop-dev/autop/issues/new/choose

Which step between picking up an issue and merging the PR do you still handle by hand?
