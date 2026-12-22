import pygame
import random

class Player:
    def __init__(self, w, h):
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, (0, 200, 255),
                            [(20, 0), (0, 40), (40, 40)])
        self.rect = self.image.get_rect(midbottom=(w // 2, h - 20))
        self.speed = 6
        self.hp = 100
        self.max_hp = 100
        self.w, self.h = w, h
        self.cooldown = 0

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.rect.y += self.speed
        self.rect.clamp_ip(0, 0, self.w, self.h)

    def can_shoot(self):
        if self.cooldown <= 0:
            self.cooldown = 15
            return True
        return False

    def update(self):
        if self.cooldown > 0:
            self.cooldown -= 1

class Bullet:
    def __init__(self, x, y, friendly=True):
        self.image = pygame.Surface((4, 12))
        self.image.fill((255, 255, 0) if friendly else (255, 60, 60))
        self.rect = self.image.get_rect(center=(x, y))
        self.friendly = friendly
        self.speed = -10 if friendly else 5

    def update(self):
        self.rect.y += self.speed

    def off_screen(self, h):
        return self.rect.bottom < 0 or self.rect.top > h

class Enemy:
    TYPES = [
        ((200, 60, 60),   1, 10, 3),
        ((150, 60, 200),  2, 25, 2),
        ((60, 200, 60),   3, 50, 1),
    ]
    def __init__(self, w):
        color, self.hp, self.points, self.speed = random.choice(self.TYPES)
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, color,
                            [(0, 0), (40, 0), (20, 40)])
        self.rect = self.image.get_rect(center=(random.randint(20, w - 20), -20))
        self.shoot_chance = 0.004

    def update(self, bullets, w, h):
        self.rect.y += self.speed
        if random.random() < self.shoot_chance:
            bullets.append(Bullet(self.rect.centerx, self.rect.bottom, friendly=False))

    def alive(self):
        return self.hp > 0

class Explosion:
    def __init__(self, pos):
        self.pos = pos
        self.radius = 5
        self.done = False

    def update(self):
        self.radius += 4
        if self.radius > 30:
            self.done = True

    def draw(self, surface):
        pygame.draw.circle(surface, (255, 200 - self.radius * 6 % 200, 60), self.pos, self.radius)

class PowerUp:
    KINDS = [("heal", (0, 255, 0)), ("power", (255, 160, 0))]

    def __init__(self, w):
        self.kind, self.color = random.choice(self.KINDS)
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, self.color,
                            [(10, 0), (20, 10), (10, 20), (0, 10)])
        self.rect = self.image.get_rect(center=(random.randint(20, w - 20), -20))
        self.speed = 2

    def update(self):
        self.rect.y += self.speed