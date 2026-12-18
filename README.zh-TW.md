# codex-cowork

[English](README.md) | 繁體中文 | [简体中文](README.zh-CN.md) | [日本語](README.ja.md)

讓 Claude Code 和 Codex 一起審查、分析的外掛。Codex 負責挑出問題，Claude 逐條查證，說明採納或駁回的理由，遇到致命問題或重大分歧再請 Codex 複審。程式碼、文件、方案和還沒想清楚的問題都適用。

本專案為個人獨立開發，與 OpenAI、Anthropic 無隸屬關係，也未獲其背書。

說明與實際例子：[讓 Claude Code 直接呼叫 Codex 做對抗式審查](https://wellstsai.com/post/claude-codex-cowork/)

## 和 codex-plugin-cc 的差別

| | [codex-plugin-cc](https://github.com/openai/codex-plugin-cc)（OpenAI） | codex-cowork |
|---|---|---|
| 重點 | 審查 git 改動、委派工作 | 審查與分析程式碼、文件、方案和未定的問題 |
| 呼叫方式 | slash 指令，也可請 Claude 委派工作 | 用一般對話要求 |
| 審查範圍 | 未 commit 的改動或分支差異 | 你指定的檔案和問題 |
| Codex 回覆後 | 照原樣呈現 | Claude 逐條查證，致命問題再追問 |
| 修改檔案 | 審查唯讀；委派工作可以改檔 | Codex 預設以唯讀模式執行；要寫程式須明確要求，並在獨立的 git worktree 進行 |

## 需求

- [Claude Code](https://code.claude.com/docs/en/quickstart) 和 [Codex CLI](https://developers.openai.com/codex/cli)，更新到最新版並登入
- Python 3.7 以上
- Git

## 安裝

在 Claude Code 輸入：

```
/plugin marketplace add WellWells/codex-cowork
/plugin install codex-cowork@codex-cowork
```

接著開一個新的 session。

## 使用

明確請 Claude 找 Codex 一起處理，例如：

- 「找 Codex 審查 `dedupe.py`，確認有問題就改。」
- 「執行這份資料遷移計畫前，先請 Codex 檢查。」
- 「跟 Codex 一起查這個測試為什麼時好時壞。」

Claude 呼叫 Codex 前會先說出使用的型號，呼叫失敗時會明講這次沒有經過 Codex 審查。腳本預設使用 Codex 公開清單中優先順序最高的型號，推理強度由 Claude 依任務決定。

腳本不讀你的 Codex `config.toml`，所以那裡開的 fast mode 不會生效。要用 Codex 的 Fast 服務層級，請直接說，例如「用 fast mode 請 Codex 審查」。速度較快，但會用掉較多方案額度。

## 更新

在終端機執行：

```bash
claude plugin marketplace update codex-cowork
claude plugin update codex-cowork@codex-cowork
```

接著開一個新的 session。

## 隱私與安全

- Codex 讀到的內容都會送到 OpenAI，而且它讀得到整台電腦的檔案。用在公司或客戶資料前，請先確認是否允許。
- skill 會要求 Claude 傳送機密資料前先問你，並限制 Codex 能讀的範圍。這是給模型的指示，不是保證。
- 我在 Windows 實測，Codex 的唯讀沙箱擋不住刪檔。每次的 prompt 都禁止刪檔，git 偵測到新的刪除時腳本也會警告，但未追蹤和被忽略的檔案不在範圍內。重要資料請先備份。

## 授權

[MIT](LICENSE)

覺得有幫助的話，請幫忙給個 ⭐。
