# Pysp

Pure Pythonで書かれたScheme likeな文法を持つ軽量LISPインタプリタ

## 特徴

- **軽量・外部依存ゼロ**: Pure Python かつ単一ファイル（`pysp.py`）で完結し、Python環境があればすぐに実行可能
- **実用的な Scheme サブセット**: クロージャ、可変長演算子、短絡評価（`and`/`or`）、`let`/`cond`/`set!` に対応
- **使いやすい REPL**: emacs キーバインドと括弧の深さに応じた複数行入力をサポート
- **表現力の高い組み込み関数**: 数学関数や `sleep` を備え、ターミナル上でアニメーションやジェネレーティブアートを実行可能

## 使える構文

| カテゴリ | 構文・関数 |
| :--- | :--- |
| **特殊形式** | `quote`, `'`, `define`, `if`, `lambda`, `begin`, `cond`, `let`, `set!`, `and`, `or` |
| **演算子** | `+`, `-`, `*`, `/`, `%`, `<`, `>`, `<=`, `>=`, `=` |
| **リスト操作** | `car`, `cdr`, `cons`, `list`, `null?`, `append` |
| **数学・乱数** | `sin`, `cos`, `sqrt`, `floor`, `random`, `max`, `min` |
| **文字列・型変換** | `string-append`, `int`, `str` |
| **入出力・制御** | `display`, `newline`, `sleep` |
| **その他** | コメント (`;` から行末まで), 真偽値 (`#t`, `#f`) |

## 使い方

### REPL

```bash
python pysp.py
```

![Main REPL Demo](assets/repl.gif)

### ファイル実行

```bash
python pysp.py example/donut.scm
```
![Donut Math Demo](assets/donut.gif)

<details>
<summary>他のデモ・スクリーンショットを見る</summary>

| Stalin Sort | FizzBuzz |
| :---: | :---: |
| ![Stalin Sort Demo](assets/stalin_sort.gif) | ![Fizzbuzz Demo](assets/fizzbuzz.gif) |


| Life Game | Rule30 |
| :---: | :---: |
| ![Life Game Demo](assets/life.gif) | ![Rule30 Demo](assets/rule30.gif) |

</details>

## テスト

```bash
python -m unittest
```

詳細を確認したい場合は以下のコマンドを実行して下さい。

```bash
python -m unittest -v
```

## 開発

開発環境は`flake.nix`の`devShells`を使う事を推奨しますが、
Pythonがインストールされている環境では実行出来る筈です。
`devShells`を利用すると、コミット時に`nix fmt`を実行するフックがインストールされます。

手動でフォーマットする場合は以下のコマンドを実行して下さい。

```bash
nix fmt
```

## ライセンス

此のプロジェクトは、以下の何れかのライセンス（デュアルライセンス）の下で公開されています。
お好きな方を選択出来ます。

- [ISC License](LICENSE-ISC)
- [ISC OMURICE-WARE License](LICENSE-OMURICE) 詳細は[此方](https://github.com/lillian0x/isc-omurice-ware)

## LLMの利用について

LLM は飽く迄開発を加速させる為のツール（設計の相談、デバッグ、テストやドキュメント作成の補助等）
として利用しており、Pysp 自体は LLM の存在を前提とせずに設計・保守されています。
最終的なコードの確認・理解・動作検証は全て自身で行っています。

| 工程 | 自分の担当（判断・工夫） | LLMの活用（壁打ち・補助） |
| :--- | :--- | :--- |
| **企画・設計** | 開発方針、採用文法の決定、Nix/`git-hooks.nix` に拠る環境設計 | 改善の優先順位の壁打ち、Scheme仕様（`let` と `cond` の挙動や短絡評価など）の確認 |
| **実装** | コードの構造把握、各機能の統合、仕様に沿っているかの確認 | 正規表現トークナイザや特殊形式（`define`省略記法・`set!`等）の実装案、`example/*.scm` の雛形作成 |
| **デバッグ・検証** | テスト実行と合否確認、`unittest` やサンプル実行の `git-hooks.nix` を用いた自動化 | テスト・エラー原因調査、テストケースの作成補助 |
| **ドキュメント** | 方針、ライセンスの決定、最終編集 | READMEのドラフト作成 |

## 作成時期

2026年師走
