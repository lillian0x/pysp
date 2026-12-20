import unittest

import pysp
from tests.base import PyspTestCase


class TestTokenizer(unittest.TestCase):
    def test_tokenize_basic(self):
        code = "(+ 1 (* 2 3))"
        expected = ["(", "+", "1", "(", "*", "2", "3", ")", ")"]
        self.assertEqual(pysp.tokenize(code), expected)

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


class TestParser(PyspTestCase):
    def test_read_from_tokens(self):
        tokens = ["(", "+", "1", "(", "*", "2", "3", ")", ")"]
        expected_ast = ["+", 1, ["*", 2, 3]]
        self.assertEqual(pysp.read_from_tokens(tokens), expected_ast)

    def test_syntax_errors(self):
        with self.assertRaises(SyntaxError):
            self.run_lisp("(+ 1 2")
        with self.assertRaises(SyntaxError):
            self.run_lisp(")")
