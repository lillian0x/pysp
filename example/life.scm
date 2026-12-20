(begin
  ; --- 基本ユーティリティ ---
  (define (nth lst n)
    (if (= n 0)
        (car lst)
        (nth (cdr lst) (- n 1))))

  (define (len lst)
    (if (null? lst) 0 (+ 1 (len (cdr lst)))))

  (define (modulo a b)
    (% a b))

  ; グリッドから (r, c) のセル値を取得（トーラス構造で端が反対側につながる）
  (define (get-cell grid r c rows cols)
    (let ((rr (modulo (+ r rows) rows))
          (cc (modulo (+ c cols) cols)))
      (nth (nth grid rr) cc)))

  ; 周囲 8 マスの生存セル数を数える
  (define (count-neighbors grid r c rows cols)
    (+ (get-cell grid (- r 1) (- c 1) rows cols)
       (+ (get-cell grid (- r 1) c       rows cols)
          (+ (get-cell grid (- r 1) (+ c 1) rows cols)
             (+ (get-cell grid r       (- c 1) rows cols)
                (+ (get-cell grid r       (+ c 1) rows cols)
                   (+ (get-cell grid (+ r 1) (- c 1) rows cols)
                      (+ (get-cell grid (+ r 1) c       rows cols)
                         (get-cell grid (+ r 1) (+ c 1) rows cols)))))))))

  ; ライフゲームの世代更新ルール
  (define (next-cell alive neighbors)
    (cond
      ((= alive 1)
       (if (or (= neighbors 2) (= neighbors 3)) 1 0))
      (else
       (if (= neighbors 3) 1 0))))

  ; 1 行分の次世代を計算
  (define (next-row grid r c rows cols)
    (if (= c cols)
        '()
        (let ((alive (get-cell grid r c rows cols))
              (n (count-neighbors grid r c rows cols)))
          (cons (next-cell alive n)
                (next-row grid r (+ c 1) rows cols)))))

  ; 全行の次世代を計算
  (define (next-gen grid r rows cols)
    (if (= r rows)
        '()
        (cons (next-row grid r 0 rows cols)
              (next-gen grid (+ r 1) rows cols))))

  ; --- 描画処理 ---
  ; 横線を引くヘルパー（cols 個ぶん "--" を並べる）
  (define (print-border-inner n)
    (if (= n 0)
        (begin (display "+") (newline))
        (begin (display "--") (print-border-inner (- n 1)))))

  (define (print-border cols)
    (display "+")
    (print-border-inner cols))

  (define (print-row row)
    (if (null? row)
        (begin (display "|") (newline))
        (begin
          (display (if (= (car row) 1) "# " ". "))
          (print-row (cdr row)))))

  (define (print-rows grid)
    (if (null? grid)
        '()
        (begin
          (display "|")
          (print-row (car grid))
          (print-rows (cdr grid)))))

  (define (print-grid grid)
    (let ((cols (len (car grid))))
      (print-border cols)
      (print-rows grid)
      (print-border cols)))

  ; メインループ（画面クリアには ANSI エスケープシーケンスを使用）
  (define (run-life grid steps)
    (if (= steps 0)
        (newline)
        (begin
          (display "\033[H\033[J") ; カーソルを左上へ移動して画面クリア
          (print-grid grid)
          (sleep 0.15)
          (let ((rows (len grid))
                (cols (len (car grid))))
            (run-life (next-gen grid 0 rows cols) (- steps 1))))))

  ; --- 初期盤面（10x10 にグライダーを配置） ---
  (define init-grid
    '((0 1 0 0 0 0 0 0 0 0)
      (0 0 1 0 0 0 0 0 0 0)
      (1 1 1 0 0 0 0 0 0 0)
      (0 0 0 0 0 0 0 0 0 0)
      (0 0 0 0 0 0 0 0 0 0)
      (0 0 0 0 0 0 0 0 0 0)
      (0 0 0 0 0 0 0 0 0 0)
      (0 0 0 0 0 0 0 0 0 0)
      (0 0 0 0 0 0 0 0 0 0)
      (0 0 0 0 0 0 0 0 0 0)))

  (run-life init-grid 40))
