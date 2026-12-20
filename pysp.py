import functools
import math
import operator as op
import random
import re
import readline
import sys
import time

TOKEN_REGEX = re.compile(
    r"""
    ;[^\n]*              # コメント（; から行末まで）
    | "(?:\\.|[^"\\])*"  # 文字列リテラル（空白・エスケープ文字 \" に対応）
    | '                  # シングルクォート（quote の省略記法用）
    | \(                 # 開き括弧
    | \)                 # 閉じ括弧
    | [^\s()'"]+         # シンボル・数値（空白と区切り文字以外）
    """,
    re.VERBOSE,
)


# 1. 字句解析
def tokenize(chars: str) -> list[str]:
    return [tok for tok in TOKEN_REGEX.findall(chars) if not tok.startswith(";")]


# 整数 -> 浮動小数点 -> シンボル/文字列 の順で変換する
def atom(token: str):
    if token == "#t":
        return True
    if token == "#f":
        return False
    try:
        return int(token)
    except ValueError:
        try:
            return float(token)
        except ValueError:
            return token


# 2. 構文解析
def read_from_tokens(tokens: list[str]):
    if not tokens:
        raise SyntaxError("unexpected EOF")

    token = tokens.pop(0)
    if token == "(":
        L = []
        while tokens[0] != ")":
            L.append(read_from_tokens(tokens))
            if not tokens:
                raise SyntaxError("unexpected EOF: missing ')'")
        tokens.pop(0)  # ')' を捨てる
        return L
    elif token == ")":
        raise SyntaxError("unexpected ')'")
    elif token == "'":
        # 'x を (quote x) に変換
        return ["quote", read_from_tokens(tokens)]
    else:
        return atom(token)


class Env(dict):
    def __init__(self, parms=(), args=(), outer: "Env | None" = None):
        self.update(zip(parms, args))
        self.outer = outer

    def find(self, var):
        if var in self:
            return self
        if self.outer is not None:
            return self.outer.find(var)
        raise NameError(f"未定義のシンボルです: {var}")


class Procedure:
    def __init__(self, parms, body, env):
        self.parms = parms
        self.body = body
        self.env = env

    def __call__(self, *args):
        return eval_lisp(self.body, Env(self.parms, args, self.env))


def standard_env() -> Env:
    env = Env()
    env.update(
        {
            "+": lambda *args: sum(args),
            "*": lambda *args: functools.reduce(op.mul, args, 1),
            "-": lambda first, *rest: -first if not rest else first - sum(rest),
            "/": lambda first, *rest: (
                1 / first if not rest else functools.reduce(op.truediv, rest, first)
            ),
            "%": op.mod,
            "=": lambda *args: all(
                args[i] == args[i + 1] for i in range(len(args) - 1)
            ),
            "<": lambda *args: all(args[i] < args[i + 1] for i in range(len(args) - 1)),
            ">": lambda *args: all(args[i] > args[i + 1] for i in range(len(args) - 1)),
            "<=": lambda *args: all(
                args[i] <= args[i + 1] for i in range(len(args) - 1)
            ),
            ">=": lambda *args: all(
                args[i] >= args[i + 1] for i in range(len(args) - 1)
            ),
            "car": lambda x: x[0],
            "cdr": lambda x: x[1:],
            "cons": lambda x, y: [x] + y,
            "list": lambda *x: list(x),
            "max": lambda *x: max(x),
            "min": lambda *x: min(x),
            "append": lambda *lists: [item for lst in lists for item in lst],
            "string-append": lambda *args: "".join(str(a) for a in args),
            "null?": lambda x: x == [],
            "display": lambda x: print(lisp_str(x), end="", flush=True),
            "newline": lambda: print(flush=True),
            "sleep": lambda s: time.sleep(s),
            "sin": math.sin,
            "cos": math.cos,
            "sqrt": math.sqrt,
            "floor": math.floor,
            "random": random.random,
            "int": int,
            "str": str,
        }
    )
    return env


# 3. 評価
def eval_lisp(x, env):
    if isinstance(x, str):  # シンボル参照
        if x.startswith('"') and x.endswith('"') and len(x) >= 2:
            return bytes(x[1:-1], "utf-8").decode("unicode_escape")
        # そうでなければ変数・関数名としてスコープを辿って探す
        return env.find(x)[x]
    elif not isinstance(x, list):  # 数値リテラル
        return x
    elif x[0] == "quote":
        _, exp = x
        return exp
    elif x[0] == "define":  # 変数定義: (define r 10)
        if isinstance(x[1], list):
            # (define (func arg1 arg2 ...) body1 body2 ...)
            _, header, *bodies = x
            symbol, *parms = header
            body = ["begin", *bodies] if len(bodies) > 1 else bodies[0]
            env[symbol] = Procedure(parms, body, env)
        else:
            _, symbol, exp = x
            env[symbol] = eval_lisp(exp, env)
    elif x[0] == "if":  # 条件分岐: (if test conseq alt)
        _, test, conseq, alt = x
        exp = conseq if (eval_lisp(test, env)) is not False else alt
        return eval_lisp(exp, env)
    elif x[0] == "lambda":
        _, parms, *bodies = x
        body = ["begin", *bodies] if len(bodies) > 1 else bodies[0]
        return Procedure(parms, body, env)
    elif x[0] == "begin":
        val = None
        for exp in x[1:]:
            val = eval_lisp(exp, env)
        return val
    elif x[0] == "set!":
        # 既存変数の破壊的代入: (set! var exp)
        _, symbol, exp = x
        env.find(symbol)[symbol] = eval_lisp(exp, env)
    elif x[0] == "cond":
        for clause in x[1:]:
            test, *exps = clause
            if test == "else" or eval_lisp(test, env):
                body = ["begin", *exps] if len(exps) > 1 else exps[0]
                return eval_lisp(body, env)
        return None
    elif x[0] == "let":
        # (let ((var1 val1) (var2 val2)) body1 body2 ...)
        # Scheme の仕様通り ((lambda (var1 var2) body) val1 val2) に変換
        _, bindings, *bodies = x
        parms = [b[0] for b in bindings]
        args = [eval_lisp(b[1], env) for b in bindings]
        body = ["begin", *bodies] if len(bodies) > 1 else bodies[0]
        return eval_lisp(body, Env(parms, args, env))
    elif x[0] == "and":
        # 短絡評価する and
        val = True
        for exp in x[1:]:
            val = eval_lisp(exp, env)
            if val is False:
                return False
        return val

    elif x[0] == "or":
        # 短絡評価する or
        for exp in x[1:]:
            val = eval_lisp(exp, env)
            if val is not False:
                return val
        return False
    else:  # 関数呼び出し: (+ 1 2)
        proc = eval_lisp(x[0], env)
        args = [eval_lisp(arg, env) for arg in x[1:]]
        return proc(*args)


# PythonのオブジェクトをLisp表記の文字列に変換する
def lisp_str(exp) -> str:
    if exp is True:
        return "#t"
    if exp is False:
        return "#f"
    if isinstance(exp, list):
        return "(" + " ".join(map(lisp_str, exp)) + ")"
    return str(exp)


# 指定された .lisp ファイルを読み込み、先頭からすべての式を実行する
def run_file(filepath: str, env: Env | None = None):
    if env is None:
        env = standard_env()

    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()

    tokens = tokenize(source)
    result = None
    # トークンが残っている間、トップレベルの式を1つずつ読み込んで評価する
    while tokens:
        ast = read_from_tokens(tokens)
        result = eval_lisp(ast, env)
    return result


# 対話型実行環境（REPL）を起動する
def repl(prompt: str = "pysp> ", cont_prompt: str = "...   "):
    # enable emacs keybind
    readline.parse_and_bind("set editing-mode emacs")

    env = standard_env()
    print("Welcome to pysp! Type '(exit)' or press Ctrl+D to quit.")

    buffer = ""

    while True:
        try:
            line = input(cont_prompt if buffer else prompt)
        except (EOFError, KeyboardInterrupt):
            print()  # 改行して綺麗に終了する
            if buffer:
                buffer = ""
                continue
            break

        if not buffer and not line.strip():
            continue
        if not buffer and line.strip() == "(exit)":
            break

        buffer += line + "\n"

        tokens = tokenize(buffer)
        depth = tokens.count("(") - tokens.count(")")

        if depth > 0:
            continue

        try:
            while tokens:
                val = eval_lisp(read_from_tokens(tokens), env)
                if val is not None:
                    print(lisp_str(val))
        except Exception as e:  # noqa: BLE001
            print(f"Error: {e}")
        finally:
            buffer = ""


if __name__ == "__main__":
    if len(sys.argv) >= 2:
        # ファイルが指定されたら実行
        result = run_file(sys.argv[1])
        if result is not None:
            print(lisp_str(result))
    else:
        # 引数なしなら REPL を起動
        repl()
