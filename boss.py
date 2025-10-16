import pygame
import sys
import os

pygame.init()

# Màn hình
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Game - Hero Jump & Skill Projectile")

WHITE = (255, 255, 255)

# Hàm load ảnh
def load_images(path, scale=(100, 100)):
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
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
idle_frames = load_images(os.path.join(BASE_DIR, "images/boss/idle"), scale=(300, 200))
walk_frames = load_images(os.path.join(BASE_DIR,"images/boss/walk") , scale=(300, 200))
skill1_frames = load_images(os.path.join(BASE_DIR,"images/boss/skill1"), scale=(300, 200))
skill2_frames = load_images(os.path.join(BASE_DIR,"images/boss/skill2"), scale=(300, 200))
# skill3_frames = load_images(os.path.join(BASE_DIR,"images/boss/skill3"), scale=(300, 200)) 


# Load ảnh Skill1Effect (skill bay ra)
skill1_effect_img = pygame.image.load("images/boss/effect.png").convert_alpha()
skill1_effect_img = pygame.transform.scale(skill1_effect_img, (150, 150))
# Load ảnh Skill2Effect (skill từ dưới đất trồi lên)
skill2_effect_img = pygame.image.load("images/boss/skill2_effect.png").convert_alpha()
skill2_effect_img = pygame.transform.scale(skill2_effect_img, (100, 300))
# Load ảnh Skill3Effect (skill bay ra)
# skill3_effect_img = pygame.image.load("images/boss/skill3_effect.png").convert_alpha()
# skill3_effect_img = pygame.transform.scale(skill1_effect_img, (300, 200))

# Lớp Skill1Effect
# ---------- Skill1Effect as Sprite (world-aware) ----------
class Skill1Effect(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__()
        self.image = skill1_effect_img
        if direction == -1:
            self.image = pygame.transform.flip(self.image, True, False)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.speed = 7 * direction
        self.active = True   # <-- thêm cờ active

    def update(self):
        self.rect.x += self.speed
        if self.rect.right < -2000 or self.rect.left > 20000:
            self.active = False
            self.kill()

    def draw(self, surface):
        surface.blit(self.image, self.rect)


class Skill2Effect:
    def __init__(self, x, ground_y=450, max_rise=300):
        self.x = x
        self.base_y = ground_y
        self.img = skill2_effect_img
        self.active = True
        self.hit_done = False

        self.state = "rising"
        self.height = 0
        self.rise_speed = 10
        self.fall_speed = 6
        self.max_rise = max_rise

    def update(self):
        if self.state == "rising":
            self.height += self.rise_speed
            if self.height >= self.max_rise:
                self.height = self.max_rise
                self.state = "waiting"
                self.timer = 30
        elif self.state == "waiting":
            self.timer -= 1
            if self.timer <= 0:
                self.state = "falling"
        elif self.state == "falling":
            self.height -= self.fall_speed
            if self.height <= 0:
                self.active = False

    def draw(self, surface):
        if self.height > 0:
            img_h = self.img.get_height()
            visible_rect = pygame.Rect(
                0, img_h - self.height,   
                self.img.get_width(), self.height
            )
            surface.blit(
                self.img,
                (self.x, self.base_y - self.height),  
                visible_rect
            )








# class Skill3Effect:
#     def __init__(self, x, y, direction):
#         self.x = x
#         self.y = y
#         self.speed = 15 * direction  # tốc độ bay
#         self.img = skill3_effect_img
#         self.active = True

#     def update(self):
#         self.x += self.speed
#         if self.x < -self.img.get_width() or self.x > WIDTH + self.img.get_width():
#             self.active = False

#     def draw(self, surface):
#         surface.blit(self.img, (self.x, self.y))




# Lớp nhân vật
class Character(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.x = x
        self.y = y
        self.vel_y = 0
        self.on_ground = True
        self.state = "idle"
        self.frame_index = 0
        self.frame_timer = 0
        self.direction = 1  
        self.hp = 10 

        self.skill1_active = False
        self.skill1_effect = []
        self.skill1_spawned = False
        self.skill2_active = False 
        self.skill2_effects = []
        self.skill2_spawned = False
        self.skill3_active = False 
        self.skill3_effects = []
        self.skill3_spawned = False

        # image & rect để group.draw() hoạt động
        self.image = idle_frames[0] if idle_frames else pygame.Surface((100, 100))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))



    def update(self, keys=None):
        if keys is None:
            keys = []
        # Trọng lực
        self.vel_y += 1
        self.y += self.vel_y
        GROUND_Y = 450
        if self.y >= GROUND_Y:  # mặt đất
            self.y = GROUND_Y
            self.vel_y = 0
            self.on_ground = True

        # Cập nhật frame animation
        self.frame_timer += 1
        if self.frame_timer >= 20:
            self.frame_timer = 0
            self.frame_index += 1

        if self.state == "skill1":
            # Spawn effect trễ ở frame 3
            if self.frame_index == 3 and not self.skill1_spawned:
                proj_x = self.x + (80 if self.direction == 1 else -20)
                proj_y = self.y + 50
                eff = Skill1Effect(proj_x, proj_y, self.direction)

                if hasattr(self, "group") and self.group is not None:
                    self.skill1_effect.append(eff)   
                else:
                    self.skill1_effect.append(eff)

                self.skill1_spawned = True

            if self.frame_index >= len(skill1_frames):
                self.state = "idle"
                self.skill1_active = False
                self.skill1_spawned = False
                self.frame_index = 0

                if isinstance(self, Boss):  
                    now = pygame.time.get_ticks()
                    self._last_skill1 = now
                    self.global_cd = now + 1500   


        if self.state == "skill2":
            if self.frame_index == 4 and not self.skill2_spawned:
                effect_x = self.skill2_target_x   
                effect_y = 650 
                self.skill2_effects.append(Skill2Effect(effect_x, effect_y))
                self.skill2_spawned = True

            if self.frame_index >= len(skill2_frames):
                self.skill2_active = False
                self.skill2_spawned = False

                self.frame_index = 4 if len(skill2_frames) > 4 else len(skill2_frames) - 1
                self.state = "skill2_cooldown"

                if isinstance(self, Boss):
                    now = pygame.time.get_ticks()
                    self._last_skill2 = now
                    self.global_cd = now + 3000   


            elif not skill2_frames:
                self.state = "idle"
                self.skill2_active = False
        
        # if self.state == "skill3":
        #     # Frame 1-2: thủ thế (boss vẫn hiện)
        #     if self.frame_index == 2 and self.skill3_effect is None:
        #         # Boss biến mất
        #         # Tạo skill3_effect bay ra
        #         proj_x = self.x
        #         proj_y = self.y
        #         self.skill3_effect = Skill3Effect(proj_x, proj_y, self.direction)

        #     # Nếu effect đã hết -> boss xuất hiện ở chỗ cuối effect
        #     if self.skill3_effect and not self.skill3_effect.active:
        #         self.x = self.skill3_effect.x
        #         self.y = self.skill3_effect.y
        #         self.state = "idle"
        #         self.skill3_active = False
        #         self.skill3_effect = None

        if self.state == "idle" and idle_frames:
            frame = idle_frames[self.frame_index % len(idle_frames)]
        elif self.state == "walk" and walk_frames:
            frame = walk_frames[self.frame_index % len(walk_frames)]
        elif self.state == "skill1" and skill1_frames:
            frame = skill1_frames[self.frame_index % len(skill1_frames)]
        elif self.state == "skill2" and skill2_frames:
            frame = skill2_frames[self.frame_index % len(skill2_frames)]
        elif self.state == "skill2_cooldown" and skill2_frames:
            frame = skill2_frames[3]
        # elif self.state == "skill3":
        # # Nếu đang skill3 mà effect chưa tạo -> thủ thế
        #     if self.skill3_effect is None and idle_frames:
        #         frame = idle_frames[self.frame_index % len(idle_frames)]
        #     # Nếu effect đã tạo -> boss biến mất -> không vẽ frame
        #     else:
        #         frame = None
        else:
            frame = idle_frames[0] if idle_frames else pygame.Surface((100, 100))

        if self.direction == -1:
            frame = pygame.transform.flip(frame, True, False)

        self.image = frame
        self.rect.midbottom = (self.x, self.y + 220)
          
        # Update Skill1Effect 
        for p in self.skill1_effect:
            p.update()
        self.skill1_effect = [p for p in self.skill1_effect if p.active]
        # Update Skill2Effect 
        for e in self.skill2_effects:
            e.update()
        self.skill2_effects = [e for e in self.skill2_effects if e.active]
        # nếu skill3 effect đang bay mà state không còn là skill3 nữa, giữ nó cập nhật
        # if self.skill3_effect and self.state != "skill3":
        #     self.skill3_effect.update()
        #     if not self.skill3_effect.active:
        #         self.skill3_effect = None

    def skill1(self):
        if not self.skill1_active:
            self.state = "skill1"
            self.frame_index = 0
            self.skill1_active = True
            self.skill1_spawned = False
    def skill2(self, hero=None):
        if not self.skill2_active:
            self.state = "skill2"
            self.frame_index = 0
            self.skill2_active = True
            self.skill2_spawned = False
            if hero is not None:
                self.skill2_target_x = hero.x

    # def skill3(self):
    #     if not self.skill3_active:
    #         self.state = "skill3"
    #         self.frame_index = 0
    #         self.skill3_active = True
    #         self.skill3_effect = None


    def draw_effect(self, surface):
        # Vẽ Skill1Effect
        for p in self.skill1_effect:
            p.draw(surface)
        # Vẽ Skill2Effect
        for e in self.skill2_effects:
            e.draw(surface)
        # Vẽ Skill3Effect
        # if self.skill3_effect:
        #     self.skill3_effect.draw(surface)


class Boss(Character):
    def __init__(self, x, y):
        super().__init__(x, y)

        self.aggro_range = 700
        self.skill1_range = 250
        self.skill2_range = 450

        self.skill1_cd = 2500   
        self.skill2_cd = 4000

        self._last_skill1 = -10000
        self._last_skill2 = -10000

        self._skill1_in_progress = False
        self.global_cd = 0
        self.locked_until = 0
        self.last_used_skill = None


    # helper:
    def action_available(self, action, now):
        if now < self.global_cd:
            return False
        """Trả True nếu action có thể dùng (không đang active và đã hết cooldown)."""
        if action == "skill1":
            return (not self._skill1_in_progress) and ((now - self._last_skill1) >= self.skill1_cd)
        if action == "skill2":
            return (not self.skill2_active) and ((now - self._last_skill2) >= self.skill2_cd)
        return True

    def eval_with_dist(self, dist, action):
        if action == "skill1":
            return 100 if dist <= self.skill1_range else 0
        elif action == "skill2":
            return 100 if dist > self.skill1_range else 0
        else:
            return 0

    def minimax(self, hero, depth, is_maximizing, now):
        """
        Minimax đơn giản depth=2 (Boss -> Hero).
        - Boss chọn action, Hero giả lập phản ứng {dodge, approach, stay}.
        - Hero chọn phản ứng để MINIMIZE hiệu quả của Boss.
        """
        dist = abs(hero.x - self.x)

        if depth <= 0:
            return self.eval_with_dist(dist, "idle"), None

        if is_maximizing:
            best_score = -1e9
            best_action = None

            for action in ["skill1", "skill2", "idle"]:
                if not self.action_available(action, now):
                    continue
                score_check = self.eval_with_dist(dist, action)
                if score_check <= 0:
                    continue

                # Giả lập các phản ứng của Hero (Hero sẽ chọn phản ứng làm giảm score Boss nhất)
                # phản ứng -> mô phỏng ảnh hưởng lên khoảng cách
                reactions = {
                    "dodge": dist + 150,               # né lùi ra xa
                    "approach": max(0, dist - 120),    # tiến lại gần (ví dụ hero không né)
                    "stay": dist
                }

                worst_for_boss = 1e9
                for sim_dist in reactions.values():
                    score_leaf = self.eval_with_dist(sim_dist, action)
                    if score_leaf < worst_for_boss:
                        worst_for_boss = score_leaf

                if worst_for_boss > best_score:
                    best_score = worst_for_boss
                    best_action = action

            if best_action is None:
                return -1e9, "idle"
            return best_score, best_action

        else:
            return self.eval_with_dist(dist, "idle"), None

    def minimax_ab(self, hero, depth, alpha, beta, is_maximizing, now):
        dist = abs(hero.x - self.x)

        if depth <= 0:
            return self.eval_with_dist(dist, "idle"), None

        if is_maximizing:  
            best_score = -1e9
            best_action = None

            for action in ["skill1", "skill2", "idle"]:
                if not self.action_available(action, now):
                    continue
                score_check = self.eval_with_dist(dist, action)
                if score_check <= 0:
                    continue   

                reactions = {
                    "dodge": dist + 150,
                    "approach": max(0, dist - 120),
                    "stay": dist
                }

                worst_for_boss = 1e9
                for sim_dist in reactions.values():
                    score_leaf = self.eval_with_dist(sim_dist, action)
                    worst_for_boss = min(worst_for_boss, score_leaf)

                if worst_for_boss > best_score:
                    best_score = worst_for_boss
                    best_action = action

                alpha = max(alpha, best_score)
                if beta <= alpha:  
                    break

            return best_score, best_action

        else:  
            score = self.eval_with_dist(dist, "idle")
            return score, None


    def update_ai(self, hero):
        now = pygame.time.get_ticks()
        
        # Reset skill2 sau cooldown
        if self.state == "skill2_cooldown":
            if now - self._last_skill2 >= self.skill2_cd:
                self.skill2_active = False
                self.state = "idle"


        dist = hero.x - self.x
        absd = abs(dist)

        # hướng mặt về hero
        self.direction = 1 if dist >= 0 else -1

        # --- Chọn action bằng minimax depth=2 ---
        #_, action = self.minimax(hero, depth=2, is_maximizing=True, now=now)
        # Dùng minimax có cắt tỉa
        _, action = self.minimax_ab(hero, depth=2, alpha=-1e9, beta=1e9, is_maximizing=True, now=now)

        # Thực hiện action nếu khả dụng
        if action == "skill1" and self.action_available("skill1", now):
            self.skill1()
            self._skill1_in_progress = True

        elif action == "skill2" and self.action_available("skill2", now):
            self.skill2(hero)

        if self.state not in ["skill1", "skill2"]:
            self.state = "idle"

        super().update([])

        if self._skill1_in_progress and not self.skill1_active:
            self._last_skill1 = now
            self._skill1_in_progress = False

    def check_hit(self, hero):
        # Skill1 (sprite-list)
        for eff in list(self.skill1_effect):
            if hasattr(eff, "rect") and eff.active:
                if hero.rect.colliderect(eff.rect):
                    hero.hp -= 1
                    eff.active = False
                    try:
                        eff.kill()
                    except:
                        pass
                    try:
                        self.skill1_effect.remove(eff)
                    except ValueError:
                        pass

        # Skill2 (column effects) — check rectangle area
        for e in self.skill2_effects:
            if e.active and not e.hit_done:
                eff_rect = pygame.Rect(e.x, e.base_y - e.height, e.img.get_width(), e.height)
                if hero.rect.colliderect(eff_rect):
                    hero.hp -= 1
                    e.hit_done = True












