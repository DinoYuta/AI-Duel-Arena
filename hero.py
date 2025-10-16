import pygame
import sys
import os

pygame.init()

# Màn hình
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ninja Game - Double Jump & Flip")

# Load ảnh nền
background = pygame.image.load("background.png").convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

# Hàm load ảnh
def load_images(path, scale=(150, 150)):
    frames = []
    if not os.path.exists(path):
        return frames
    for file in sorted(os.listdir(path)):
        if file.endswith(".png"):
            img = pygame.image.load(os.path.join(path, file)).convert_alpha()
            img = pygame.transform.scale(img, scale)
            frames.append(img)
    return frames

# Load animation frames
idle_frames = load_images("images/hero/idle")
walk_frames = load_images("images/hero/walk")
run_frames = load_images("images/hero/run")
jump_frames = load_images("images/hero/jump")
flip_frames = load_images("images/hero/flip")   # <-- lộn trên không
attack_frames = load_images("images/hero/attack")
dead_frames = load_images("images/hero/dead")


# Lớp projectile
class Projectile:
    def __init__(self, x, y, direction):
        self.x = x
        self.y = y
        self.speed = 10 * direction
        #self.img = projectile_img
        self.active = True

    def update(self):
        self.x += self.speed
        if self.x < 0 or self.x > WIDTH:
            self.active = False

    def draw(self, surface):
        surface.blit(self.img, (self.x, self.y))

# Lớp nhân vật
class Character(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.x = x
        self.y = y
        self.vel_y = 0
        self.on_ground = True
        self.jump_count = 0     
        self.state = "idle"
        self.frame_index = 0
        self.frame_timer = 0
        self.direction = 1
        self.projectiles = []
        self.hp = 3
        self.attack_cooldown = 500  
        self._last_attack = 0
        self.dead = False
        self.dead_done = False



        self.image = idle_frames[0] if idle_frames else pygame.Surface((100, 100))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def update(self, keys=None):
        # Hero Dead
        if self.dead:
            self.frame_timer += 1
            if self.frame_timer >= 8:
                self.frame_timer = 0
                self.frame_index += 1
            if self.state == "dead" and dead_frames:
                frame = dead_frames[min(self.frame_index, len(dead_frames)-1)]
                if self.frame_index >= len(dead_frames) - 1:
                    self.dead_done = True
            else:
                frame = dead_frames[0] if dead_frames else pygame.Surface((100, 100))

            # lật ảnh 
            if self.direction == -1:
                frame = pygame.transform.flip(frame, True, False)

            self.image = frame
            self.rect.midbottom = (self.x, self.y)
            return   

        # Di chuyển trái/phải
        speed = 3
        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            speed = 5
            if keys[pygame.K_LEFT] or keys[pygame.K_RIGHT]:
                self.state = "run"
        if keys[pygame.K_LEFT]:
            self.x -= speed
            self.direction = -1
            if self.on_ground:
                if speed > 4:
                    self.state = "run"
                else:
                    self.state = "walk"
        elif keys[pygame.K_RIGHT]:
            self.x += speed
            self.direction = 1
            if self.on_ground:
                if speed > 4:
                    self.state = "run"
                else:
                    self.state = "walk"
        else:
            if self.on_ground and self.state not in ["attack"]:
                self.state = "idle"

        # Trọng lực
        self.vel_y += 1
        self.y += self.vel_y
        GROUND_Y = 650
        if self.y >= GROUND_Y:  
            self.y = GROUND_Y
            self.vel_y = 0
            self.on_ground = True
            self.jump_count = 0
            if self.state in ["jump", "flip"]:
                self.state = "idle"

        # Cập nhật frame
        self.frame_timer += 1
        if self.frame_timer >= 8:
            self.frame_timer = 0
            self.frame_index += 1

        # chọn frame theo state
        if self.state == "idle" and idle_frames:
            frame = idle_frames[self.frame_index % len(idle_frames)]
        elif self.state == "walk" and walk_frames:
            frame = walk_frames[self.frame_index % len(walk_frames)]
        elif self.state == "run" and run_frames:
            frame = run_frames[self.frame_index % len(run_frames)]
        elif self.state == "jump" and jump_frames:
            frame = jump_frames[self.frame_index % len(jump_frames)]
        elif self.state == "flip" and flip_frames:
            frame = flip_frames[self.frame_index % len(flip_frames)]
        elif self.state == "attack" and attack_frames:
            frame = attack_frames[self.frame_index % len(attack_frames)]
            if self.frame_index >= len(attack_frames):
                self.state = "idle"
                self.frame_index = 0
        elif self.state == "dead" and dead_frames:
            frame = dead_frames[self.frame_index % len(dead_frames)]
            if self.frame_index >= len(dead_frames) - 1:
                self.dead_done = True  
        else:
            frame = idle_frames[0] if idle_frames else pygame.Surface((100, 100))

        # lật ảnh nếu quay trái
        if self.direction == -1:
            frame = pygame.transform.flip(frame, True, False)

        # cập nhật cho group.draw()
        self.image = frame
        self.rect.midbottom = (self.x, self.y)

        # Update projectile
        for p in self.projectiles:
            p.update()
        self.projectiles = [p for p in self.projectiles if p.active]

    def jump(self):
        if self.jump_count < 2:  
            self.vel_y = -20
            self.on_ground = False
            self.jump_count += 1
            if self.jump_count == 1:
                self.state = "jump"
            elif self.jump_count == 2:
                self.state = "flip"  
            self.frame_index = 0

    def attack(self):
        now = pygame.time.get_ticks()

        if self.state == "attack":
            return
        if (now - self._last_attack) < self.attack_cooldown:
            return

        self.state = "attack"
        self.frame_index = 0
        self._last_attack = now
        self.hit_done = False   

    def die(self):
        if not self.dead:
            self.state = "dead"
            self.frame_index = 0
            self.frame_timer = 0
            self.dead = True


    def draw_effect(self, surface):
        for p in self.projectiles:
            p.draw(surface)


