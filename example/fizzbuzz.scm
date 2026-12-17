(define (fizzbuzz-one n)
  (cond ((= (% n 15) 0) "FizzBuzz")
        ((= (% n 3) 0)  "Fizz")
        ((= (% n 5) 0)  "Buzz")
        (else n)))

(define (fizzbuzz-range i limit)
  (if (> i limit)
      '()
      (cons (fizzbuzz-one i) (fizzbuzz-range (+ i 1) limit))))

(fizzbuzz-range 1 15)
