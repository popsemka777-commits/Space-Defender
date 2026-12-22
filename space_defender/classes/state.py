import pygame
import random
import json

from .game_objects import Player, Bullet, Enemy, Explosion, PowerUp

class GameState:
    def __init__(self, w, h, difficulty):
        self.w, self.h = w, h
        self.difficulty = difficulty
        self.player = Player(w, h)
        self.player_bullets = []
        self.enemy_bullets = []
        self.enemies = []
        self.explosions = []
        self.powerups = []
        self.score = 0
        self.time = 0
        # сложность
        self.spawn_delay = {"easy": 80, "normal": 50, "hard": 30}[difficulty]
        self.bullet_mult = {"easy": 1, "normal": 1, "hard": 2}[difficulty]
        self.power = 1             # множитель урона
        self.power_time = 0
        self.font = pygame.font.SysFont(None, 30)
        self.big_font = pygame.font.SysFont(None, 60)

    # логика
    def handle_event(self, event):
        # выстрел мышью
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.player.can_shoot():
                for dx in (-10, 10):
                    self.player_bullets.append(
                        Bullet(self.player.rect.centerx + dx, self.player.rect.top))

    def update(self, keys):
        self.time += 1
        self.player.move(keys)
        self.player.update()

        # выстрел пробелом
        if keys[pygame.K_SPACE] and self.player.can_shoot():
            count = 1 + (1 if self.power > 1 else 0)
            offsets = [0] if count == 1 else (-10, 10)
            for dx in offsets:
                self.player_bullets.append(
                    Bullet(self.player.rect.centerx + dx, self.player.rect.top))

        # спавн врагов
        if self.time % self.spawn_delay == 0:
            e = Enemy(self.w)
            e.shoot_chance *= self.bullet_mult
            self.enemies.append(e)

        # спавн улучшений
        if self.time % 600 == 0:
            self.powerups.append(PowerUp(self.w))

        # пули
        for b in self.player_bullets:
            b.update()
        for b in self.enemy_bullets:
            b.update()
        self.player_bullets = [b for b in self.player_bullets if not b.off_screen(self.h)]
        self.enemy_bullets = [b for b in self.enemy_bullets if not b.off_screen(self.h)]

        # враги
        for e in self.enemies:
            e.update(self.enemy_bullets, self.w, self.h)
        self.enemies = [e for e in self.enemies if e.rect.top < self.h + 40]

        # попадания в врагов
        for b in self.player_bullets:
            for e in self.enemies:
                if b.rect.colliderect(e.rect):
                    e.hp -= self.power
                    b.rect.y = -100
                    if not e.alive():
                        self.score += e.points
                        self.explosions.append(Explosion(e.rect.center))
        self.enemies = [e for e in self.enemies if e.alive()]

        # урон игроку
        for b in self.enemy_bullets:
            if b.rect.colliderect(self.player.rect):
                self.player.hp -= 10
                b.rect.y = self.h + 100
        for e in self.enemies:
            if e.rect.colliderect(self.player.rect):
                self.player.hp -= 30
                self.explosions.append(Explosion(e.rect.center))
                e.hp = 0
        self.enemies = [e for e in self.enemies if e.alive()]

        # улучшения
        for p in self.powerups:
            p.update()
            if p.rect.colliderect(self.player.rect):
                if p.kind == "heal":
                    self.player.hp = min(self.player.max_hp, self.player.hp + 30)
                else:
                    self.power = 2
                    self.power_time = 300
                p.rect.y = self.h + 100
        self.powerups = [p for p in self.powerups if p.rect.top < self.h + 40]

        if self.power_time > 0:
            self.power_time -= 1
        else:
            self.power = 1

        # взрывы
        for ex in self.explosions:
            ex.update()
        self.explosions = [ex for ex in self.explosions if not ex.done]

        # смерть
        return self.player.hp <= 0

    def save_record(self):
        try:
            with open("records.json", encoding="utf-8") as f:
                records = json.load(f)
        except FileNotFoundError:
            records = []
        records.append({"score": self.score, "difficulty": self.difficulty})
        records.sort(key=lambda r: -r["score"])
        with open("records.json", "w", encoding="utf-8") as f:
            json.dump(records[:10], f)

    # отрисовка
    def draw(self, surface):
        surface.fill((10, 10, 30))
        for ex in self.explosions:
            ex.draw(surface)
        for b in self.player_bullets + self.enemy_bullets:
            surface.blit(b.image, b.rect)
        for e in self.enemies:
            surface.blit(e.image, e.rect)
        for p in self.powerups:
            surface.blit(p.image, p.rect)
        surface.blit(self.player.image, self.player.rect)

        pygame.draw.rect(surface, (60, 0, 0), (20, 20, 204, 18))
        pygame.draw.rect(surface, (0, 200, 0),
                         (20, 20, 202 * self.player.hp // self.player.max_hp, 16))
        score_text = self.font.render(f"Счёт: {self.score}", True, (255, 255, 255))
        surface.blit(score_text, (self.w - 160, 20))
        if self.power > 1:
            surface.blit(self.font.render("УЛУЧШЕНИЕ!", True, (255, 160, 0)), (20, 50))