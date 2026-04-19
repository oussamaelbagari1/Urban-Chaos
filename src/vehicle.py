# ============================================================
# vehicle.py — Voitures conduisibles + rendu
# ============================================================

import pygame
import math
from src.constants import *


# Palette de couleurs pour les voitures aléatoires
CAR_COLORS = [
    (220, 60,  60),   # rouge
    (60,  60, 220),   # bleu
    (240, 200, 50),   # jaune
    (60, 180,  60),   # vert
    (200, 200, 200),  # argent
    (40,  40,  40),   # noir
    (200, 120, 50),   # orange
    (160,  80, 160),  # violet
]


class Vehicle:
    """Véhicule conduit par le joueur ou l'IA."""

    def __init__(self, x, y, color=None, angle=0):
        self.x      = float(x)
        self.y      = float(y)
        self.angle  = float(angle)   # degrés, 0 = vers le haut
        self.speed  = 0.0
        self.color  = color or CAR_COLORS[0]
        self.w      = VEHICLE_WIDTH
        self.h      = VEHICLE_HEIGHT
        self.driver = None           # Référence au conducteur actuel

        # Hitbox approximée (rectangle aligné sur les axes)
        self.rect   = pygame.Rect(x - self.w // 2, y - self.h // 2, self.w, self.h)

        # Dégâts / état
        self.health = 100

    # ------------------------------------------------------------------
    def update_rect(self):
        self.rect.x = int(self.x) - self.w // 2
        self.rect.y = int(self.y) - self.h // 2

    # ------------------------------------------------------------------
    def accelerate(self, dt=1.0):
        self.speed = min(self.speed + VEHICLE_ACCEL, VEHICLE_MAX_SPEED)

    def brake(self, dt=1.0):
        self.speed = max(self.speed - VEHICLE_BRAKE, -VEHICLE_MAX_SPEED * 0.4)

    def apply_friction(self):
        if self.speed > 0:
            self.speed = max(0, self.speed - VEHICLE_FRICTION)
        elif self.speed < 0:
            self.speed = min(0, self.speed + VEHICLE_FRICTION)

    def turn_left(self):
        if abs(self.speed) > 0.3:
            self.angle -= VEHICLE_TURN_SPEED * (self.speed / VEHICLE_MAX_SPEED)

    def turn_right(self):
        if abs(self.speed) > 0.3:
            self.angle += VEHICLE_TURN_SPEED * (self.speed / VEHICLE_MAX_SPEED)

    # ------------------------------------------------------------------
    def move(self, solid_rects):
        """Déplace le véhicule et gère les collisions."""
        rad    = math.radians(self.angle)
        dx     = math.sin(rad) * self.speed
        dy     = -math.cos(rad) * self.speed

        new_x  = self.x + dx
        new_y  = self.y + dy

        # Test collision X
        test_rect = pygame.Rect(int(new_x) - self.w // 2,
                                int(self.y) - self.h // 2,
                                self.w, self.h)
        if not any(test_rect.colliderect(r) for r in solid_rects):
            self.x = new_x
        else:
            self.speed *= -0.3   # rebond

        # Test collision Y
        test_rect = pygame.Rect(int(self.x) - self.w // 2,
                                int(new_y) - self.h // 2,
                                self.w, self.h)
        if not any(test_rect.colliderect(r) for r in solid_rects):
            self.y = new_y
        else:
            self.speed *= -0.3

        # Clamp dans le monde
        self.x = max(self.w, min(self.x, WORLD_W - self.w))
        self.y = max(self.h, min(self.y, WORLD_H - self.h))

        self.update_rect()
        self.apply_friction()

    # ------------------------------------------------------------------
    def get_corners(self):
        """Retourne les 4 coins du véhicule après rotation."""
        cx, cy = self.x, self.y
        hw, hh = self.w / 2, self.h / 2
        rad    = math.radians(self.angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)

        corners = [
            (-hw, -hh), ( hw, -hh),
            ( hw,  hh), (-hw,  hh),
        ]
        result = []
        for lx, ly in corners:
            rx = cx + lx * cos_a - ly * sin_a
            ry = cy + lx * sin_a + ly * cos_a
            result.append((rx, ry))
        return result

    # ------------------------------------------------------------------
    def draw(self, surface, camera):
        cx, cy = camera.apply(self.x, self.y)

        # Corps de la voiture (polygone rotatif)
        corners = self.get_corners()
        screen_corners = [camera.apply(px, py) for px, py in corners]
        pygame.draw.polygon(surface, self.color, screen_corners)
        pygame.draw.polygon(surface, C_DARK_GREY, screen_corners, 2)

        # Pare-brise (avant = haut du véhicule)
        rad = math.radians(self.angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        hw = self.w / 2

        # Fenêtre avant
        fw = [
            (-hw * 0.7, -self.h * 0.35),
            ( hw * 0.7, -self.h * 0.35),
            ( hw * 0.7, -self.h * 0.1),
            (-hw * 0.7, -self.h * 0.1),
        ]
        fw_screen = []
        for lx, ly in fw:
            rx = self.x + lx * cos_a - ly * sin_a
            ry = self.y + lx * sin_a + ly * cos_a
            fw_screen.append(camera.apply(rx, ry))
        pygame.draw.polygon(surface, C_BUILDING_WIN, fw_screen)

        # Phares avant
        for sx in [-0.5, 0.5]:
            lx_loc = sx * self.w * 0.4
            ly_loc = -self.h * 0.48
            lx = self.x + lx_loc * cos_a - ly_loc * sin_a
            ly = self.y + lx_loc * sin_a + ly_loc * cos_a
            scx, scy = camera.apply(lx, ly)
            pygame.draw.circle(surface, C_YELLOW, (int(scx), int(scy)), 4)

        # Feux arrière
        for sx in [-0.5, 0.5]:
            lx_loc = sx * self.w * 0.4
            ly_loc =  self.h * 0.48
            lx = self.x + lx_loc * cos_a - ly_loc * sin_a
            ly = self.y + lx_loc * sin_a + ly_loc * cos_a
            scx, scy = camera.apply(lx, ly)
            pygame.draw.circle(surface, C_RED, (int(scx), int(scy)), 3)

    # ------------------------------------------------------------------
    @property
    def pos(self):
        return pygame.Vector2(self.x, self.y)
