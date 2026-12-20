import math

from tests.base import PyspTestCase


class TestPrimitives(PyspTestCase):
    def test_arithmetic(self):
        # +
        self.assertEqual(self.run_lisp("(+)"), 0)
        self.assertEqual(self.run_lisp("(+ 5)"), 5)
        self.assertEqual(self.run_lisp("(+ 1 2 3 4)"), 10)
        # *
        self.assertEqual(self.run_lisp("(*)"), 1)
        self.assertEqual(self.run_lisp("(* 5)"), 5)
        self.assertEqual(self.run_lisp("(* 2 3 4)"), 24)
        # -
        self.assertEqual(self.run_lisp("(- 5)"), -5)
        self.assertEqual(self.run_lisp("(- 10 3 2)"), 5)
        # /
        self.assertEqual(self.run_lisp("(/ 2)"), 0.5)
        self.assertEqual(self.run_lisp("(/ 20 2 2)"), 5.0)

    def test_comparisons_and_null(self):
        self.assertTrue(self.run_lisp("(= 3 3 3)"))
        self.assertFalse(self.run_lisp("(= 3 3 4)"))

        self.assertTrue(self.run_lisp("(< 1 2 3 4)"))
        self.assertFalse(self.run_lisp("(< 1 3 2)"))

        self.assertTrue(self.run_lisp("(> 4 3 2 1)"))
        self.assertFalse(self.run_lisp("(> 4 2 3)"))

        self.assertTrue(self.run_lisp("(<= 1 2 2 3)"))
        self.assertFalse(self.run_lisp("(<= 1 3 2)"))

        self.assertTrue(self.run_lisp("(>= 3 2 2 1)"))
        self.assertFalse(self.run_lisp("(>= 3 1 2)"))

        self.assertTrue(self.run_lisp("(null? (quote ()))"))
        self.assertFalse(self.run_lisp("(null? (quote (1)))"))

    def test_min_and_max(self):
        self.assertEqual(self.run_lisp("(max 1 5 3 2)"), 5)
        self.assertEqual(self.run_lisp("(min 4 2 8 1)"), 1)

    def test_string_literal(self):
        self.assertEqual(self.run_lisp('"hello"'), "hello")
        self.assertEqual(self.run_lisp('(if (= 1 1) "Fizz" "Buzz")'), "Fizz")

    def test_append(self):
        self.assertEqual(self.run_lisp("(append)"), [])
        self.assertEqual(
            self.run_lisp("(append '(1 2) '(3 4) '(5))"),
            [1, 2, 3, 4, 5],
        )
        self.assertEqual(self.run_lisp("(append '() '(1 2) '())"), [1, 2])

    def test_string_append(self):
        self.assertEqual(self.run_lisp("(string-append)"), "")
        self.assertEqual(
            self.run_lisp('(string-append "hello" " " "world")'),
            "hello world",
        )
        self.assertEqual(
            self.run_lisp('(string-append "val=" 42)'),
            "val=42",
        )

    def test_math_and_type_conversions(self):
        self.assertAlmostEqual(self.run_lisp("(sin 0)"), 0.0)
        self.assertAlmostEqual(self.run_lisp("(cos 0)"), 1.0)
        self.assertAlmostEqual(self.run_lisp(f"(sin {math.pi / 2})"), 1.0)
        self.assertEqual(self.run_lisp("(sqrt 9)"), 3.0)
        self.assertEqual(self.run_lisp("(floor 3.7)"), 3)
        self.assertEqual(self.run_lisp("(int 3.9)"), 3)
        self.assertEqual(self.run_lisp("(str 123)"), "123")

        r = self.run_lisp("(random)")
        self.assertGreaterEqual(r, 0.0)
        self.assertLess(r, 1.0)


class TestLists(PyspTestCase):
    def test_quote(self):
        self.assertEqual(self.run_lisp("(quote (1 2 3))"), [1, 2, 3])
        self.assertEqual(self.run_lisp("(quote foo)"), "foo")
        self.assertEqual(self.run_lisp("(quote (+ 1 2))"), ["+", 1, 2])

    def test_quote_shorthand(self):
        self.assertEqual(self.run_lisp("'(1 2 3)"), [1, 2, 3])
        self.assertEqual(self.run_lisp("(car '(10 20))"), 10)

    def test_list_operations(self):
        self.assertEqual(self.run_lisp("(car (quote (1 2 3)))"), 1)
        self.assertEqual(self.run_lisp("(cdr (quote (1 2 3)))"), [2, 3])
        self.assertEqual(self.run_lisp("(cons 1 (quote (2 3)))"), [1, 2, 3])
        self.assertEqual(self.run_lisp("(list 1 (+ 1 1) 3)"), [1, 2, 3])
        self.assertEqual(self.run_lisp("(car (cdr (quote (10 20 30))))"), 20)


class TestSpecialForms(PyspTestCase):
    def test_define_and_lookup(self):
        self.run_lisp("(define x 10)")
        self.assertEqual(self.run_lisp("(* x 5)"), 50)

    def test_undefined_symbol(self):
        with self.assertRaises(NameError):
            self.run_lisp("unknown_var")

    def test_if(self):
        self.assertEqual(self.run_lisp("(if 1 100 200)"), 100)
        self.assertEqual(self.run_lisp("(if #f 100 200)"), 200)

    def test_lambda(self):
        self.assertEqual(self.run_lisp("((lambda (x) (* x x)) 5)"), 25)

    def test_begin(self):
        code = """
        (begin
          (define add (lambda (a b) (+ a b)))
          (add 3 4))
        """
        self.assertEqual(self.run_lisp(code), 7)

    def test_define_function_shorthand(self):
        code = """
        (begin
          (define (square x) (* x x))
          (define (add a b) (+ a b))
          (add (square 3) (square 4)))
        """
        self.assertEqual(self.run_lisp(code), 25)

    def test_cond(self):
        code = """
        (cond ((< 5 3) "lt")
              ((= 5 5) "eq")
              (else "other"))
        """
        self.assertEqual(self.run_lisp(code), "eq")

    def test_let(self):
        code = """
        (let ((x 10)
              (y 20))
          (define z (+ x y))
          (* z 2))
        """
        self.assertEqual(self.run_lisp(code), 60)

    def test_set_bang(self):
        code = """
        (begin
          (define count 0)
          (set! count (+ count 1))
          (if #f 0 count))
        """
        self.assertEqual(self.run_lisp(code), 1)
