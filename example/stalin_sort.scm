; Stalin Sort
; リストを先頭から走査し、直前の最大値より小さい要素を「粛清（削除）」して
; O(n) で昇順リストを作るジョークアルゴリズム

(define (stalin-sort-helper max-val lst)
  (cond ((null? lst) '())
        ((>= (car lst) max-val)
         (cons (car lst)
               (stalin-sort-helper (car lst) (cdr lst))))
        (else
         (stalin-sort-helper max-val (cdr lst)))))

(define (stalin-sort lst)
  (if (null? lst)
      '()
      (stalin-sort-helper (car lst) lst)))

; 実行例
(define sample '(1 2 5 3 5 7 2 9 8 10))
(display "befor")
(display sample)
(newline)
(display "after")
(stalin-sort sample)
; => (1 2 5 5 7 9 10)
