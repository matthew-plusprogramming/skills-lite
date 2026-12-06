"""Black-box tests for skills/project-retrospective/report.py on a small fixture repository
with known counts, and for installing the skill with its bundled helper."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "skills", "project-retrospective", "report.py")


def sh(cwd, *args):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class ReportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        r = cls.repo = os.path.join(cls.tmp, "repo")
        os.makedirs(r)
        env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
               "GIT_COMMITTER_EMAIL": "t@t"}
        os.environ.update(env)
        sh(r, "git", "init", "-q")
        sh(r, "git", "config", "commit.gpgsign", "false")

        def put(path, data):
            p = os.path.join(r, path)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:
                f.write(data)

        put("src/app/main.py", b"import util\n\nprint(1)\nprint(2)\n")          # 3 non-blank
        put("src/app/util.py", b"def f():\n    return 1\n" + b"# pad line\n" * 8)  # 10
        put("tests/test_main.py", b"def test_x():\n    assert True\n")           # 2
        put("README.md", b"# Fixture\n")                                         # 1
        put("logo.png", b"\x89PNG\x00\x01\x02")                                  # binary
        sh(r, "git", "add", "-A")
        sh(r, "git", "commit", "-qm", "c1")
        cls.c1 = sh(r, "git", "rev-parse", "HEAD")
        put("src/app/main.py", b"import util\n\nprint(1)\nprint(2)\nprint(3)\n")  # +1
        os.makedirs(os.path.join(r, "src/lib"))
        os.rename(os.path.join(r, "src/app/util.py"), os.path.join(r, "src/lib/helpers.py"))
        put("tests/test_new.py", b"def test_y():\n    assert 1\n")                # +2
        put("logo.png", b"\x89PNG\x00\x03")
        os.remove(os.path.join(r, "README.md"))
        sh(r, "git", "add", "-A")
        sh(r, "git", "commit", "-qm", "c2")
        cls.c2 = sh(r, "git", "rev-parse", "HEAD")
        put("tests/test_main.py", b"def test_x():\n    assert 2\n")
        sh(r, "git", "add", "-A")
        sh(r, "git", "commit", "-qm", "c3 tests only")
        cls.c3 = sh(r, "git", "rev-parse", "HEAD")
        put("src/app/main.py", b"uncommitted\n" * 50)  # the working tree must be ignored

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def run_report(self, *args, cwd=None):
        return subprocess.run([sys.executable, REPORT] + list(args), cwd=cwd or self.repo,
                              capture_output=True, text=True)

    def test_change_report_counts_renames_and_binaries(self):
        r = self.run_report("--base", self.c1, "--head", self.c2)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn("Commits in range: 1", out)
        self.assertIn("## Source: 2 files, +1 / -0", out)
        self.assertIn("| src/lib | `src/lib/helpers.py (from src/app/util.py)` | R | +0 / -0 |", out)
        self.assertIn("| src/app | `src/app/main.py` | M | +1 / -0 |", out)
        self.assertIn("## Test: 1 files, +2 / -0", out)
        self.assertIn("## Other: 2 files, +0 / -1, 1 binary", out)
        self.assertIn("| (root) | `logo.png` | M | binary |", out)
        self.assertIn("| (root) | `README.md` | D | +0 / -1 |", out)

    def test_test_only_and_empty_changes(self):
        out = self.run_report("--base", self.c2, "--head", self.c3).stdout
        self.assertIn("## Source: 0 files, +0 / -0", out)
        self.assertIn("## Test: 1 files, +1 / -1", out)
        out = self.run_report("--base", self.c3, "--head", self.c3).stdout
        self.assertIn("No tracked file changed in this scope.", out)

    def test_head_defaults_to_HEAD_and_path_limits_change(self):
        out = self.run_report("--base", self.c1, "--path", "tests").stdout
        self.assertIn("Commits in range: 2", out)
        self.assertIn("## Source: 0 files", out)
        self.assertIn("## Test: 2 files, +3 / -1", out)

    def test_repository_snapshot_ignores_working_tree(self):
        r = self.run_report("--head", self.c1)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("| source | 2 | 13 | 0 |", r.stdout)
        self.assertIn("| test | 1 | 2 | 0 |", r.stdout)
        self.assertIn("| other | 2 | 1 | 1 |", r.stdout)
        self.assertIn("| src/app | 2 / 13 | 0 / 0 | 0 / 0 |", r.stdout)
        now = self.run_report().stdout  # HEAD = c3; the dirty main.py is not counted
        self.assertIn("| src/app | 1 / 4 | 0 / 0 | 0 / 0 |", now)

    def test_path_snapshot_from_a_subdirectory(self):
        sub = os.path.join(self.repo, "src")
        a = self.run_report("--path", "lib", cwd=sub).stdout
        b = self.run_report("--path", "src/lib").stdout
        self.assertEqual(a, b)
        self.assertIn("Scope: `src/lib`", a)
        self.assertIn("| source | 1 | 10 | 0 |", a)
        self.assertIn("| test | 0 | 0 | 0 |", a)

    def test_classification_and_unrelated_history(self):
        sys.dont_write_bytecode = True  # a .pyc in the skill folder would be installed
        sys.path.insert(0, os.path.dirname(REPORT))
        try:
            import report
        finally:
            sys.path.pop(0)
        self.assertEqual(report.classify("docs/specs/plan.md"), "other")
        self.assertEqual(report.classify("tests/fixtures/data.json"), "other")
        self.assertEqual(report.classify("src/__tests__/a.ts"), "test")
        self.assertEqual(report.classify("crates/sim/tests/walk.rs"), "test")
        self.assertEqual(report.classify("src/app/main.py"), "source")
        other = sh(self.repo, "git", "commit-tree", "-m", "orphan",
                   sh(self.repo, "git", "rev-parse", self.c1 + "^{tree}"))
        r = self.run_report("--base", other, "--head", self.c2)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("merge base: `none`", r.stdout)

    def test_bad_input_exits_2(self):
        for args in (["--base", "no-such-ref"], ["--head", "--help"], ["--path", "../outside"],
                     ["--path", "missing"], ["--depth", "0"]):
            r = self.run_report(*args)
            self.assertEqual(r.returncode, 2, args)
            self.assertIn("report.py: error:", r.stderr, args)
            self.assertEqual(r.stdout, "", args)
        r = self.run_report(cwd=self.tmp)
        self.assertEqual(r.returncode, 2)
        self.assertIn("not inside a Git repository", r.stderr)


class InstallTest(unittest.TestCase):
    def test_install_copies_helper_links_skill_and_uninstall_removes(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        home = os.path.join(tmp, "home")
        os.makedirs(home)
        env = {"HOME": home, "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
               "CLAUDE_CODE_ENTRYPOINT": "cli", "AGENTLOOP_TEST_PROCTREE": json.dumps([])}
        cmd = [sys.executable, os.path.join(ROOT, "bin", "agentloop")]

        def run(*a):
            return subprocess.run(cmd + list(a), capture_output=True, text=True, env=env, timeout=60)

        r = run("install", "--python", sys.executable, "--source", ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        dst = os.path.join(home, ".agents", "skills", "project-retrospective")
        for name in ("SKILL.md", "report.py"):
            with open(os.path.join(dst, name), "rb") as f, \
                    open(os.path.join(ROOT, "skills", "project-retrospective", name), "rb") as g:
                self.assertEqual(f.read(), g.read(), name)
        link = os.path.join(home, ".claude", "skills", "project-retrospective")
        self.assertTrue(os.path.islink(link))
        self.assertTrue(os.path.isfile(os.path.join(link, "report.py")))
        h = subprocess.run([sys.executable, os.path.join(dst, "report.py"), "--help"],
                           capture_output=True, text=True)
        self.assertEqual(h.returncode, 0, h.stderr)
        self.assertIn("--base", h.stdout)
        self.assertIn("nothing changed", run("install", "--python", sys.executable, "--source", ROOT).stdout)
        r = run("uninstall")
        self.assertEqual(r.returncode, 0, r.stderr)
        # The installer removes the files it created and leaves empty folders, as for every skill.
        self.assertEqual([f for _, _, fs in os.walk(dst) for f in fs], [])
        self.assertFalse(os.path.lexists(link))


if __name__ == "__main__":
    unittest.main()
