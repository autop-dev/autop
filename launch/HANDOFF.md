# Publication handoff

## What changed

- `autop`: added the public overview, architecture, feedback and security routes, setup guides, release scope, launch kit, repository checks, and this handoff.
- `runner`: prepared Apache-2.0 packaging, public policy files, README routes, provenance checks, and public wording.
- `atc`: added Apache-2.0 and public policy files, README routes, provenance checks, and public wording.
- `web`: added Apache-2.0 and public policy files, README routes, file checks, and public wording.
- `landing`: added Apache-2.0 and public policy files, public metadata and links, file checks, and the social-preview assets.
- `skills`: added public policy files, canonical and feedback routes, consistency checks, and public wording.
- `control`: added Apache-2.0 and public policy files, README routes, provenance checks, and public wording.

## What was verified

- Canonical repository gate: `python3 scripts/check_repo.py && python3 -m unittest discover -s tests -v`.
- Cross-repository command: `python3 scripts/check_links.py` with the six available integration snapshots. The canonical repository passed. The snapshots exited non-zero: `runner` still lacked the required licence, policy files, and README routes; `skills` still lacked the policy files and README routes; and every sibling still had forbidden-public-wording rows. These are sibling-owned repairs and must be followed by a clean rerun.
- The same run reported seven link failures in `landing/README.md`: `screenshots/viewport-1280.png`, `screenshots/viewport-390.png`, `screenshots/full-1280.png`, `screenshots/full-390.png`, `screenshots/parallel-1280.png`, `screenshots/parallel-390.png`, and the HTTPS destination `firebase.google.com/docs/cli#cli-ci-systems`. No other repository reported a link failure.
- The consistency report covers Apache-2.0, `NOTICE`, `SECURITY.md`, `CONTRIBUTING.md`, the canonical and feedback README routes, relative links, organisation repository names, allowed hosts, and forbidden public wording for all seven repositories.
- `docs/connect-a-runner.md`: package installation, the version command, and setup help completed in the 2026-11-29 headless run. An owned organisation, board, provider CLI session, GitHub App setup, enrolment, and a first issue were not verified here.
- `docs/self-hosting.md`: source requirements were inspected, but no numbered step completed end to end. Infrastructure, GitHub App creation, deployment, console use, runner connection, and a first issue were not verified here.

## Publication blockers

Publication waits for [autop-dev/control#36](https://github.com/autop-dev/control/issues/36), [autop-dev/control#37](https://github.com/autop-dev/control/issues/37), and [autop-dev/control#38](https://github.com/autop-dev/control/issues/38) to close.

## Before making anything public

1. Confirm the three publication blockers above are closed at each issue's **Development → Linked pull requests and status** area.
2. In `autop`, create `idea` and `setup` at **Issues → Labels → New label** so the issue forms can apply them.
3. Decide whether to enable Discussions. For each repository selected, use **Settings → General → Features → Discussions**; keep the issue chooser as the feedback home unless its public links are deliberately updated.
4. Create the public organisation profile repository at **autop-dev organisation → Repositories → New repository**, name it `.github`, then use **Add file → Create new file → `profile/README.md`** and copy [the prepared profile](org-profile/README.md).
5. Archive `skills_old` at **`skills_old` → Settings → General → Danger Zone → Archive this repository → Archive this repository**.
6. For `skills`, which is already public, enable private vulnerability reporting at **Settings → Code security → Private vulnerability reporting → Enable** before any announcement.

## Publish

1. Make `autop` public at **Settings → General → Danger Zone → Change repository visibility → Make public**. Immediately enable **Settings → Code security → Private vulnerability reporting → Enable**.
2. Make `runner` public at **Settings → General → Danger Zone → Change repository visibility → Make public**. Immediately enable **Settings → Code security → Private vulnerability reporting → Enable**.
3. Make `atc` public at **Settings → General → Danger Zone → Change repository visibility → Make public**. Immediately enable **Settings → Code security → Private vulnerability reporting → Enable**.
4. Make `web` public at **Settings → General → Danger Zone → Change repository visibility → Make public**. Immediately enable **Settings → Code security → Private vulnerability reporting → Enable**.
5. Make `landing` public at **Settings → General → Danger Zone → Change repository visibility → Make public**. Immediately enable **Settings → Code security → Private vulnerability reporting → Enable**.
6. Make `control` public at **Settings → General → Danger Zone → Change repository visibility → Make public**. Immediately enable **Settings → Code security → Private vulnerability reporting → Enable**.
7. Apply each prepared description, website, and topic list from [GitHub About](github-about.md) at **repository main page → About → gear icon → Edit repository details**.
8. Upload `landing/brand/github-social-preview.png` at **each repository → Settings → General → Social preview → Edit**.
9. Pin repositories in the [recorded order](pins.md) at **autop-dev organisation profile → Customize your pins**: `autop`, `runner`, `atc`, `web`, `skills`, `control`.
10. Create the launch release at **`autop` → Releases → Draft a new release** using [the prepared tag, title, and notes](release.md), then publish it.
11. Post the prepared [announcements](announcements.md) only after every public repository has private vulnerability reporting enabled.

The visibility order is: `skills` already public; then `autop`, `runner`, `atc`, `web`, `landing`, and `control`.

## After

1. While signed out, open each repository, its `LICENSE`, policy files, canonical link, feedback link, and About website.
2. Submit neither form, but open **`autop` → Issues → New issue** and confirm both issue forms load with their labels.
3. Open **Security → Advisories → Report a vulnerability** in every repository and confirm private reporting is available.
4. Open the organisation profile and confirm the profile text and pin order.
5. Open the `2026.12` release, its guide links, the website, and every announcement link.
