# Repository instructions

## Purpose

This is Autop's canonical public repository. It carries the product overview, architecture, documentation, policies and release material. It carries no runtime code.

## Working rules

Public wording comes from the copy contract in the commit-pinned specification. Keep that wording aligned when editing public material. Never add host identifiers, addresses, credentials or private audit findings.

Use only the Python standard library for repository checks. Keep changes scoped to documentation and repository-maintenance tooling.

## Gate

Run this single gate command:

```sh
python3 scripts/check_repo.py && python3 -m unittest discover -s tests -v
```
