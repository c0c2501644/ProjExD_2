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
    if obj_rct.left < 0 or WIDTH < obj_rct.right: 
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom: 
        tate = False
    return yoko, tate

def game_over(screen):
    """
    追加機能1
    """
    bg_img = pg.Surface((WIDTH, HEIGHT))
    bg_img.set_alpha(230) 
    bg_img.fill((0, 0, 0))
    screen.blit(bg_img, [0, 0])

    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect()
    txt_rct.center = WIDTH // 2, HEIGHT // 2

    cry_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    cry_rct1 = cry_img.get_rect()
    cry_rct1.center = WIDTH // 2 - 200, HEIGHT // 2 
    cry_rct2 = cry_img.get_rect()
    cry_rct2.center = WIDTH // 2 + 200, HEIGHT // 2 

    screen.blit(txt, txt_rct)
    screen.blit(cry_img, cry_rct1)
    screen.blit(cry_img, cry_rct2)

    pg.display.update() 
    time.sleep(5) 

def init_bb_imgs():
    """
    追加機能2
    サイズが異なる爆弾の画像リストと、加速度リストを返す関数（追加機能2）
    戻り値：(爆弾画像のリスト, 加速度のリスト)
    """
    bb_imgs = []
    bb_accs = [a for a in range(1, 11)] 
    for r in range(1, 11): 
        bb_img = pg.Surface((20 * r, 20 * r))
        bb_img.set_colorkey((0, 0, 0))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_imgs.append(bb_img)
    return bb_imgs, bb_accs
def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    追加機能3
    """
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_img_f = pg.transform.flip(kk_img, True, False) 

    kk_dict = {
        (0, 0): kk_img,
        (-5, 0): kk_img, 
        (-5, -5): pg.transform.rotozoom(kk_img, -45, 1.0), 
        (-5, +5): pg.transform.rotozoom(kk_img, 45, 1.0), 
        (+5, 0): kk_img_f, 
        (+5, -5): pg.transform.rotozoom(kk_img_f, 45, 1.0), 
        (+5, +5): pg.transform.rotozoom(kk_img_f, -45, 1.0),  
        (0, -5): pg.transform.rotozoom(kk_img_f, 90, 1.0), 
        (0, +5): pg.transform.rotozoom(kk_img_f, -90, 1.0), 
    }
    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    #追加機能2
    bb_imgs, bb_accs = init_bb_imgs()
    bb_rct = bb_imgs[0].get_rect() 
    bb_rct.center = random.randint(50, WIDTH-50), random.randint(50, HEIGHT-50)
    vx = +5
    vy = +5
    #追加機能5
    bb_rct2 = bb_imgs[0].get_rect() 
    bb_rct2.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
    vx2 = -5
    vy2 = +5

    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
            
        #追加機能1
        if kk_rct.colliderect(bb_rct) or  kk_rct.colliderect(bb_rct2):
            game_over(screen)
            return
            
        screen.blit(bg_img, [0, 0]) 
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for k, mv in DELTA.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        kk_img = kk_imgs[tuple(sum_mv)]
        
        kk_rct.move_ip(sum_mv)  
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])     
        screen.blit(kk_img, kk_rct)
        bb_img = bb_imgs[min(tmr//500, 9)]
        #追加機能2
        avx = vx * bb_accs[min(tmr//500, 9)]
        avy = vy * bb_accs[min(tmr//500, 9)]
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        bb_rct.move_ip(avx, avy) 
        yoko, tate = check_bound(bb_rct)
        if not yoko: 
            vx *= -1 
        if not tate:
            vy *= -1 
        screen.blit(bb_img, bb_rct)
        
        #追加機能5
        avx2 = vx2 * bb_accs[min(tmr//500, 9)]
        avy2 = vy2 * bb_accs[min(tmr//500, 9)]
        bb_rct2.width = bb_img.get_rect().width
        bb_rct2.height = bb_img.get_rect().height
        bb_rct2.move_ip(avx2, avy2) 
        yoko2, tate2 = check_bound(bb_rct2)
        if not yoko2: 
            vx2 *= -1 
        if not tate2:
            vy2 *= -1 
        screen.blit(bb_img, bb_rct2)
        
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()