# Announcements

## LinkedIn

```text
I've open-sourced Autop.

I built it for my own projects. I wanted to put an issue on my GitHub board, let a coding agent on my machine pick it up, and come back to a pull request that had already been through review and revision. I still wanted to decide what gets merged and when something needs my attention.

That is what it does. The agent runs on your own machine, with the CLI you already use. A second model reviews the pull request and the agent revises before it reaches you. A small control plane does the scheduling and never sees your provider login.

I use it for my own work, and that's enough reason for me to keep building it. I'm opening the source because I'd like other developers to be able to run it, see how it works, and change the parts that don't fit how they work. I'm also curious what I've missed by building it around my own projects.

If you try it and get stuck, tell me where. If you want it to do something new, tell me what you were trying to get done and how you handle it today.

https://github.com/autop-dev/autop

Which step between picking up an issue and merging the PR do you still handle by hand?
```

## X

```text
I built Autop for my projects: board issues become reviewed PRs while I decide what merges. I opened it so others can run it, change it and show me what I missed.

github.com/autop-dev/autop

Which step between picking up an issue and merging the PR do you still handle by hand?
```

## Show HN title

```text
Show HN: Autop – GitHub issues to reviewed PRs, run by agents on your machine
```

## Show HN text

```text
I built Autop for my own projects. I wanted to put an issue on my GitHub Projects board, let a coding agent on my machine pick it up, and come back to a pull request that had already been through review and revision, while still deciding myself what gets merged.

How it works:

- The Projects board is the queue. A card in Todo with a priority label is work to pick up. Epics are native sub-issues, and blocked-by links set the order.
- A runner on your machine long-polls a control plane, claims a job, makes a worktree and runs the coding-agent CLI you already use (Claude Code, Codex and Gemini CLI). It only connects out. Your provider login stays on the machine; the runner does not read or proxy it.
- The agent implements, reviews its own diff, runs the repository's gates and opens a draft pull request through a GitHub App.
- A second model reviews the draft. Findings are graded blocking, should or nit. The agent fixes the blockers and the new head is reviewed again before the pull request is marked ready.
- The control plane is deterministic: it schedules, holds leases with fencing epochs in PostgreSQL, moves the board, posts verdicts and merges if you turned automerge on. It never clones a repository and never calls a model.
- When something needs a decision only a person can make, the issue is labelled and waits.

Autop develops itself this way; the specifications its agents work from are in the control repository.

What you can try: connect a runner to an existing instance, or host the whole thing from source. The guides mark each step as verified or not, so you can see where I have only tested my own setup. Independent hosting is not yet packaged: there is no supported installer or release bundle for the control plane and console, so you must build them from the `atc` and `web` source repositories and provide the infrastructure, configuration, TLS, backups, and upgrades.

It is Apache-2.0. I use it for my own work, and I'm opening it because I'd like other developers to be able to run it, see how it works and change the parts that don't fit. I'm also curious what I've missed by building it around my own projects. Feature ideas are welcome even if you don't plan to write code: tell me what you were trying to get done and how you handle it today.

Which step between picking up an issue and merging the PR do you still handle by hand?
```
