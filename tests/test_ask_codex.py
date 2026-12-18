"""Run ask_codex.py against a fake codex CLI that records its arguments.

  python -m unittest discover -s tests
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "..", "skills", "codex-cowork", "scripts", "ask_codex.py")

CATALOG = {"models": [
    {"slug": "gpt-test", "visibility": "list", "priority": 1,
     "supported_reasoning_levels": [{"effort": "low"}],
     "service_tiers": [{"id": "priority", "name": "Fast", "description": "2x speed"}]},
    {"slug": "gpt-slow", "visibility": "list", "priority": 2,
     "supported_reasoning_levels": [{"effort": "low"}],
     "service_tiers": []},
]}

FAKE_CODEX = textwrap.dedent("""\
    import json, os, sys
    args = sys.argv[1:]
    if args[:2] == ["debug", "models"]:
        print(os.environ["FAKE_CODEX_CATALOG"])
        sys.exit(0)
    with open(os.environ["FAKE_CODEX_ARGS"], "w", encoding="utf-8") as f:
        json.dump(args, f)
    sys.stdin.read()
    with open(args[args.index("-o") + 1], "w", encoding="utf-8") as f:
        f.write("OK")
    sandbox = next(a.split('"')[1] for a in args if a.startswith("sandbox_mode="))
    sys.stderr.write("sandbox: %s\\nsession id: 00000000-0000-0000-0000-000000000000\\n" % sandbox)
""")


class AskCodexTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = self.tmp.name
        with open(os.path.join(d, "fake_codex.py"), "w", encoding="utf-8") as f:
            f.write(FAKE_CODEX)
        if os.name == "nt":
            with open(os.path.join(d, "codex.cmd"), "w", encoding="utf-8") as f:
                f.write('@"%s" "%%~dp0fake_codex.py" %%*\n' % sys.executable)
        else:
            launcher = os.path.join(d, "codex")
            with open(launcher, "w", encoding="utf-8") as f:
                f.write('#!/bin/sh\nexec "%s" "$(dirname "$0")/fake_codex.py" "$@"\n' % sys.executable)
            os.chmod(launcher, 0o755)
        self.args_file = os.path.join(d, "args.json")
        self.prompt = os.path.join(d, "prompt.txt")
        with open(self.prompt, "w", encoding="utf-8") as f:
            f.write("Reply OK")
        self.work = os.path.join(d, "work")
        os.mkdir(self.work)

    def tearDown(self):
        self.tmp.cleanup()

    def ask(self, *extra):
        env = dict(os.environ, FAKE_CODEX_CATALOG=json.dumps(CATALOG), FAKE_CODEX_ARGS=self.args_file,
                   PATH=self.tmp.name + os.pathsep + os.environ["PATH"])
        return subprocess.run(
            [sys.executable, SCRIPT, "--effort", "low", "--cd", self.work, "--prompt-file", self.prompt, *extra],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, encoding="utf-8")

    def exec_args(self):
        with open(self.args_file, encoding="utf-8") as f:
            return json.load(f)

    def test_fast_requests_priority_service_tier(self):
        r = self.ask("--fast")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('service_tier="priority"', self.exec_args())
        self.assertIn("(gpt-test, low, fast)", r.stdout)

    def test_without_fast_no_service_tier_is_sent(self):
        r = self.ask()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse([a for a in self.exec_args() if a.startswith("service_tier=")])
        self.assertIn("(gpt-test, low)", r.stdout)

    def test_fast_refused_when_model_has_no_fast_tier(self):
        r = self.ask("--fast", "--model", "gpt-slow")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Fast", r.stderr)
        self.assertFalse(os.path.exists(self.args_file), "codex exec must not run")


if __name__ == "__main__":
    unittest.main()
