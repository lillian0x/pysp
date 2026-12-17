import operator as op
import re
import readline
import sys


# 1. 字句解析
def tokenize(chars: str) -> list:
    chars = re.sub(r";.*", "", chars)
    return chars.replace("(", " ( ").replace(")", " ) ").split()


# 2. 構文解析
def read_from_tokens(tokens: list):
    token = tokens.pop(0)
    if token == "(":
        L = []
        while tokens[0] != ")":
            L.append(read_from_tokens(tokens))
        tokens.pop(0)  # ')' を捨てる
        return L
    else:
        try:
            return int(token)
        except ValueError:
            return str(token)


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
            "+": op.add,
            "-": op.sub,
            "*": op.mul,
            "/": op.truediv,
            "%": op.mod,
            ">": op.gt,
            "<": op.lt,
            ">=": op.ge,
            "<=": op.le,
            "=": op.eq,
            "car": lambda x: x[0],
            "cdr": lambda x: x[1:],
            "cons": lambda x, y: [x] + y,
            "list": lambda *x: list(x),
            "null?": lambda x: x == [],
        }
    )
    return env


# 3. 評価
def eval_lisp(x, env):
    if isinstance(x, str):  # シンボル参照
        if x.startswith('"') and x.endswith('"'):
            return x[1:-1]
        # そうでなければ変数・関数名としてスコープを辿って探す
        return env.find(x)[x]
    elif not isinstance(x, list):  # 数値リテラル
        return x
    elif x[0] == "quote":
        _, exp = x
        return exp
    elif x[0] == "define":  # 変数定義: (define r 10)
        _, symbol, exp = x
        env[symbol] = eval_lisp(exp, env)
    elif x[0] == "if":  # 条件分岐: (if test conseq alt)
        _, test, conseq, alt = x
        exp = conseq if eval_lisp(test, env) else alt
        return eval_lisp(exp, env)
    elif x[0] == "lambda":
        _, parms, body = x
        return Procedure(parms, body, env)
    elif x[0] == "begin":
        val = None
        for exp in x[1:]:
            val = eval_lisp(exp, env)
        return val
    else:  # 関数呼び出し: (+ 1 2)
        proc = eval_lisp(x[0], env)
        args = [eval_lisp(arg, env) for arg in x[1:]]
        return proc(*args)


# PythonのオブジェクトをLisp表記の文字列に変換する
def lisp_str(exp) -> str:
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
def repl(prompt: str = "pisp> ", cont_prompt: str = "...   "):
    # enable emacs keybind
    readline.parse_and_bind("set editing-mode emacs")

    env = standard_env()
    print("Welcome to pisp! Type '(exit)' or press Ctrl+D to quit.")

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
