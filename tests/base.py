import contextlib
import io
import unittest
from typing import Any

import pysp


class PyspTestCase(unittest.TestCase):
    """Pysp テスト用の共通基底クラス"""

    def setUp(self) -> None:
        self.env = pysp.standard_env()

    def run_lisp(self, program: str) -> Any:
        """現在の環境で式を評価して結果を返す"""
        tokens = pysp.tokenize(program)
        ast = pysp.read_from_tokens(tokens)
        return pysp.eval_lisp(ast, self.env)

    def eval_with_stdout(self, program: str) -> tuple[Any, str]:
        """式を評価し、(戻り値, 標準出力の文字列) を返す"""
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            result = self.run_lisp(program)
        return result, buf.getvalue()
