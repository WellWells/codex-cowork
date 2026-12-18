# codex-cowork

[English](README.md) | [繁體中文](README.zh-TW.md) | 简体中文 | [日本語](README.ja.md)

这个插件让 Claude Code 和 Codex 共同审查和分析问题。Codex 负责找出问题，Claude 逐条核实，说明采纳或驳回的理由，遇到严重问题或重大分歧时再请 Codex 复审。适用于代码、文档、方案，以及尚未理清的问题。

本项目由个人独立开发，与 OpenAI、Anthropic 无隶属关系，也未获其认可。

使用说明与实际案例（繁体中文）：[讓 Claude Code 直接呼叫 Codex 做對抗式審查](https://wellstsai.com/post/claude-codex-cowork/)

## 与 codex-plugin-cc 的区别

| | [codex-plugin-cc](https://github.com/openai/codex-plugin-cc)（OpenAI） | codex-cowork |
|---|---|---|
| 重点 | 审查 git 改动、委派任务 | 审查与分析代码、文档、方案及尚未理清的问题 |
| 调用方式 | 斜杠命令，也可以让 Claude 委派任务 | 用自然语言提出请求 |
| 审查范围 | 未提交的改动或分支差异 | 你指定的文件和问题 |
| Codex 回复后 | 按原样呈现 | Claude 逐条核实，严重问题再追问 |
| 修改文件 | 审查只读；委派任务可以修改文件 | Codex 默认以只读模式运行；需要写代码时须明确要求，并在独立的 git worktree 中进行 |

## 要求

- [Claude Code](https://code.claude.com/docs/en/quickstart) 和 [Codex CLI](https://developers.openai.com/codex/cli)，已更新到最新版并登录
- Python 3.7 或更高版本
- Git

## 安装

在 Claude Code 中输入：

```
/plugin marketplace add WellWells/codex-cowork
/plugin install codex-cowork@codex-cowork
```

然后新建一个会话。

## 使用

直接告诉 Claude 你希望让 Codex 一起处理，例如：

- “让 Codex 审查 `dedupe.py`，确认有问题就修改。”
- “执行这份数据迁移计划前，先请 Codex 检查。”
- “和 Codex 一起查一下这个测试为什么时好时坏。”

Claude 调用 Codex 前会先说明使用的模型，调用失败时会明确说明这次没有经过 Codex 审查。脚本默认使用 Codex 公开列表中优先级最高的模型，推理强度由 Claude 根据任务决定。

脚本不读取你的 Codex `config.toml`，所以那里开启的 fast mode 不会生效。要使用 Codex 的 Fast 服务层级，请直接说明，例如“用 fast mode 让 Codex 审查”。速度更快，但会消耗更多套餐额度。

## 更新

在终端中运行：

```bash
claude plugin marketplace update codex-cowork
claude plugin update codex-cowork@codex-cowork
```

然后新建一个会话。

## 隐私与安全

- Codex 读取的内容都会发送给 OpenAI，而且它能读取整台电脑上的文件。处理公司或客户数据前，请先确认是否允许。
- skill 会要求 Claude 在发送机密信息前先询问你，并限制 Codex 可读取的范围。这是给模型的指示，不是保证。
- 我在 Windows 上测试时，Codex 的只读沙箱无法阻止文件被删除。每次发送的提示词都会明确禁止删除文件，Git 检测到有文件被删除时脚本也会发出警告，但未跟踪和被忽略的文件不在检测范围内。请提前备份重要数据。

## 许可证

[MIT](LICENSE)

如果觉得有帮助，请给个 ⭐。
