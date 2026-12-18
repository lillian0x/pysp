# Pysp

Pythonで書かれたLISPインタプリタ

## 特徴

- 外部ライブラリ不要、Pure Python
- emacs キーバインド、複数行入力に対応したREPL
- Scheme Likeな文法

## 使える構文

- 特殊形式: `quote`, `define`, `if`, `lambda`, `begin`, `'`,`cond`,`let`,`set!`,`and`,`or`
- 演算子: `+`, `-`, `*`, `/`, `%`, `<`, `>`, `<=`, `>=`, `=`
- リスト操作: `car`, `cdr`, `cons`, `list`, `null?`
- コメント: `;` から行末まで
- アトム:`#f`,`#t`

## 使い方

### REPL

```bash
python pysp.py
```

```text
pysp> (define
...     (square x)
...       (* x x))
pysp> (square 7)
49
```

### ファイル実行

```bash
python pysp.py example/fizzbuzz.scm
```

## テスト

```bash
python -m unittest
```

## 開発

開発環境は`flake.nix`の`devShells`を使う事を推奨しますが、
Pythonがインストールされている環境では実行出来る筈です。
`devShells`を利用すると、コミット時に`nix fmt`を実行するフックがインストールされます。

手動でフォーマットする場合は以下のコマンドを実行して下さい。

```bash
nix fmt
```

## LLMの利用について

このプロジェクトは **AI-assisted, not AI-dependent** という方針で開発しています。

AI はあくまで開発を加速させるためのツール（設計の相談、デバッグ、テストやドキュメント作成の補助など）
として利用しており、Pysp 自体は AI の存在を前提とせずに設計・保守されています。
最終的なコードの確認・理解・動作検証はすべて自身で行っています。

## ライセンス

このプロジェクトは、以下のいずれかのライセンス（デュアルライセンス）の下で公開されています。お好きな方を選択できます。

- [ISC License](LICENSE-ISC)
- [ISC OMURICE-WARE License](LICENSE-OMURICE)

THE ISC OMURICE-WARE Licenseの詳細は[こちら](https://github.com/lillian0x/isc-omurice-ware)

## 作成時期

2026年12月
