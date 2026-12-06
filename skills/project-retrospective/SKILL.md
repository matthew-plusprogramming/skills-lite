---
name: project-retrospective
description: On demand, look back at a real follow-up change and answer how hard it was and whether a focused test would catch a plausible mistake, with Git evidence. Also gives a read-only snapshot of a repository or area for orientation.
---

# Project retrospective

Use this when the human asks how a past change went, or wants a quick picture of a repository or area. It reads Git only; it changes nothing in the project and adds no hooks, settings or files there.

## Get the evidence

Run `report.py` from this skill's folder (installed at `~/.agents/skills/project-retrospective/`; if that path is missing, use the copy next to this file) from inside the project. Any subdirectory works; `--path` is relative to where you run it:

```sh
python3 ~/.agents/skills/project-retrospective/report.py --base <feature> --head <follow-up>   # one change
python3 ~/.agents/skills/project-retrospective/report.py --path <dir>                            # one area now
python3 ~/.agents/skills/project-retrospective/report.py                                         # whole repo now
```

- `--base` gives a **change report**: files changed between two commits, grouped by area (directory, `--depth`, default 3) and split into source, test and other, with lines added and removed, renames and binary files marked, and the commits in the range. `--head` defaults to `HEAD`. To look at one commit alone, use `--base <c>^ --head <c>`.
- Without `--base` it gives a **snapshot**: tracked files at `--head`, read from Git objects (uncommitted edits are ignored), with file counts and LOC (non-blank lines in text files) per area. A snapshot is orientation only: it does not judge the design, and nothing in it is a score.
- `--path` (repeatable) limits either mode to literal paths. Exit code 2 means a bad ref or path; say so instead of guessing.

## Answer the two questions (change report)

1. **How hard was the next change?** State the exact base and head SHAs, the scope, and the commits. Name the source areas and files that had to change, and the tests. Did it stay where the design said it would (for example, presentation only), or did it reach into other modules and callers? Point to the design choice that helped or got in the way. Give effort and regressions only from evidence you can cite (commit times, later fix commits, an issue); otherwise write "unmeasured".
2. **Would a focused test catch a plausible mistake?** Name one user-visible promise and its expected outcome, stated independently of the code (the spec, a screenshot, the user's words). Pick the one focused test that should guard it. In a scratch copy (`git archive <head> | tar -x -C <scratch-dir>`), never the user's working tree or repository, run that test at head, then break the promise in a plausible way (or use a known-bad revision) and run the same test again. Record both commands and results, and whether it failed for the intended reason. If the test still passes, check that the break really changed behavior before calling it a test gap; a check repeated elsewhere can hide it. If you could not run it, write "unmeasured" and name the exact command that would.

Optional: link existing runtime timing for the path (never invent numbers), and leave one line for the human's own note on whether the agent involved them at the right time.

Keep the answer to a few sentences per question. Do not add a score or a pass/fail gate. Close with one practice to keep, change or try next, and the observation behind it.
