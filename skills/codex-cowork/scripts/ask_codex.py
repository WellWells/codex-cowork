"""Call the Codex CLI with an isolated config and print the model, session id and final reply.

  python3 ask_codex.py --name                                              print the model that will be used
  python3 ask_codex.py --effort E --cd DIR --prompt-file F                 read-only
  python3 ask_codex.py --effort E --cd DIR --prompt-file F --resume ID     continue a session, still read-only
  python3 ask_codex.py --effort E --cd WORKTREE --prompt-file F --write    writable, linked git worktrees only
  add --fast for the Fast service tier (faster, uses more of the plan's usage)
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid

# Turn off built-in tools that reach external services or the desktop
DISABLED = ["apps", "plugins", "browser_use", "browser_use_external",
            "in_app_browser", "computer_use", "image_generation"]

# The id `codex debug models` lists for the Fast tier ("fast" is its legacy name)
FAST_TIER = "priority"

# In testing, the Windows unelevated sandbox blocks creating files but not deleting them, so this is always appended
NO_DELETE = """

---
File rules: within the scope above you may freely read files, search, run commands and run tests. Do not delete, move or clean up any existing file or folder,
and do not run commands that would (for example git clean or git reset --hard).
If something should be deleted or moved, list the paths and reasons at the end of your reply under a heading such as "Suggested deletions"; Claude will check and handle them.
"""


def die(msg):
    sys.exit(f"[ask_codex] {msg}")


def run(cmd, **kw):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)


def pick_model(codex, wanted):
    """Without an explicit model, pick the public model ranked first in the official list."""
    r = run([codex, "debug", "models"], stdin=subprocess.DEVNULL)
    try:
        data = json.loads(r.stdout.decode("utf-8"))
        models = data["models"] if isinstance(data, dict) else data
        if wanted:
            return next(m for m in models if m["slug"] == wanted)
        return min((m for m in models if m["visibility"] == "list"), key=lambda m: m["priority"])
    except (ValueError, KeyError, StopIteration) as e:
        die(f"Could not look up the model ({e!r}). {r.stderr.decode('utf-8', 'replace')[-500:]}")


def spoken_name(slug):
    m = re.fullmatch(r"gpt-([\d.]+)-(\w+)", slug)
    return f"Codex GPT-{m[1]}-{m[2].capitalize()}" if m else f"Codex {slug}"


def require_linked_worktree(path):
    r = run(["git", "-C", path, "rev-parse", "--path-format=absolute",
             "--show-toplevel", "--git-dir", "--git-common-dir"])
    lines = r.stdout.decode("utf-8", "replace").split("\n")
    if r.returncode or lines[1] == lines[2]:
        die("--write only works in a separate git worktree (git worktree add), not the main working tree.")
    if os.path.realpath(lines[0]) != os.path.realpath(path):
        die(f"--cd must point at the worktree root: {lines[0]}")
    r = run(["git", "-C", path, "status", "--porcelain"])
    if r.returncode:
        die(f"git status failed, refusing write mode: {r.stderr.decode('utf-8', 'replace')}")
    if r.stdout.strip():
        die("The worktree has uncommitted changes. Commit first so changes to tracked files can be restored.")


def git_status(path):
    """Return None when git is missing, the path is not a git repo, or the query fails."""
    if not shutil.which("git"):
        return None
    r = run(["git", "-C", path, "-c", "core.quotepath=false", "status", "--porcelain"])
    return None if r.returncode else r.stdout.decode("utf-8", "replace").splitlines()


def deleted_files(path):
    return {c[3:] for c in git_status(path) or [] if "D" in c[:2]}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--name", action="store_true")
    p.add_argument("--cd", default=".")
    p.add_argument("--write", action="store_true")
    p.add_argument("--prompt-file", help="UTF-8 text file")
    p.add_argument("--resume", metavar="SESSION_ID", type=lambda s: str(uuid.UUID(s)))
    p.add_argument("--web", action="store_true", help="enable web search")
    p.add_argument("--effort", help="reasoning effort, required, chosen per task")
    p.add_argument("--model", help="use only when the user names a model")
    p.add_argument("--fast", action="store_true", help="Fast service tier, use only when the user asks for it")
    a = p.parse_args()

    codex = shutil.which("codex") or die("codex command not found.")
    model = pick_model(codex, a.model)
    if a.name:
        print(spoken_name(model["slug"]))
        return

    efforts = [x["effort"] for x in model["supported_reasoning_levels"]]
    if a.effort not in efforts:
        die(f"Set the reasoning effort with --effort. {model['slug']} supports: {', '.join(efforts)}")
    # Codex only warns about a tier the model does not offer, then silently runs at the standard speed
    if a.fast and FAST_TIER not in [t["id"] for t in model.get("service_tiers") or []]:
        die(f"{model['slug']} has no Fast service tier; run again without --fast.")

    cwd = os.path.abspath(a.cd)
    if a.write:
        require_linked_worktree(cwd)
    if not a.prompt_file:
        die("Pass the prompt file with --prompt-file.")
    with open(a.prompt_file, encoding="utf-8-sig") as f:
        prompt = f.read()
    if not prompt.strip():
        die("The prompt file is empty.")

    sandbox = "workspace-write" if a.write else "read-only"
    fd, out = tempfile.mkstemp(suffix=".txt")
    os.close(fd)

    cmd = [codex, "exec"] + (["resume"] if a.resume else [])
    # Ignore the user's config: it may be danger-full-access or connect other MCP servers
    cmd += ["--ignore-user-config", "--skip-git-repo-check", "-m", model["slug"], "-o", out]
    for f in DISABLED:
        cmd += ["--disable", f]
    for kv in (f'sandbox_mode="{sandbox}"', 'approval_policy="never"',
               'windows.sandbox="unelevated"',  # without this, Windows blocks even reading files
               f'model_reasoning_effort="{a.effort}"',
               f'web_search="{"live" if a.web else "disabled"}"'):
        cmd += ["-c", kv]
    if a.fast:
        cmd += ["-c", f'service_tier="{FAST_TIER}"']
    cmd += ([a.resume] if a.resume else []) + ["-"]

    # The Store build of pwsh (WindowsApps) fails with "CreateProcessAsUserW failed: 5" in the writable sandbox;
    # with it removed from PATH, Codex falls back to Windows PowerShell
    env = dict(os.environ)
    if os.name == "nt":
        env["PATH"] = os.pathsep.join(
            d for d in env["PATH"].split(os.pathsep) if "windowsapps" not in d.lower())
    # Linux: a Homebrew bwrap may be blocked by AppArmor, so every command fails with
    # "bwrap: loopback: Failed RTM_NEWADDR". Point only bwrap at the system /usr/bin/bwrap; other lookups are unchanged
    shim = None
    found = shutil.which("bwrap", path=env["PATH"])
    if os.name != "nt" and found and os.path.exists("/usr/bin/bwrap") \
            and os.path.realpath(found) != os.path.realpath("/usr/bin/bwrap"):
        shim = tempfile.mkdtemp()
        os.symlink("/usr/bin/bwrap", os.path.join(shim, "bwrap"))
        env["PATH"] = shim + os.pathsep + env["PATH"]
    before = deleted_files(cwd)
    try:
        r = run(cmd, input=(prompt + NO_DELETE).encode("utf-8"), cwd=cwd, env=env)
    finally:
        if shim:
            shutil.rmtree(shim, ignore_errors=True)
    deleted = sorted(deleted_files(cwd) - before)
    if deleted:
        print("Warning: files were deleted during the run. Find out who deleted them before deciding whether to restore them:"
              + "".join(f"\n  {d}" for d in deleted))
    log = (r.stderr + r.stdout).decode("utf-8", "replace")
    try:
        with open(out, encoding="utf-8") as f:
            answer = f.read().strip()
    finally:
        os.remove(out)
    if r.returncode or not answer:
        die(f"Codex failed (exit {r.returncode}):\n{log[-3000:]}")
    actual = re.search(r"^sandbox: (\S+)", log, re.M)
    if not actual or actual[1] != sandbox:
        die(f"The sandbox was not the expected {sandbox}, got: {actual and actual[1]}. Discarding this result.")
    sid = re.search(r"^session id: (\S+)", log, re.M)
    blocked = len(re.findall(r"^\S+Z\s+ERROR codex_core::tools::router", log, re.M))
    blocked += len(re.findall(r"^bwrap: ", r.stderr.decode("utf-8", "replace"), re.M))
    print(f"model: {spoken_name(model['slug'])} ({model['slug']}, {a.effort}{', fast' if a.fast else ''})")
    print(f"sandbox: {sandbox}\nsession: {sid[1] if sid else 'unknown, cannot resume'}")
    if blocked:
        print(f"Note: {blocked} tool calls failed or were blocked by the sandbox; Codex may not have read everything.")
    if a.write:
        changes = git_status(cwd)
        print("Changes:" + (" query failed, check git status before continuing" if changes is None
                            else "".join(f"\n  {c}" for c in changes) or " none"))
    print(f"\n{answer}")


if __name__ == "__main__":
    main()
