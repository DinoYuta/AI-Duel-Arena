import pygame, sys
import pytmx
import pyscroll

# --- Settings ---
FPS = 60

def load_map(filename, screen_size):
    tmx_data = pytmx.load_pygame(filename, pixelalpha=True)

    map_data = pyscroll.data.TiledMapData(tmx_data)
    map_layer = pyscroll.orthographic.BufferedRenderer(map_data, screen_size)

    # kích thước map gốc
    map_pixel_width = tmx_data.width * tmx_data.tilewidth
    map_pixel_height = tmx_data.height * tmx_data.tileheight

    # tính tỉ lệ để fit
    scale_x = screen_size[0] / map_pixel_width
    scale_y = screen_size[1] / map_pixel_height
    map_layer.zoom = min(scale_x, scale_y) * 1.5   # scale map

    group = pyscroll.PyscrollGroup(map_layer=map_layer, default_layer=1)
    return tmx_data, group, map_layer


# --- Nhân vật cơ bản ---
class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((40, 40))
        self.image.fill((0, 0, 255))  # xanh để phân biệt
        self.rect = self.image.get_rect(topleft=(x, y))
        self.x, self.y = x, y
        self.vel_y = 0
        self.on_ground = True

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a]:
            self.x -= 5
        if keys[pygame.K_d]:
            self.x += 5
        if keys[pygame.K_SPACE] and self.on_ground:
            self.vel_y = -15
            self.on_ground = False

        # trọng lực
        self.vel_y += 1
        self.y += self.vel_y
        if self.y >= 400:
            self.y = 400
            self.vel_y = 0
            self.on_ground = True

        self.rect.topleft = (self.x, self.y)


# --- Boss ---
class Boss(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((80, 120))
        self.image.fill((0, 255, 0))  # boss màu xanh lá
        self.rect = self.image.get_rect(bottomleft=(x, y))  # đứng trên mặt đất

    def update(self):
        pass  # sau này thêm AI/skill ở đây


# --- Main game ---
def main():
    pygame.init()

    # lấy độ phân giải màn hình thật
    info = pygame.display.Info()
    WIDTH, HEIGHT = info.current_w, info.current_h

    # mở toàn màn hình
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    clock = pygame.time.Clock()

    # load map.tmx
    tmx_data, group = load_map("map/Tiled/map/Background/Cavemap.tmx", (WIDTH, HEIGHT))

    # kích thước map
    map_pixel_width = tmx_data.width * tmx_data.tilewidth
    map_pixel_height = tmx_data.height * tmx_data.tileheight

    # tạo player
    player = Player(100, 400)
    group.add(player)

    # tạo boss ở cuối map
    boss_x = map_pixel_width - 200
    boss_y = 400
    boss = Boss(boss_x, boss_y)
    group.add(boss)

    camera_locked = False

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False  # bấm ESC để thoát fullscreen

        group.update()

        # camera follow player cho đến khi gặp boss
        if not camera_locked:
            group.center(player.rect.center)

        # nếu player đã chạy tới gần cuối map (boss vùng bên phải) thì khoá camera
        if player.x > boss.rect.x - 400:  # khoảng cách 400px trước boss
            camera_locked = True

        group.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
