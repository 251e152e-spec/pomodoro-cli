# pomodoro-cli

[![CI](https://github.com/251e152e-spec/pomodoro-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/251e152e-spec/pomodoro-cli/actions/workflows/ci.yml)

勉強・作業用のシンプルなポモドーロタイマーです。ターミナルから起動して「作業→休憩」を繰り返し、完了したセッションはローカルに自動保存されるので、今日・今週の作業時間や連続記録（ストリーク）をいつでも確認できます。

## 目的

集中して勉強・作業するために時間を区切りたい、かつ「今日どれだけやったか」を後から振り返りたい、という日常的なニーズのために作りました。既存のポモドーロアプリはブラウザやスマホアプリが多く、ターミナルで作業しているときに画面を切り替えずに使えるものが欲しかったため、CLIツールとして実装しています。

## 具体的な使用例
ターミナルで作業している最中に画面を切り替えることなくそのまま集中モードへ入れ、重いタスクに合わせて作業時間をサッとカスタマイズすることも可能です。また、急な割り込みで Ctrl+C 中断しても完了したセッションは自動保存されるため、一日の終わりに「今日どれくらい集中できたか」をサクッと振り返り、日報作成やモチベーション維持に役立てられます。

## インストール方法

```bash
git clone https://github.com/251e152e-spec/pomodoro-cli.git
cd pomodoro-cli
pip install .
```

## 一番簡単な使い方

デフォルト設定（25分作業→5分休憩、4サイクルごとに15分の長休憩）で開始:

```bash
pomodoro start
```

1サイクルだけ、作業時間を50分にカスタマイズ:

```bash
pomodoro start --cycles 1 --work 50 --short-break 10
```

途中で終わりたいときは `Ctrl+C` で中断できます（それまでに完了したセッションはちゃんと記録されています）。

今日・今週・合計の作業時間と連続記録を見る:

```bash
pomodoro stats
```

直近の記録一覧を見る:

```bash
pomodoro history --limit 10
```

履歴は `~/.pomodoro_cli/history.json` にJSON形式で保存されます。

## 開発環境設定（開発者向け）

[uv](https://github.com/astral-sh/uv) を利用します。

```bash
pip install uv
uv venv .venv
. .venv/bin/activate
uv pip install -e ".[dev]"
pytest
```

## テストの実行方法（開発者向け）

```bash
. .venv/bin/activate
pytest
```

型チェックと Lint:

```bash
mypy src
ruff check src tests
```

## ライセンス

MIT License. `LICENSE` を参照してください。
