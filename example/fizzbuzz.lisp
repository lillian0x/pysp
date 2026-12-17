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

(fizzbuzz-range 1 15)
