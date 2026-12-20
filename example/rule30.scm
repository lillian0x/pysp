(begin
  (define (rule30 l c r)
    (cond
      ((and (= l 1) (= c 0) (= r 0)) 1)
      ((and (= l 0) (= c 1) (= r 1)) 1)
      ((and (= l 0) (= c 1) (= r 0)) 1)
      ((and (= l 0) (= c 0) (= r 1)) 1)
      (else 0)))

  (define (next-row prev left)
    (if (null? prev)
        '()
        (cons (rule30 left (car prev) (if (null? (cdr prev)) 0 (car (cdr prev))))
              (next-row (cdr prev) (car prev)))))

  (define (print-row row)
    (if (null? row)
        (newline)
        (begin
          (display (if (= (car row) 1) "#" " "))
          (print-row (cdr row)))))

  (define (run-ca row steps)
    (if (= steps 0)
        (newline)
        (begin
          (print-row row)
          (run-ca (next-row row 0) (- steps 1)))))

  ; 中央だけ 1 の初期行（幅 31）を作って 15 ステップ描画
  (define init '(0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0))
  (run-ca init 15))
