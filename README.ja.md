# codex-cowork

[English](README.md) | [繁體中文](README.zh-TW.md) | [简体中文](README.zh-CN.md) | 日本語

Claude Code と Codex が共同でレビューや分析を行うプラグインです。Codex が問題点を洗い出し、Claude が指摘を一つずつ検証して、採用するかどうかとその理由を説明します。重大な問題や大きな意見の相違がある場合は、Codex に再確認を依頼します。コードやドキュメント、計画のレビューから、まだ考えがまとまっていない段階での相談まで使えます。

本プラグインは個人が独自に開発したものです。OpenAI および Anthropic との提携関係はなく、両社の公認も受けていません。

解説と実例（英語）：[Let Claude Code Call Codex Directly for Adversarial Review](https://wellstsai.com/en/post/claude-codex-cowork/)

## codex-plugin-cc との違い

| | [codex-plugin-cc](https://github.com/openai/codex-plugin-cc)（OpenAI） | codex-cowork |
|---|---|---|
| 主な用途 | Git の差分レビューや作業の依頼 | コード、ドキュメント、計画、未解決の疑問のレビューと分析 |
| 呼び出し方 | スラッシュコマンドのほか、Claude を通じた作業の依頼も可能 | 普段の会話と同じように依頼する |
| レビュー対象 | 未コミットの変更やブランチの差分 | 指定したファイルや疑問 |
| Codex の回答後 | 返された内容をそのまま表示 | Claude が一つずつ検証し、重大な問題は再確認する |
| ファイルの編集 | レビューは読み取り専用。依頼内容によってはファイルの編集も可能 | Codex は既定で読み取り専用モードで実行。コードを書かせる場合は明示的な依頼と別の Git worktree が必要 |

## 必要なもの

- [Claude Code](https://code.claude.com/docs/en/quickstart) と [Codex CLI](https://developers.openai.com/codex/cli)（最新版にしてログイン済み）
- Python 3.7 以上
- Git

## インストール

Claude Code で次のコマンドを入力します。

```
/plugin marketplace add WellWells/codex-cowork
/plugin install codex-cowork@codex-cowork
```

その後、新しいセッションを開始します。

## 使い方

Codex も交えて作業するよう Claude に伝えます。例：

- 「`dedupe.py` を Codex にレビューしてもらい、確認できた問題を修正して」
- 「このデータ移行計画を実行する前に、Codex にチェックしてもらって」
- 「このテストがときどき失敗する原因を Codex と一緒に調べて」

Claude は Codex を呼び出す前に使用するモデル名を伝え、呼び出しに失敗した場合は Codex のレビューを経ていないことを明示します。スクリプトは既定で Codex の公開モデルのうち優先順位が最も高いものを使い、推論の強度はタスクに応じて Claude が選びます。

スクリプトは Codex の `config.toml` を読まないため、そこで有効にした fast mode は反映されません。Codex の Fast サービスティアを使うには、「fast mode で Codex にレビューさせて」のように明示してください。速くなる代わりに、プランの使用量を多く消費します。

## 更新

ターミナルで次のコマンドを実行します。

```bash
claude plugin marketplace update codex-cowork
claude plugin update codex-cowork@codex-cowork
```

その後、新しいセッションを開始します。

## プライバシーと安全性

- Codex が読んだ内容はすべて OpenAI に送信され、Codex はコンピューター上のどのファイルも読めます。会社や顧客のデータに使う前に、利用してよいか確認してください。
- skill は、機密情報を送る前にユーザーに確認すること、Codex が読む範囲を限定することを Claude に指示します。これはモデルへの指示であり、保証ではありません。
- Windows で検証したところ、Codex の読み取り専用サンドボックスではファイルの削除を防げませんでした。毎回のプロンプトで削除を禁止し、Git が新たな削除を検出するとスクリプトが警告しますが、未追跡のファイルや Git の管理対象から除外されたファイルは対象外です。重要なデータは事前にバックアップしてください。

## ライセンス

[MIT](LICENSE)

役に立ったら ⭐ をお願いします。
