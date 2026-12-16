import operator as op


# 1. 字句解析
def tokenize(chars: str) -> list:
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


# 環境（組み込み関数の登録）
env = {
    "+": op.add,
    "-": op.sub,
    "*": op.mul,
    "/": op.truediv,
}


# 3. 評価
def eval_lisp(x, env=env):
    if isinstance(x, str):  # シンボル参照
        return env[x]
    elif not isinstance(x, list):  # 数値リテラル
        return x
    elif x[0] == "define":  # 変数定義: (define r 10)
        _, symbol, exp = x
        env[symbol] = eval_lisp(exp, env)
    elif x[0] == "if":  # 条件分岐: (if test conseq alt)
        _, test, conseq, alt = x
        exp = conseq if eval_lisp(test, env) else alt
        return eval_lisp(exp, env)
    else:  # 関数呼び出し: (+ 1 2)
        proc = eval_lisp(x[0], env)
        args = [eval_lisp(arg, env) for arg in x[1:]]
        return proc(*args)


# 実行テスト
program = "(+ 1 (* 2 3))"
ast = read_from_tokens(tokenize(program))
print(eval_lisp(ast))  # => 7
