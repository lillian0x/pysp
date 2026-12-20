from tests.base import PyspTestCase


class TestExamples(PyspTestCase):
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
        self.assertEqual(self.run_lisp(code), expected)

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
        self.assertEqual(self.run_lisp(code), [1, 2, 5, 7, 9])
