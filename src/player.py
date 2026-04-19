# ============================================================
# player.py — Personnage principal contrôlé par le joueur
# ============================================================

import pygame
import math
from src.constants import *


class Player:
    """Personnage joueur : marche, court, entre/sort de véhicule."""

    def __init__(self, x, y):
        self.x      = float(x)
        self.y      = float(y)
        self.angle  = 0.0      # direction visuelle (degrés)
        self.speed  = PLAYER_SPEED_WALK
        self.running = False
        self.size   = PLAYER_SIZE
        self.rect   = pygame.Rect(x - self.size, y - self.size,
                                   self.size * 2, self.size * 2)

        # Véhicule actuellement conduit (None = à pied)
        self.vehicle  = None

        # Animation : pas alternés
        self.anim_timer  = 0
        self.anim_leg    = 0    # 0 ou 1 → jambe gauche / droite

        # Santé
        self.health = 100

    # ------------------------------------------------------------------
    def enter_vehicle(self, vehicle):
        """Monte dans un véhicule."""
        self.vehicle = vehicle
        vehicle.driver = self

    def exit_vehicle(self):
        """Descend du véhicule."""
        if self.vehicle:
            # Positionne le joueur à côté du véhicule
            rad = math.radians(self.vehicle.angle)
            self.x = self.vehicle.x + math.cos(rad) * (self.vehicle.w + 10)
            self.y = self.vehicle.y + math.sin(rad) * (self.vehicle.w + 10)
            self.vehicle.driver = None
            self.vehicle.speed  = 0
            self.vehicle = None

    # ------------------------------------------------------------------
    def handle_on_foot(self, keys, solid_rects):
        """Déplacement à pied avec ZQSD / WASD / flèches."""
        # Sprinter
        self.running = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        spd = PLAYER_SPEED_RUN if self.running else PLAYER_SPEED_WALK

        dx, dy = 0.0, 0.0
        if keys[pygame.K_UP]    or keys[pygame.K_z] or keys[pygame.K_w]: dy -= spd
        if keys[pygame.K_DOWN]  or keys[pygame.K_s]:                      dy += spd
        if keys[pygame.K_LEFT]  or keys[pygame.K_q] or keys[pygame.K_a]: dx -= spd
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:                      dx += spd

        if dx != 0 and dy != 0:
            dx *= 0.707
            dy *= 0.707

        # Mise à jour de l'angle (direction du regard)
        if dx != 0 or dy != 0:
            self.angle = math.degrees(math.atan2(dx, -dy))
            self.anim_timer += 1
            if self.anim_timer >= 10:
                self.anim_timer = 0
                self.anim_leg   = 1 - self.anim_leg

        # Collision X
        new_x = self.x + dx
        tr = pygame.Rect(int(new_x) - self.size, int(self.y) - self.size,
                         self.size * 2, self.size * 2)
        if not any(tr.colliderect(r) for r in solid_rects):
            self.x = new_x

        # Collision Y
        new_y = self.y + dy
        tr = pygame.Rect(int(self.x) - self.size, int(new_y) - self.size,
                         self.size * 2, self.size * 2)
        if not any(tr.colliderect(r) for r in solid_rects):
            self.y = new_y

        # Clamp monde
        self.x = max(self.size, min(self.x, WORLD_W - self.size))
        self.y = max(self.size, min(self.y, WORLD_H - self.size))

        self.rect.x = int(self.x) - self.size
        self.rect.y = int(self.y) - self.size

    def handle_in_vehicle(self, keys, solid_rects):
        """Pilotage du véhicule."""
        v = self.vehicle
        if keys[pygame.K_UP]   or keys[pygame.K_z] or keys[pygame.K_w]:
            v.accelerate()
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            v.brake()
        if keys[pygame.K_LEFT]  or keys[pygame.K_q] or keys[pygame.K_a]:
            v.turn_left()
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            v.turn_right()

        v.move(solid_rects)
        # Synchronise la position du joueur avec le véhicule
        self.x = v.x
        self.y = v.y

    # ------------------------------------------------------------------
    def update(self, keys, solid_rects):
        if self.vehicle:
            self.handle_in_vehicle(keys, solid_rects)
        else:
            self.handle_on_foot(keys, solid_rects)

    # ------------------------------------------------------------------
    def draw(self, surface, camera):
        if self.vehicle:
            return   # Le véhicule se dessine lui-même

        cx, cy = camera.apply(self.x, self.y)
        cx, cy = int(cx), int(cy)
        rad    = math.radians(self.angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)

        # ── Corps ──────────────────────────────────────────────
        # Ombre portée
        pygame.draw.ellipse(surface, (0, 0, 0, 80),
                            (cx - self.size + 2, cy - self.size // 2 + 2,
                             self.size * 2, self.size))

        # Corps principal (cercle bleu foncé = veste)
        pygame.draw.circle(surface, (40, 60, 140), (cx, cy), self.size)
        pygame.draw.circle(surface, C_DARK_GREY,   (cx, cy), self.size, 1)

        # Tête
        hx = cx - int(sin_a * self.size * 0.4)
        hy = cy + int(cos_a * self.size * 0.4)
        pygame.draw.circle(surface, (220, 180, 130), (hx, hy), self.size - 4)

        # ── Jambes animées ─────────────────────────────────────
        if self.running or self.anim_timer < 8:
            perp_x = cos_a * 4
            perp_y = sin_a * 4
            leg_fwd_x = sin_a * 8
            leg_fwd_y = -cos_a * 8

            # Jambe avant / arrière selon anim_leg
            for side, col in [(-1, (30, 50, 120)), (1, (20, 40, 100))]:
                offset = side * (1 if self.anim_leg == 0 else -1)
                lx = cx + perp_x * side + leg_fwd_x * offset * 0.5
                ly = cy + perp_y * side + leg_fwd_y * offset * 0.5
                pygame.draw.line(surface, col, (cx, cy), (int(lx), int(ly)), 3)

    # ------------------------------------------------------------------
    @property
    def pos(self):
        return pygame.Vector2(self.x, self.y)
