import unittest

from pisp import eval_lisp, read_from_tokens, standard_env, tokenize


# 文字列を受け取って一気に実行するヘルパー関数
def run(program: str):
    # テストごとに環境（変数）が混ざらないようコピーを使う
    env = standard_env()
    return eval_lisp(read_from_tokens(tokenize(program)), env)


class TestLispInterpreter(unittest.TestCase):
    # 1. 字句解析のテスト
    def test_tokenize(self):
        code = "(+ 1 (* 2 3))"
        expected = ["(", "+", "1", "(", "*", "2", "3", ")", ")"]
        self.assertEqual(tokenize(code), expected)

    # 2. 構文解析のテスト
    def test_parser(self):
        tokens = ["(", "+", "1", "(", "*", "2", "3", ")", ")"]
        expected_ast = ["+", 1, ["*", 2, 3]]
        self.assertEqual(read_from_tokens(tokens), expected_ast)

    # 3. 評価（四則演算とネスト）のテスト
    def test_eval_arithmetic(self):
        self.assertEqual(run("(+ 1 2)"), 3)
        self.assertEqual(run("(+ 1 (* 2 3))"), 7)
        self.assertEqual(run("(- 10 (/ 6 2))"), 7.0)
        self.assertEqual(run("(- 10 (% 6 4))"), 8)

    # 4. 変数定義（define）のテスト
    def test_define(self):
        env = standard_env()
        eval_lisp(read_from_tokens(tokenize("(define x 10)")), env)
        result = eval_lisp(read_from_tokens(tokenize("(* x 5)")), env)
        self.assertEqual(result, 50)

    # 5. 条件分岐（if）のテスト
    def test_if(self):
        # 真のケース（1 は True 扱い）
        self.assertEqual(run("(if 1 100 200)"), 100)
        # 偽のケース（0 は False 扱い）
        self.assertEqual(run("(if 0 100 200)"), 200)


if __name__ == "__main__":
    unittest.main()
