import os
import sys
import time
import random
import pygame as pg

WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))

DELTA = {
    pg.K_UP:    (0, -5),
    pg.K_DOWN:  (0, +5),
    pg.K_LEFT:  (-5, 0),
    pg.K_RIGHT: (+5, 0),
}

def check_bound(obj_rct):
    """
    引数：こうかとんRectかばくだんRect
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue,画面外ならFalse
    """
    yoko = True
    tate = True
    if obj_rct.left < 0 or WIDTH < obj_rct.right: # 横方向判定
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom: # 縦方向判定
        tate = False
    return yoko, tate

def game_over(screen):
    """
    【追加機能1】ゲームオーバー時に、半透明の黒い画面と文字、泣くこうかとんを表示する関数
    """
    bg_img = pg.Surface((WIDTH, HEIGHT))
    bg_img.set_alpha(150) # 透明度（0〜255）
    bg_img.fill((0, 0, 0))
    screen.blit(bg_img, [0, 0])

    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect()
    txt_rct.center = WIDTH // 2, HEIGHT // 2

    cry_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    cry_rct1 = cry_img.get_rect()
    cry_rct1.center = WIDTH // 2 - 200, HEIGHT // 2 # 文字の左
    cry_rct2 = cry_img.get_rect()
    cry_rct2.center = WIDTH // 2 + 200, HEIGHT // 2 # 文字の右

    screen.blit(txt, txt_rct)
    screen.blit(cry_img, cry_rct1)
    screen.blit(cry_img, cry_rct2)

    pg.display.update() # 画面を更新
    time.sleep(5) # 5秒間ストップさせる

def init_bb_imgs():
    """
    【追加機能2】サイズの異なる爆弾のリストと、加速度のリストを返す関数
    """
    bb_imgs = []
    bb_accs = [a for a in range(1, 11)] # 加速度リスト [1, 2, ..., 10]
    for r in range(1, 11): # 拡大率1〜10
        bb_img = pg.Surface((20 * r, 20 * r))
        bb_img.set_colorkey((0, 0, 0))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_imgs.append(bb_img)
    return bb_imgs, bb_accs


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    
    # こうかとんの初期設定（画像切り替えなし）
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 【追加機能2】爆弾リストと加速度リストを取得して初期設定
    bb_imgs, bb_accs = init_bb_imgs()
    bb_rct = bb_imgs[0].get_rect() # 最初のサイズ
    bb_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
    vx = +5
    vy = +5

    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
            
        # 【追加機能1】衝突判定とゲームオーバー処理
        if kk_rct.colliderect(bb_rct):
            game_over(screen)
            return
            
        screen.blit(bg_img, [0, 0]) 

        # DELTA辞書を使ったこうかとんの移動処理
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for k, mv in DELTA.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        
        # 移動と画面外判定（先に移動させ、はみ出たら戻す）
        kk_rct.move_ip(sum_mv)  
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1]) 
            
        screen.blit(kk_img, kk_rct)

        # 【追加機能2】時間経過に応じた爆弾の拡大と加速
        idx = min(tmr // 500, 9) # 500フレームごとに段階を上げる（最大9）
        bb_img = bb_imgs[idx]
        bb_rct.width, bb_rct.height = bb_img.get_width(), bb_img.get_height() # Rectサイズ更新
        
        avx = vx * bb_accs[idx] # 加速度を掛けた速度
        avy = vy * bb_accs[idx]

        # 爆弾の移動と画面外判定
        bb_rct.move_ip(avx, avy) 
        yoko, tate = check_bound(bb_rct)
        if not yoko: 
            vx *= -1 
        if not tate:
            vy *= -1 
            
        screen.blit(bb_img, bb_rct)
        
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()