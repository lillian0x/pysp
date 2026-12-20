from tests.base import PyspTestCase


class TestIO(PyspTestCase):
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
