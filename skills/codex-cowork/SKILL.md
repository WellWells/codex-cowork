---
name: codex-cowork
description: Ask the Codex CLI to review, analyze, brainstorm or implement part of a task, then verify each finding. Use when the user asks to work with Codex, wants a second opinion from another model, or pastes Codex output.
when_to_use: Related terms include adversarial review, cross-review, 對抗式審查, 交叉審查, 雙核協作, 对抗式审查, 交叉审查, 双核协作, クロスレビュー.
---

# Codex Cowork

You and Codex are peers: Codex does the thinking (reviewing, enumerating, reasoning through), you do the work. You call Codex directly, verify each point it returns, and give the user one consolidated conclusion.

You perform every action yourself: editing files, running tests, git, the browser, Office files and any MCP tools. If some data can only be obtained by taking an action, get it first and put it in the prompt. Evaluate any action Codex recommends, and carry out the ones you approve yourself.

Codex may freely read files, run commands and run tests, but **deleting, moving and cleaning up files is always your job**. Never ask Codex to delete anything in a prompt. When it lists files under "suggested deletions", read them before you decide.

Reply in the user's language, and ask Codex to answer in that language too.

## 1. Opening

Once sections 2 and 3 confirm Codex should be called and any required consent is given, look up the model and tell the user which model you will use, for example: "I'll ask Codex GPT-6.3-Astra to review this plan."

The commands below use `python3`. On Windows, replace it with `python` from the first call: `python3` there is often a Microsoft Store placeholder that runs nothing and exits with code 49. If the command is missing, is that placeholder or is older than 3.7, try `python`, then `py -3`. Use the one that works for every later command.

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/ask_codex.py" --name
```

By default the script picks the highest-priority public model from `codex debug models`. Add `--model` only when the user names a model, and pass the same value to the name lookup, the real call and every resume.

## 2. Pick the scenario

| Scenario | Give Codex | You handle |
|---|---|---|
| Adversarial review (default) | Find problems in the plan, document or code | Verify each point, fix it or push back |
| Vague requirements | Enumerate ambiguities and possible approaches | Narrow them to 2-3 decisions for the user |
| The user explicitly wants Codex to write code | Write code in a separate git worktree | Review the diff, run tests, commit, merge |
| The user pastes Codex output | Call Codex only if you need to follow up | Review it if it is a plan; answer point by point if it is a critique |

Hand Codex enumeration, detailed expansion and repeated reasoning first, unless the user limits its usage.

## 3. Check what may be sent

Everything Codex reads is sent to OpenAI. When the user asks for Codex, they agree to send the files relevant to that task. If the user only talks about Codex, or Codex is just the topic, do not call it. If the user asks for an adversarial review or cross-review without naming Codex, ask before calling it.
If the content includes client or vendor quotes, contracts, emails or unreleased designs, or personal data, passwords or keys, list the files you would send and get the user's consent first.

Codex can read any file on the computer, so the prompt must state which files it may read and tell it not to read `.env` files, keys or other secrets.

## 4. Calling Codex

Use Write to save the prompt to the system temp folder as UTF-8, with a new file name each time, and pass it with `--prompt-file`:

```bash
# read-only; on Windows use python, as in section 1
python3 "${CLAUDE_SKILL_DIR}/scripts/ask_codex.py" --effort high --cd "project dir" --prompt-file "prompt file"
```

- Continue the same session: add `--resume "session id"`.
- Let Codex write code: point `--cd` at the worktree root and add `--write`.

Choose the reasoning effort yourself for each task; do not ask the user:

| Effort | Use for |
|---|---|
| `low` | Checking a single fact, formatting or wording |
| `medium` | Small reviews, re-reviewing fixes, listing options |
| `high` | Ordinary code or plan reviews, comparing several approaches |
| `xhigh` | Cross-file architecture, concurrency, security, data loss, hard-to-reproduce bugs |
| `max` | Mistakes that are costly and hard to undo, such as production data migrations or zero-downtime launches |

When a task falls between two levels, weigh the cost of a mistake and pick the higher level if it is high. Use `ultra`, `persistent` and similar levels only when the user asks. If the model does not support the chosen effort, the script lists the supported ones.

- Run `high` and above with `run_in_background`.
- Add `--web` when Codex needs current information.
- Add `--fast` only when the user asks for Codex's fast mode or Fast tier; it is faster but uses more of their plan's usage. Keep passing it on each resume of that session. The user's own fast mode setting does not apply, because the script ignores their config. If the model has no Fast tier, the script stops; tell the user and ask whether to run at standard speed.
- Always call Codex through this script. The user's own Codex config may grant full access or connect other MCP servers; the script bypasses that config and checks the sandbox after each run.
- In testing, the Windows `unelevated` sandbox blocks creating files but **does not block deletion**, even in read-only mode. The script adds a no-deletion rule to every prompt and warns when git status shows new deletions. If you see the warning, find out who deleted the files before deciding whether to restore them. Untracked and ignored files produce no warning.
- Write mode requires a clean, linked git worktree. Commit between rounds so changes to tracked files can be restored. Git cannot recover untracked or ignored files.
- In write mode, do not ask Codex to install packages or commit; both failed inside the sandbox in testing. Install dependencies beforehand and do the commits yourself.

### Writing the prompt

Codex cannot see this conversation. Write, in order:

1. Background and goal: what to solve, who it is for, constraints already decided.
2. Scope: absolute file paths, or the `git diff` range to review. Say it may read only these and directly related files.
3. The task.
4. Output format, in the user's language.

For a review, give only the content under review and the requirements. Keep your own opinion, your suspicions and how confident the user is for the next round, so Codex judges independently.

For a review task, use this text, translated into the output language:

```text
Do an adversarial review of the scope above. Assume it has problems and find the situations that make it fail: edge cases, error handling, data loss, security, performance, architecture and unstated assumptions.
Write each problem in this order:
[Critical] / [Risk] / [Improvement] one-sentence summary
- Location: file:line or section
- Trigger: the concrete input or state, and what it causes
- Evidence: code, a test you ran, or documentation; mark it "speculative" if you cannot confirm it
- Suggested fix
Sort by severity. No praise. If there are no problems, say so.
```

## 5. Verify and push back

Verify every point from Codex yourself first (read the source, reproduce it, run tests), then decide:

- **Accept**: the problem is real; fix it and verify the fix. If the user only asked for a review, list the suggested fixes without editing files.
- **Reject**: a misjudgment or over-engineering; give the technical reason.
- **Open**: the trade-off belongs to the user, or you cannot reach a conclusion.

If there is a critical finding, whatever the language of its label, or an important rejection, use `--resume` to send your reasoning and the fix results back to Codex for another look. Go back and forth at most 2 rounds; if you still disagree, stop, give your recommended decision and its cost, and let the user decide.

## 6. Report

Write, in order:

1. Conclusion: whether it is usable, or which option you recommend.
2. Accepted items and the fix results, labeled with the output-language equivalents of `[Critical]` / `[Risk]` / `[Improvement]`.
3. Rejected items and why.
4. Decisions the user needs to make.

Leave out sections with nothing in them. Give Codex's original text only if the user asks for it.

## When the call fails

| Situation | What to do |
|---|---|
| Not signed in or the login has expired | Ask the user to run `! codex login` |
| The model needs a newer CLI | Run `codex update` after the user agrees; if self-update is unavailable, update Codex the way it was installed |
| Tool calls are reported as failing | Check that Codex could read the files it needed; if not, add them to the prompt and ask again |
| Codex still cannot be called | Tell the user why, and end your reply with a `### Prompt for Codex` code block they can paste by hand |

If Codex did not reply successfully, say plainly that this round was not reviewed by Codex.
