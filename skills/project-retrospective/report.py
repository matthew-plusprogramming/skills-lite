#!/usr/bin/env python3
"""Read-only Git report for the project-retrospective skill. Standard library, Python 3.8+.

Three scopes, one grouping:
  report.py --base A [--head B]          what changed between two commits (default head HEAD)
  report.py [--head B]                   snapshot of the tracked files at one commit
  ... --path DIR [--path DIR2]           limit either mode to literal paths

Files are grouped by area (their directory, cut to --depth levels) and classed as source,
test or other. Only committed Git objects are read, never the working tree, and nothing is
written. Exit codes: 0 report printed, 2 bad input (not a repository, bad ref, bad path).
"""
import argparse
import os
import posixpath
import subprocess
import sys

SOURCE_EXT = {
    ".py", ".rs", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".swift", ".kt", ".kts",
    ".java", ".go", ".rb", ".php", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".m", ".mm",
    ".cs", ".scala", ".sh", ".bash", ".zsh", ".sql", ".vue", ".svelte", ".css", ".scss",
    ".html", ".gd", ".lua", ".dart", ".ex", ".exs", ".clj", ".hs", ".ml", ".zig",
}
TEST_DIRS = {"test", "tests", "__tests__", "spec", "specs", "e2e", "testing", "fixtures",
             "__mocks__", "__snapshots__", "testdata"}


class Fail(Exception):
    pass


def git(root, *args, data=None):
    r = subprocess.run(["git", "--literal-pathspecs", "-C", root] + list(args), input=data,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode:
        raise Fail("git %s failed: %s" % (args[0], r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout


def classify(path):
    """'test', 'source' or 'other', from the repository-relative path alone."""
    parts = path.split("/")
    name = parts[-1]
    stem, ext = posixpath.splitext(name)
    if ext.lower() not in SOURCE_EXT:
        return "other"  # docs, data and assets stay "other" even inside a test folder
    if any(p in TEST_DIRS for p in parts[:-1]) or ".test." in name or ".spec." in name \
            or stem.startswith("test_") or stem.endswith(("_test", "_spec", "Tests", "Test")):
        return "test"
    return "source"


def area(path, depth):
    d = posixpath.dirname(path)
    return "/".join(d.split("/")[:depth]) if d else "(root)"


def commit(root, ref):
    r = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "--quiet", "--end-of-options",
                        ref + "^{commit}"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode or not ref or ref.startswith("-"):
        raise Fail("not a commit in this repository: %s" % ref)
    return r.stdout.decode().strip()


def describe(root, sha):
    return git(root, "log", "-1", "--format=%h %ad %s", "--date=short", sha).decode().strip()


def scope_paths(root, prefix, paths):
    """Turn --path values (relative to the current directory) into repository-relative paths."""
    out = []
    for p in paths:
        rel = posixpath.normpath(posixpath.join(prefix, p.replace(os.sep, "/")))
        if rel == ".." or rel.startswith("../") or posixpath.isabs(rel):
            raise Fail("path is outside the repository: %s" % p)
        out.append("" if rel == "." else rel)
    return out


def changes(root, base, head, paths):
    spec = ["--"] + [p for p in paths if p] if paths else []
    common = ["-M", "--no-color", "--no-ext-diff", "--no-textconv", "-z", base, head]
    status = git(root, "diff", "--name-status", *common, *spec).decode("utf-8", "surrogateescape")
    nums = git(root, "diff", "--numstat", *common, *spec).decode("utf-8", "surrogateescape")
    st, i = status.split("\0"), 0
    entries = []
    while i < len(st) - 1:
        code = st[i]
        if code[:1] in "RC":
            entries.append({"status": code[0], "old": st[i + 1], "path": st[i + 2]})
            i += 3
        else:
            entries.append({"status": code[0], "old": None, "path": st[i + 1]})
            i += 2
    nu, j, k = nums.split("\0"), 0, 0
    while j < len(nu) - 1:
        a, d, p = nu[j].split("\t", 2)
        j += 1 if p else 3  # a rename or copy puts both names in the next two fields
        e = entries[k]
        k += 1
        e["binary"] = a == "-"
        e["added"], e["deleted"] = (0, 0) if a == "-" else (int(a), int(d))
    return entries


def snapshot(root, head, paths):
    spec = ["--"] + [p for p in paths if p] if paths else []
    rows = git(root, "ls-tree", "-r", "-z", head, *spec).decode("utf-8", "surrogateescape")
    files = []
    for row in rows.split("\0"):
        if not row:
            continue
        meta, path = row.split("\t", 1)
        mode, kind, sha = meta.split()
        if kind == "blob" and mode != "120000":  # symlinks and submodules are not files here
            files.append({"path": path, "sha": sha})
    if files:
        out = git(root, "cat-file", "--batch", data="".join(f["sha"] + "\n" for f in files).encode())
        pos = 0
        for f in files:
            nl = out.index(b"\n", pos)
            size = int(out[pos:nl].split()[2])
            body = out[nl + 1:nl + 1 + size]
            pos = nl + 1 + size + 1
            f["binary"] = b"\0" in body[:8000]
            f["loc"] = 0 if f["binary"] else sum(1 for ln in body.splitlines() if ln.strip())
    return files


def table(rows, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


def change_report(root, base, head, paths, depth):
    entries = changes(root, base, head, paths)
    r = subprocess.run(["git", "-C", root, "merge-base", base, head], stdout=subprocess.PIPE,
                       stderr=subprocess.DEVNULL)
    mb = r.stdout.decode().strip() if r.returncode == 0 else "none"
    spec = ["--"] + [p for p in paths if p] if paths else []
    lines = ["# Change report", "",
             "- Base: `%s` (%s)" % (base, describe(root, base)),
             "- Head: `%s` (%s)" % (head, describe(root, head)),
             "- Scope: %s" % (", ".join("`%s`" % (p or ".") for p in paths) if paths else "whole repository"),
             "- Commits in range: %s" % git(root, "rev-list", "--count", base + ".." + head, *spec).decode().strip()]
    log = git(root, "log", "--format=%h %s", "-n", "16", base + ".." + head, *spec).decode().splitlines()
    lines += [("  - `%s` %s" % tuple((c + " ").split(" ", 1))).rstrip() for c in log[:15]] + (["  - ..."] if len(log) > 15 else [])
    if mb != base:
        lines.append("- Note: base is not an ancestor of head (merge base: `%s`); this is the direct "
                     "difference between the two commits." % mb[:12])
    lines += ["", "Counts are changed lines from `git diff -M` (renames detected), grouped by area "
              "(directory to depth %d). They describe this change, not the health of the codebase." % depth, ""]
    if not entries:
        return lines + ["No tracked file changed in this scope."]
    for cls in ("source", "test", "other"):
        group = [e for e in entries if classify(e["path"]) == cls]
        lines.append("## %s: %d files, +%d / -%d%s" % (
            cls.capitalize(), len(group), sum(e["added"] for e in group), sum(e["deleted"] for e in group),
            ", %d binary" % sum(e["binary"] for e in group) if any(e["binary"] for e in group) else ""))
        if not group:
            lines += ["", "None.", ""]
            continue
        areas = {}
        for e in group:
            areas.setdefault(area(e["path"], depth), []).append(e)
        rows = []
        for a in sorted(areas):
            for e in sorted(areas[a], key=lambda x: x["path"]):
                name = e["path"] if not e["old"] else "%s (from %s)" % (e["path"], e["old"])
                rows.append((a, "`%s`" % name, e["status"],
                             "binary" if e["binary"] else "+%d / -%d" % (e["added"], e["deleted"])))
        lines += [""] + table(rows, ("Area", "File", "Status", "Lines")) + [""]
    return lines


def snapshot_report(root, head, paths, depth):
    files = snapshot(root, head, paths)
    lines = ["# Snapshot (orientation only)", "",
             "- Commit: `%s` (%s)" % (head, describe(root, head)),
             "- Scope: %s" % (", ".join("`%s`" % (p or ".") for p in paths) if paths else "whole repository"),
             "", "Tracked files at this commit, read from Git objects (the working tree is ignored). "
             "LOC = non-blank lines in text files; binary files are counted but have no LOC. "
             "Grouped by area (directory to depth %d). No score: this orients a review, it does not "
             "judge the design. Runtime and verification: unmeasured." % depth, ""]
    if not files:
        return lines + ["No tracked files in this scope."]
    rows = []
    for cls in ("source", "test", "other"):
        group = [f for f in files if classify(f["path"]) == cls]
        rows.append((cls, len(group), sum(f["loc"] for f in group), sum(f["binary"] for f in group)))
    lines += table(rows, ("Class", "Files", "LOC", "Binary files")) + [""]
    areas = {}
    for f in files:
        areas.setdefault(area(f["path"], depth), {"source": [0, 0], "test": [0, 0], "other": [0, 0]})
        c = areas[area(f["path"], depth)][classify(f["path"])]
        c[0] += 1
        c[1] += f["loc"]
    rows = [(a, "%d / %d" % tuple(v["source"]), "%d / %d" % tuple(v["test"]), "%d / %d" % tuple(v["other"]))
            for a, v in sorted(areas.items())]
    return lines + ["## By area (files / LOC)", ""] + table(rows, ("Area", "Source", "Test", "Other"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[1], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", help="compare from this commit; omit for a snapshot")
    ap.add_argument("--head", default="HEAD", help="commit to compare to or snapshot (default HEAD)")
    ap.add_argument("--path", action="append", default=[], help="limit to this literal path (repeatable)")
    ap.add_argument("--depth", type=int, default=3, help="directory levels per area (default 3)")
    a = ap.parse_args(argv)
    try:
        if a.depth < 1:
            raise Fail("--depth must be at least 1")
        r = subprocess.run(["git", "rev-parse", "--show-toplevel", "--show-prefix"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode:
            raise Fail("not inside a Git repository")
        root, prefix = (r.stdout.decode().split("\n") + [""])[:2]
        paths = scope_paths(root, prefix, a.path)
        head = commit(root, a.head)
        base = commit(root, a.base) if a.base is not None else None
        for p in paths:
            if p and not any(subprocess.run(["git", "-C", root, "cat-file", "-e", "%s:%s" % (c, p)],
                                            stderr=subprocess.DEVNULL).returncode == 0 for c in (head, base) if c):
                raise Fail("path not found at the given commit(s): %s" % p)
        if base is not None:
            lines = change_report(root, base, head, paths, a.depth)
        else:
            lines = snapshot_report(root, head, paths, a.depth)
    except Fail as e:
        print("report.py: error: %s" % e, file=sys.stderr)
        return 2
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
