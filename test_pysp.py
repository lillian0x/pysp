import contextlib
import io
import unittest
from typing import Any

import pysp


# 文字列を受け取って一気に実行するヘルパー関数
def run(program: str) -> Any:
    # テストごとに環境（変数）が混ざらないようコピーを使う
    env = pysp.standard_env()
    return pysp.eval_lisp(pysp.read_from_tokens(pysp.tokenize(program)), env)


class TestLispInterpreter(unittest.TestCase):
    # 1. 字句解析のテスト
    def test_tokenize(self):
        code = "(+ 1 (* 2 3))"
        expected = ["(", "+", "1", "(", "*", "2", "3", ")", ")"]
        self.assertEqual(pysp.tokenize(code), expected)

    # 2. 構文解析のテスト
    def test_parser(self):
        tokens = ["(", "+", "1", "(", "*", "2", "3", ")", ")"]
        expected_ast = ["+", 1, ["*", 2, 3]]
        self.assertEqual(pysp.read_from_tokens(tokens), expected_ast)

    # 3. 評価（四則演算とネスト）のテスト
    def test_eval_arithmetic(self):
        self.assertEqual(run("(+ 1 2)"), 3)
        self.assertEqual(run("(+ 1 (* 2 3))"), 7)
        self.assertEqual(run("(- 10 (/ 6 2))"), 7.0)
        self.assertEqual(run("(- 10 (% 6 4))"), 8)

    # 4. 変数定義（define）のテスト
    def test_define(self):
        env = pysp.standard_env()
        pysp.eval_lisp(pysp.read_from_tokens(pysp.tokenize("(define x 10)")), env)
        result = pysp.eval_lisp(pysp.read_from_tokens(pysp.tokenize("(* x 5)")), env)
        self.assertEqual(result, 50)

    # 5. 条件分岐（if）のテスト
    def test_if(self):
        self.assertEqual(run("(if 1 100 200)"), 100)
        self.assertEqual(run("(if #f 100 200)"), 200)

    def test_quote(self):
        # 評価されずにそのままリストとして返るか
        self.assertEqual(run("(quote (1 2 3))"), [1, 2, 3])
        # シンボルが評価されずに文字列として返るか
        self.assertEqual(run("(quote foo)"), "foo")
        # 計算式を評価せずリストのまま保持できるか
        self.assertEqual(run("(quote (+ 1 2))"), ["+", 1, 2])

    def test_list_operations(self):
        # car: 先頭要素
        self.assertEqual(run("(car (quote (1 2 3)))"), 1)
        # cdr: 先頭以外
        self.assertEqual(run("(cdr (quote (1 2 3)))"), [2, 3])
        # cons: 先頭に要素を追加
        self.assertEqual(run("(cons 1 (quote (2 3)))"), [1, 2, 3])
        # list: 引数を評価してリスト化
        self.assertEqual(run("(list 1 (+ 1 1) 3)"), [1, 2, 3])

    def test_combined_list_ops(self):
        # 組み合わせテスト：2番目の要素を取り出す（car と cdr の連携）
        self.assertEqual(run("(car (cdr (quote (10 20 30))))"), 20)

    # 6. 比較演算子と null? のテスト
    def test_comparisons_and_null(self):
        self.assertTrue(run("(= 5 5)"))
        self.assertFalse(run("(= 5 3)"))
        self.assertTrue(run("(> 5 3)"))
        self.assertTrue(run("(< 3 5)"))
        self.assertTrue(run("(>= 5 5)"))
        self.assertTrue(run("(<= 3 3)"))
        self.assertTrue(run("(null? (quote ()))"))
        self.assertFalse(run("(null? (quote (1)))"))

    # 7. 文字列リテラルのテスト
    def test_string_literal(self):
        self.assertEqual(run('"hello"'), "hello")
        self.assertEqual(run('(if (= 1 1) "Fizz" "Buzz")'), "Fizz")

    # 8. lambdaのテスト
    def test_lambda(self):
        self.assertEqual(run("((lambda (x) (* x x)) 5)"), 25)

    # 9. begin（ローカルスコープ・クロージャ）のテスト
    def test_begin(self):
        code = """
        (begin
          (define add (lambda (a b) (+ a b)))
          (add 3 4))
        """
        self.assertEqual(run(code), 7)

    # 10. 未定義シンボルのエラーテスト（Env.find の検証）
    def test_undefined_symbol(self):
        with self.assertRaises(NameError):
            run("unknown_var")

    # 11. FizzBuzz
    def test_fizzbuzz(self):
        code = """
        (begin
          (define fizzbuzz-one
            (lambda (n)
              (if (= (% n 15) 0) "FizzBuzz"
                (if (= (% n 3) 0) "Fizz"
                  (if (= (% n 5) 0) "Buzz" n)))))
          (define fizzbuzz-range
            (lambda (i limit)
              (if (> i limit)
                (quote ())
                (cons (fizzbuzz-one i) (fizzbuzz-range (+ i 1) limit)))))
          (fizzbuzz-range 1 15))
        """
        expected = [
            1,
            2,
            "Fizz",
            4,
            "Buzz",
            "Fizz",
            7,
            8,
            "Fizz",
            "Buzz",
            11,
            "Fizz",
            13,
            14,
            "FizzBuzz",
        ]
        self.assertEqual(run(code), expected)

    # 12. Stalin Sort
    def test_stalin_sort(self):
        code = """
        (begin
          (define stalin-helper
            (lambda (lst max-val)
              (if (null? lst)
                (quote ())
                (if (>= (car lst) max-val)
                  (cons (car lst) (stalin-helper (cdr lst) (car lst)))
                  (stalin-helper (cdr lst) max-val)))))
          (define stalin-sort
            (lambda (lst)
              (if (null? lst)
                (quote ())
                (cons (car lst) (stalin-helper (cdr lst) (car lst))))))
          (stalin-sort (quote (1 2 5 3 4 7 6 9))))
        """
        self.assertEqual(run(code), [1, 2, 5, 7, 9])

    def test_tokenize_advanced(self):
        # 空白入り文字列とコメント、シングルクォートの混在
        code = """
        ; これはコメント (括弧が入っていても無視)
        (define msg "Hello, World!")
        (car '(1 2 3))
        """
        expected = [
            "(",
            "define",
            "msg",
            '"Hello, World!"',
            ")",
            "(",
            "car",
            "'",
            "(",
            "1",
            "2",
            "3",
            ")",
            ")",
        ]
        self.assertEqual(pysp.tokenize(code), expected)

    def test_quote_shorthand_and_float(self):
        self.assertEqual(run("'(1 2 3)"), [1, 2, 3])
        self.assertEqual(run("(car '(10 20))"), 10)
        self.assertAlmostEqual(run("(+ 1.5 2.25)"), 3.75)

    def test_syntax_errors(self):
        with self.assertRaises(SyntaxError):
            run("(+ 1 2")
        with self.assertRaises(SyntaxError):
            run(")")

    def test_define_function_shorthand(self):
        code = """
        (begin
          (define (square x) (* x x))
          (define (add a b) (+ a b))
          (add (square 3) (square 4)))
        """
        self.assertEqual(run(code), 25)

    def test_scheme_syntax(self):
        # cond と else
        code_cond = """
        (cond ((< 5 3) "lt")
              ((= 5 5) "eq")
              (else "other"))
        """
        self.assertEqual(run(code_cond), "eq")

        # let（ローカル束縛）と暗黙の begin
        code_let = """
        (let ((x 10)
              (y 20))
          (define z (+ x y))
          (* z 2))
        """
        self.assertEqual(run(code_let), 60)

        # #t / #f と set!
        code_set = """
        (begin
          (define count 0)
          (set! count (+ count 1))
          (if #f 0 count))
        """
        self.assertEqual(run(code_set), 1)


class TestIO(unittest.TestCase):
    def setUp(self):
        self.env = pysp.standard_env()

    def eval_with_stdout(self, code):
        """式を評価し、(戻り値, 標準出力の文字列) を返すヘルパー"""
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            tokens = pysp.tokenize(code)
            ast = pysp.read_from_tokens(tokens)
            result = pysp.eval_lisp(ast, self.env)
        return result, buf.getvalue()

    def test_display_symbol_and_number(self):
        _, out = self.eval_with_stdout("(display 'FizzBuzz)")
        self.assertEqual(out, "FizzBuzz")

        _, out = self.eval_with_stdout("(display 42)")
        self.assertEqual(out, "42")

    def test_display_no_trailing_newline(self):
        _, out = self.eval_with_stdout("(begin (display 'Fizz) (display 'Buzz))")
        self.assertEqual(out, "FizzBuzz")

    def test_newline(self):
        _, out = self.eval_with_stdout("(newline)")
        self.assertEqual(out, "\n")

    def test_display_and_newline_sequence(self):
        _, out = self.eval_with_stdout(
            "(begin (display 'Fizz) (newline) (display 'Buzz) (newline))"
        )
        self.assertEqual(out, "Fizz\nBuzz\n")

    def test_display_list(self):
        _, out = self.eval_with_stdout("(display '(1 2 3))")
        # display が to_scheme_str 等を通すなら "(1 2 3)"、そのまま print(x) なら "[1, 2, 3]"
        self.assertEqual(out, "(1 2 3)")

    def test_newline_rejects_extra_args(self):
        with self.assertRaises(TypeError):
            self.eval_with_stdout("(newline 1)")


if __name__ == "__main__":
    unittest.main()
