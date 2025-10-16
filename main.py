import pygame, sys
from loadmap import load_map
from hero import Character as Hero
from boss import Boss

def main():
    pygame.init()
    info = pygame.display.Info()
    WIDTH, HEIGHT = info.current_w, info.current_h
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    clock = pygame.time.Clock()

    pygame.mixer.init()
    pygame.mixer.music.load("music/mortal-gaming-144000.mp3")
    pygame.mixer.music.play(-1)
    pygame.mixer.music.set_volume(0.5)

    heart_img = pygame.image.load("images/heart.png").convert_alpha()
    heart_img = pygame.transform.scale(heart_img, (32, 32))  

    you_win_img = pygame.image.load("images/YouWin-removebg-preview.png").convert_alpha()
    game_over_img = pygame.image.load("images/GameOver-removebg-preview.png").convert_alpha()
    you_win_img = pygame.transform.scale(you_win_img, (WIDTH, HEIGHT))
    game_over_img = pygame.transform.scale(game_over_img, (WIDTH, HEIGHT))



    # load map
    tmx_data, group, map_layer = load_map("map/Tiled/map/Background/Cavemap.tmx", (WIDTH, HEIGHT))

    GROUND_Y = 450  

    hero = Hero(100, GROUND_Y)
    boss_x = tmx_data.width * tmx_data.tilewidth - 300
    boss_y = GROUND_Y - 100  
    boss = Boss(boss_x, boss_y)

    boss.group = group

    current_zoom = 1.0
    camera_locked = False
    boss_active = False
    lock_position = None

    running = True
    while running:
        keys = pygame.key.get_pressed()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE:
                    hero.jump()
                if event.key == pygame.K_a:
                    hero.attack()

        # update
        hero.update(keys)

        if not boss_active and hero.x >= boss.x - 400:
            boss_active = True
            camera_locked = True

            # Vùng arena cố định 800px (ví dụ) quanh Boss
            arena_left = boss.x - 400
            arena_right = boss.x + 400
            arena_center_x = (arena_left + arena_right) // 2
            arena_center_y = boss.y   
            lock_position = (arena_center_x, arena_center_y)


        # update boss (chỉ khi active)
        if boss_active:
            boss.update_ai(hero)
        
        # Nếu boss đã kích hoạt → khóa hero trong arena (theo map gốc, không theo zoom)
        if boss_active:
            arena_left = boss.x - 1200
            arena_right = boss.x + 300
            if hero.x < arena_left:
                hero.x = arena_left
            elif hero.x > arena_right:
                hero.x = arena_right
            hero.rect.midbottom = (hero.x, hero.y)

        # Hero trúng skill của Boss 
        if boss_active:
             boss.check_hit(hero)

        # Boss trúng skill của Hero
        if hero.state == "attack" and not hero.hit_done:
            if 2 <= hero.frame_index <= 4:  
                # hitbox kiếm
                if hero.direction == 1:
                    sword_rect = pygame.Rect(hero.rect.right, hero.rect.top+20, 40, hero.rect.height-40)
                else:
                    sword_rect = pygame.Rect(hero.rect.left-40, hero.rect.top+20, 40, hero.rect.height-40)

                if sword_rect.colliderect(boss.rect):
                    boss.hp -= 1
                    hero.hit_done = True  


        group.update()

        if not camera_locked:
            # Camera bình thường: bám theo hero
            group.center((hero.x, hero.y))
        else:
            current_center = group.view.center
            cam_x = current_center[0] * 0.9 + lock_position[0] * 0.1
            cam_y = current_center[1] * 0.9 + lock_position[1] * 0.1
            group.center((cam_x, cam_y))

        # vẽ
        group.draw(screen)
        hero.draw_effect(screen)
        if boss_active:
            boss.draw_effect(screen)
        screen.blit(hero.image, hero.rect)
        if boss_active:
            if getattr(boss, "visible", True):  # chỉ vẽ boss nếu còn hiện
                screen.blit(boss.image, boss.rect)

        for i in range(hero.hp):
            screen.blit(heart_img, (50 + i*40, 50)) 

        # Ending
        # Kiểm tra Hero chết
        if hero.hp <= 0 and not hero.dead:
            hero.die()

        # Nếu Hero đã chết và animation dead chạy xong -> hiện Game Over
        if hero.dead and hero.dead_done:
            screen.blit(game_over_img, (
                (WIDTH - game_over_img.get_width()) // 2,
                (HEIGHT - game_over_img.get_height()) // 2
            ))
            pygame.display.flip()
            pygame.time.delay(3000)
            running = False


        if boss.hp <= 0:
            screen.blit(you_win_img, (
                (WIDTH - you_win_img.get_width()) // 2,
                (HEIGHT - you_win_img.get_height()) // 2
            ))
            pygame.display.flip()
            pygame.time.delay(3000)  
            running = False

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
