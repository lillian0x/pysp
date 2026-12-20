(begin
  ; --- 定数・設定 ---
  (define W 44)
  (define H 22)
  (define PI 3.14159265)

  ; こんがりキツネ色（グレイズド／オールドファッション風）
  (define (shade l)
    (cond ((< l 0)  " ")
          ((< l 1)  "\033[38;5;52m.")   ; 濃い焦げ茶
          ((< l 2)  "\033[38;5;58m,")
          ((< l 3)  "\033[38;5;94m-")   ; 焼き色ブラウン
          ((< l 4)  "\033[38;5;130m~")
          ((< l 5)  "\033[38;5;136m:")  ; キャラメル
          ((< l 6)  "\033[38;5;172m;")
          ((< l 7)  "\033[38;5;173m=")  ; こんがりオレンジ
          ((< l 8)  "\033[38;5;179m+")
          ((< l 9)  "\033[38;5;215m*")  ; 明るい生地
          ((< l 10) "\033[38;5;216m#")
          ((< l 11) "\033[38;5;223m%")  ; グレイズのテカリ
          (else     "\033[38;5;230m@"))) ; ハイライト

  ; --- 3D トーラスの陰影計算（レイキャスト風） ---
  ; カメラから (nx, ny) 方向へ光線を飛ばし、回転したドーナツとの交差を調べる
  (define (clamp v lo hi)
    (cond ((< v lo) lo)
          ((> v hi) hi)
          (else v)))

  ; 点 (px, py, pz) を X軸(A)・Z軸(B) で逆回転してローカル座標での距離関数(SDF)を評価
  (define (torus-sdf px py pz sinA cosA sinB cosB)
    ; Z軸回転 (-B)
    (let ((x1 (+ (* px cosB) (* py sinB)))
          (y1 (- (* py cosB) (* px sinB)))
          (z1 pz))
      ; X軸回転 (-A)
      (let ((rx x1)
            (ry (+ (* y1 cosA) (* z1 sinA)))
            (rz (- (* z1 cosA) (* y1 sinA))))
        ; トーラスの SDF: R(大半径)=1.0, r(管の半径)=0.42
        (let ((q (- (sqrt (+ (* rx rx) (* rz rz))) 1.0)))
          (- (sqrt (+ (* q q) (* ry ry))) 0.42)))))

  ; 光線を少し進めて表面を探す（レイマーチング）
  (define (march x y z dx dy dz dist step sinA cosA sinB cosB)
    (if (= step 0)
        -1.0
        (let ((d (torus-sdf (+ x (* dx dist))
                            (+ y (* dy dist))
                            (+ z (* dz dist))
                            sinA cosA sinB cosB)))
          (if (< d 0.03)
              dist
              (if (> dist 6.0)
                  -1.0
                  (march x y z dx dy dz (+ dist d) (- step 1) sinA cosA sinB cosB))))))

  ; 表面の法線から明るさ (0〜12) を計算
  (define (calc-light px py pz sinA cosA sinB cosB)
    (let ((e 0.02))
      (let ((nx (- (torus-sdf (+ px e) py pz sinA cosA sinB cosB)
                   (torus-sdf (- px e) py pz sinA cosA sinB cosB)))
            (ny (- (torus-sdf px (+ py e) pz sinA cosA sinB cosB)
                   (torus-sdf px (- py e) pz sinA cosA sinB cosB)))
            (nz (- (torus-sdf px py (+ pz e) sinA cosA sinB cosB)
                   (torus-sdf px py (- pz e) sinA cosA sinB cosB))))
        (let ((len (sqrt (+ (* nx nx) (* ny ny) (* nz nz)))))
          ; 光源方向 (0.4, -0.7, -0.6) との内積
          (let ((dot (/ (+ (* nx 0.4) (* ny -0.7) (* nz -0.6)) len)))
            (* (clamp (+ dot 0.1) 0.0 1.0) 12.0))))))

  ; --- 描画 ---
  (define (draw-col x y sinA cosA sinB cosB)
    (if (= x W)
        ""
        (let ((nx (* (- (/ x (/ W 2.0)) 1.0) 1.35))
              (ny (- (/ y (/ H 2.0)) 1.0)))
          (let ((dist (march 0.0 0.0 -3.2 nx ny 1.0 0.0 16 sinA cosA sinB cosB)))
            (let ((ch (if (< dist 0.0)
                          " "
                          (let ((px (* nx dist))
                                (py (* ny dist))
                                (pz (+ -3.2 dist)))
                            (shade (calc-light px py pz sinA cosA sinB cosB))))))
              (string-append ch (draw-col (+ x 1) y sinA cosA sinB cosB)))))))

  (define (draw-rows y sinA cosA sinB cosB)
    (if (= y H)
        ""
        (string-append
          (draw-col 0 y sinA cosA sinB cosB)
          "\n"
          (draw-rows (+ y 1) sinA cosA sinB cosB))))

  ; --- メインループ ---
  (define (loop frame max-frames)
    (if (= frame max-frames)
        (display "\033[0m\n")
        (let ((A (* frame 0.16))
              (B (* frame 0.09)))
          (display (string-append "\033[H\033[J"
                                  (draw-rows 0 (sin A) (cos A) (sin B) (cos B))))
          (sleep 0.05)
          (loop (+ frame 1) max-frames))))

  (loop 0 80))
