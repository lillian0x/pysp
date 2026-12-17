# Pysp

Pythonで書かれたLISPインタプリタ

## 特徴

- 外部ライブラリ不要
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

開発環境は`flake.nix`の`devShells`を使う事を推奨します。
コミット時に`nix fmt`を実行するフックがインストールされます。

手動でフォーマットする場合は以下のコマンドを実行して下さい。
```bash
nix fmt
```
