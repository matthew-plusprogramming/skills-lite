The biggest bang for your buck built on 1000 hours of agentic development

## Install

Requires macOS or Linux and Python 3.8 or newer.

```sh
git clone https://github.com/matthew-plusprogramming/skills-lite.git
cd skills-lite
./install.sh
```

The installer is safe to re-run. It backs up every file before changing it, keeps your existing settings, and stops without writing anything if a settings file does not parse. If `~/.local/bin` is not on your `PATH`, it prints the line to add.

Codex runs a new hook only after you trust it: open `codex` once (in an empty folder) and choose **Trust all and continue**.

## Scope

The installer works user-wide, for Claude Code and Codex:

- Installs the `agentloop` CLI to `~/.local/bin/agentloop`, a launcher for its code in `~/.local/share/agentloop`.
- Adds one `Stop` hook to `~/.claude/settings.json` and one to `~/.codex/hooks.json`. Codex enables hooks by default, so `~/.codex/config.toml` is left alone; `agentloop status` warns if it turns hooks off (`hooks = false` or the older `codex_hooks = false` under `features`).
- Installs the full work loop from the repository’s `AGENTS.md` into a marked section of `~/.codex/AGENTS.md`. Claude imports that file from `~/.claude/CLAUDE.md`. Re-running the installer upgrades the previous reminder and preserves personal instructions outside the marked section.
- Copies `skills/` into `~/.agents/skills`, backing up any file that differs, and links each skill into `~/.claude/skills` where no entry exists yet.

Lifecycle state is kept per session under `~/.local/state/agentloop`. The installer never changes sandbox or approval settings. In a sandboxed agent shell (for example Codex `workspace-write`) that folder may not be writable, so `agentloop` commands need your agent's approval to run outside the sandbox.

## Behavior

1. AGENTS.md already tells agents to start the lifecycle.
2. If no lifecycle state is recorded, a premature Stop gets one reminder. This is on by default.
3. Normal sessions get no extra turn. A fully verified loop's finishing Stop is allowed and ends that loop, and the next Stop starts fresh.
4. Waiting for approval pauses and keeps state, and the Stop yields.
5. `agentloop exempt` ends the current loop for one-offs or mistaken nudges. That Stop is allowed, and the next independent Stop starts fresh.

## Project retrospective

An on-demand skill (`skills/project-retrospective`). Ask Claude or Codex to "use the project-retrospective skill" on a change, or run its read-only Git report yourself from inside a project:

```sh
python3 ~/.agents/skills/project-retrospective/report.py --base <feature-sha> --head <follow-up-sha>  # one change
python3 ~/.agents/skills/project-retrospective/report.py --path src/checkout                          # one area now
python3 ~/.agents/skills/project-retrospective/report.py                                              # whole repo now
```

A change report answers how hard a follow-up was and sets up one focused test with a deliberate break, to show whether a plausible mistake would be caught. Snapshots are for orientation only (file counts and non-blank lines per area); they give no score. Nothing is written to the project.

## Architecture review

Ask Claude or Codex to “use architecture-review to trace how a customer cancels an order and decide whether the cancellation worker needs to run separately.” The read-only review maps ownership, recommends what to keep or simplify and names what would change the decision.

## Limits

Run `agentloop` with no arguments for its commands. Headless runs (`claude -p`, `codex exec`) are never blocked, and `AGENTLOOP=off` disables the hook for one process. Stop hooks run only when a turn ends, so they catch a forgotten step but cannot prevent work done within a turn.

## Uninstall

```sh
./install.sh --uninstall
```

This removes the CLI, both hooks, Codex's trust record for the hook, the guidance block and any skill files the installer created. Files are restored byte for byte when nothing else changed them.
