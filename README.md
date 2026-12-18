# codex-cowork

English | [繁體中文](README.zh-TW.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

A Claude Code plugin for reviewing and analyzing work with Codex. Codex looks for problems. Claude verifies each finding, explains what it accepts or rejects, and asks Codex to recheck critical issues or major disagreements. It works on code, documents, plans and open questions.

This is an independent project, not affiliated with or endorsed by OpenAI or Anthropic.

Write-up with real examples: [Let Claude Code Call Codex Directly for Adversarial Review](https://wellstsai.com/en/post/claude-codex-cowork/)

## Compared with codex-plugin-cc

| | [codex-plugin-cc](https://github.com/openai/codex-plugin-cc) (OpenAI) | codex-cowork |
|---|---|---|
| Focus | Reviewing git changes and delegating tasks | Reviewing and analyzing code, documents, plans and open questions |
| How to call it | Slash commands; Claude can also delegate to it | Ask in plain language |
| Review scope | Uncommitted changes or a branch diff | Files and questions you specify |
| After Codex replies | Findings are shown as returned | Claude verifies each finding and follows up on critical issues |
| File edits | Review is read-only; delegated tasks can edit files | Codex runs read-only by default; writing requires an explicit request and a separate git worktree |

## Requirements

- [Claude Code](https://code.claude.com/docs/en/quickstart) and the [Codex CLI](https://developers.openai.com/codex/cli), up to date and signed in
- Python 3.7+
- Git

## Install

In Claude Code:

```
/plugin marketplace add WellWells/codex-cowork
/plugin install codex-cowork@codex-cowork
```

Start a new session.

## Usage

Ask Claude to involve Codex, for example:

- "Have Codex review `dedupe.py` and fix the confirmed issues."
- "Ask Codex to check this migration plan before I run it."
- "Work out with Codex why this test is flaky."

Claude names the Codex model before calling it. If a call fails, Claude says Codex did not review the work. By default the script uses the highest-priority public Codex model, and Claude picks the reasoning effort for each task.

The script ignores your Codex `config.toml`, including fast mode. To use Codex's Fast service tier, ask for it, for example "have Codex review this in fast mode". It is faster but uses more of your plan's usage.

## Update

In a terminal:

```bash
claude plugin marketplace update codex-cowork
claude plugin update codex-cowork@codex-cowork
```

Then start a new session.

## Privacy and safety

- Everything Codex reads is sent to OpenAI, and Codex can read any file on your computer. Check before using it with company or client data.
- The skill tells Claude to ask before sending confidential material and to limit what Codex reads. This is an instruction to the model, not a guarantee.
- In my Windows tests, the Codex read-only sandbox did not prevent file deletion. Every prompt forbids deletion, and the script warns about new deletions git detects, but untracked and ignored files are not covered. Back up important data first.

## License

[MIT](LICENSE)

If codex-cowork helps you, please give it a ⭐.
