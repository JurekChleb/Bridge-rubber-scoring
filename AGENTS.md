# AGENTS.md

Canonical, model-neutral instructions for every coding agent working in this repository
(Claude Code, Codex/ChatGPT, future agents). `CLAUDE.md` is a one-line adapter that loads
this file — do not put project knowledge there, and do not create model-specific copies.

## Project overview

Zapis robrowy — rubber-bridge scoring for one table: a meeting (name, date, players), its
deals, and the score above and below the line. FastAPI + SQLite in one Docker container,
with a single-file frontend and no build step.

Archive: since 8.12.2026 the feature lives in `JurekChleb/brydz` (`api/rubber.py`,
`www/zapis.html`), and changes to it belong there. This standalone version is not deployed
on the Raspberry Pi (checked 27.12.2026), so *Deployment* and the tunnel rule describe how
to run it, not a running system.

This repository is public.

## Working rules

Baseline — identical in every repository, so that this file works on its own where the
shared skills are not installed (cloud sessions, a fresh machine):

- Explain the intended change and wait for confirmation before changing application
  behaviour, public interfaces, data formats or schemas, dependencies, infrastructure or
  deployment configuration, unless the user's request already covers that change — a fix or
  feature the user asked for is covered. If the task can be read in ways that lead to
  materially different changes, ask before changing code; otherwise state the assumption and
  proceed.
- No approval is needed for steps that change no tracked file and touch no production system:
  reading code, docs and git history; running the offline tests, linters and type checks;
  creating a local branch; writing scratch files in `/tmp`; showing a plan or a proposed
  diff in the reply. Do these without asking.
- Never push, merge, deploy, restart a service or run anything against production systems
  or data unless the user asked for it in the same conversation.
- Never read, print, copy or commit `.env` files, credentials, tokens or other secrets
  unless the user asked for that specific operation.
- Changes already present in the working tree when you start (modified, staged or
  untracked) are not yours: do not edit, revert, stash, stage or commit them. If the task
  needs such a file, stop and ask.
- End every task with the report described in *Final report*.

General coding behaviour beyond this is not restated here. It lives in two shared skills
(source of truth: `~/.agents/skills/`). Where they are installed, load them before writing,
changing or reviewing code — `python-baseline` only for Python code:

* `karpathy-guidelines` — how to behave while coding: state assumptions, keep it minimal,
  make surgical changes, define verifiable success criteria.
* `python-baseline` — the Python rules: toolchain, ruff, typing, test discipline, error
  handling, secrets, definition of done.

This file records only what is specific to THIS repository, and overrides the shared
skills wherever they disagree.

## Safety and approvals

- The repository is public. Real player names, the real `BRIDGE_PIN` and copies of
  `data/bridge.db` never go into code, tests, fixtures or docs.
- `data/bridge.db` is the only copy of every meeting until the owner backs it up. Never
  delete, recreate or edit it, and never run the app against it for a check, without
  approval for that specific step.

## Toolchain

- `requirements.txt` with pinned `fastapi` and `uvicorn`, installed with `pip`; the image
  runs Python 3.13. There is no `pyproject.toml`, no lockfile and no linter. This is a
  deviation from `python-baseline` (uv, ruff) because the repo has not been migrated — do
  not migrate it or add a linter as a side effect of another task.
- `pytest` is not in `requirements.txt`; install it separately, as the README does.

## Verification

```bash
python -m pytest -q
```

The tests import only `scoring.py`, so they need no network, no database and no
`BRIDGE_PIN`. `app.py` reads `BRIDGE_PIN` at import and has no tests; for a change there,
propose a manual check with `BRIDGE_DB` pointing at a temporary file.

## Project rules and invariants

- `scoring.py` stays a pure function: a list of deals in, the whole score out, no I/O.
- The score is not stored. `app.py` recomputes it from the saved deals on every read, so a
  change in `scoring.py` rescores every past meeting. Say so before changing a rule.
- The scoring rules are the ones in the README (international rubber scoring, no honours).
  A rule change comes with a test in `test_scoring.py` and a README update.
- Reading is open; every write goes through `Depends(pin)`. A finished meeting accepts no
  more changes (409). Keep both.
- The `meetings` table is created with `CREATE TABLE IF NOT EXISTS`, which does nothing to
  an existing database: a schema change needs an explicit migration.
- The `Dockerfile` copies `app.py`, `scoring.py` and `static/` by name. A new module must be
  added there, or the container starts without it.
- The container port is published on `127.0.0.1:8321` only; the way in is the Cloudflare
  tunnel. Keep it that way.
- Everything user-facing (UI, error messages, README) is in Polish.

## Documentation

- `README.md` is the operating manual (rules, start on the Pi, tunnel, backup). A new
  `.env` key updates `.env.example` and the README in the same change.

## Deployment

- Code is baked into the image: after `git pull` on the Pi, run
  `docker compose up -d --build`. `./data` is a mounted volume and survives the rebuild.

## Final report

End every task with:

1. **Changed files** — each one, and why.
2. **Verification** — each command from *Verification* with its result, and explicitly
   what was *not* run and why.
3. **Status** — the furthest step actually reached: `changed` (working tree only) /
   `tested` (verification passed) / `committed` (hash and branch) / `pushed` (branch, PR) /
   `deployed` (only if you verified it running). "Tested" is not "deployed".
4. **Documentation** — what was updated, or why nothing was needed.
5. **Risks and open questions** — including foreign uncommitted changes you left alone.
