# ============================================================
# npc.py — Piétons IA, voitures IA, police
# ============================================================

import pygame
import math
import random
from src.constants import *
from src.vehicle import Vehicle, CAR_COLORS


# ──────────────────────────────────────────────────────────────────────
class Pedestrian:
    """Piéton IA qui se déplace aléatoirement en évitant les bâtiments."""

    def __init__(self, x, y):
        self.x     = float(x)
        self.y     = float(y)
        self.size  = PEDESTRIAN_SIZE
        self.angle = random.uniform(0, 360)
        self.speed = PEDESTRIAN_SPEED
        self.timer = random.randint(30, 120)   # frames avant changement direction
        self.color = (random.randint(80, 220),
                      random.randint(80, 220),
                      random.randint(80, 220))
        self.fleeing  = False
        self.rect     = pygame.Rect(int(self.x) - self.size,
                                    int(self.y) - self.size,
                                    self.size * 2, self.size * 2)

    def set_flee(self, flee):
        self.fleeing = flee
        self.speed   = PEDESTRIAN_SPEED * (2.0 if flee else 1.0)

    def update(self, solid_rects):
        self.timer -= 1
        if self.timer <= 0:
            self.angle = random.uniform(0, 360)
            self.timer = random.randint(40, 180)

        rad = math.radians(self.angle)
        dx  = math.sin(rad) * self.speed
        dy  = -math.cos(rad) * self.speed

        new_x = self.x + dx
        new_y = self.y + dy

        tr = pygame.Rect(int(new_x) - self.size, int(self.y) - self.size,
                         self.size * 2, self.size * 2)
        if not any(tr.colliderect(r) for r in solid_rects):
            self.x = new_x
        else:
            self.angle += 90 + random.uniform(-30, 30)

        tr = pygame.Rect(int(self.x) - self.size, int(new_y) - self.size,
                         self.size * 2, self.size * 2)
        if not any(tr.colliderect(r) for r in solid_rects):
            self.y = new_y
        else:
            self.angle += 90 + random.uniform(-30, 30)

        self.x = max(20, min(self.x, WORLD_W - 20))
        self.y = max(20, min(self.y, WORLD_H - 20))

        self.rect.x = int(self.x) - self.size
        self.rect.y = int(self.y) - self.size

    def draw(self, surface, camera):
        cx, cy = camera.apply(self.x, self.y)
        cx, cy = int(cx), int(cy)
        # Corps
        pygame.draw.circle(surface, self.color, (cx, cy), self.size)
        # Tête
        rad  = math.radians(self.angle)
        hx = cx - int(math.sin(rad) * (self.size - 2))
        hy = cy + int(math.cos(rad) * (self.size - 2))
        pygame.draw.circle(surface, (220, 180, 130), (hx, hy), self.size - 4)


# ──────────────────────────────────────────────────────────────────────
class AICar:
    """Voiture IA qui suit les routes (mouvement simple en lignes droites)."""

    DIRECTIONS = [0, 90, 180, 270]  # N E S W

    def __init__(self, x, y, world):
        self.world  = world
        color       = random.choice(CAR_COLORS)
        self.veh    = Vehicle(x, y, color, random.choice(self.DIRECTIONS))
        self.veh.speed = AI_CAR_SPEED
        self.timer  = random.randint(60, 200)

    def update(self, solid_rects, player_pos):
        self.timer -= 1
        if self.timer <= 0:
            # Choisir une nouvelle direction parmi celles sur la route
            self.veh.angle = random.choice(self.DIRECTIONS) + random.uniform(-5, 5)
            self.timer     = random.randint(80, 250)

        # Garder une vitesse constante
        if self.veh.speed < AI_CAR_SPEED:
            self.veh.speed = min(AI_CAR_SPEED, self.veh.speed + 0.1)

        self.veh.move(solid_rects)

        # Si on sort des routes, inverser et tourner
        if not self.world.is_on_road(self.veh.x, self.veh.y):
            self.veh.angle  += 180 + random.uniform(-20, 20)
            self.veh.speed   = AI_CAR_SPEED
            self.timer       = 60

    def draw(self, surface, camera):
        self.veh.draw(surface, camera)


# ──────────────────────────────────────────────────────────────────────
class PoliceOfficer:
    """Agent de police qui poursuit le joueur si wanted > 0."""

    def __init__(self, x, y):
        self.x      = float(x)
        self.y      = float(y)
        self.size   = POLICE_SIZE
        self.angle  = 0.0
        self.speed  = POLICE_SPEED_WALK
        self.timer  = random.randint(30, 100)
        self.chasing = False
        self.rect   = pygame.Rect(int(self.x) - self.size,
                                   int(self.y) - self.size,
                                   self.size * 2, self.size * 2)
        # Anim badge clignotant
        self.badge_timer = 0

    def update(self, target_pos, wanted_level, solid_rects):
        dist = math.hypot(self.x - target_pos.x, self.y - target_pos.y)
        self.chasing = wanted_level > 0 and dist < 800

        if self.chasing:
            self.speed = POLICE_SPEED_CHASE
            # Orientation vers le joueur
            dx = target_pos.x - self.x
            dy = target_pos.y - self.y
            self.angle = math.degrees(math.atan2(dx, -dy))
        else:
            self.speed = POLICE_SPEED_WALK
            self.timer -= 1
            if self.timer <= 0:
                self.angle = random.uniform(0, 360)
                self.timer = random.randint(50, 150)

        rad = math.radians(self.angle)
        dx  = math.sin(rad) * self.speed
        dy  = -math.cos(rad) * self.speed

        new_x = self.x + dx
        tr = pygame.Rect(int(new_x) - self.size, int(self.y) - self.size,
                         self.size * 2, self.size * 2)
        if not any(tr.colliderect(r) for r in solid_rects):
            self.x = new_x

        new_y = self.y + dy
        tr = pygame.Rect(int(self.x) - self.size, int(new_y) - self.size,
                         self.size * 2, self.size * 2)
        if not any(tr.colliderect(r) for r in solid_rects):
            self.y = new_y

        self.x = max(20, min(self.x, WORLD_W - 20))
        self.y = max(20, min(self.y, WORLD_H - 20))

        self.rect.x = int(self.x) - self.size
        self.rect.y = int(self.y) - self.size
        self.badge_timer = (self.badge_timer + 1) % 40

    def draw(self, surface, camera):
        cx, cy = camera.apply(self.x, self.y)
        cx, cy = int(cx), int(cy)

        # Corps bleu police
        pygame.draw.circle(surface, C_POLICE, (cx, cy), self.size)
        pygame.draw.circle(surface, C_DARK_GREY, (cx, cy), self.size, 1)

        # Tête
        rad = math.radians(self.angle)
        hx  = cx - int(math.sin(rad) * (self.size - 2))
        hy  = cy + int(math.cos(rad) * (self.size - 2))
        pygame.draw.circle(surface, (220, 180, 130), (hx, hy), self.size - 4)

        # Badge clignotant si poursuite
        if self.chasing and self.badge_timer < 20:
            badge_col = C_RED if (self.badge_timer // 5) % 2 == 0 else C_BLUE
            pygame.draw.circle(surface, badge_col, (cx - 2, cy - self.size - 6), 4)
            pygame.draw.circle(surface, badge_col, (cx + 6, cy - self.size - 6), 4)

    @property
    def pos(self):
        return pygame.Vector2(self.x, self.y)
