# ============================================================
# camera.py — Caméra qui suit le joueur
# ============================================================

import pygame
from src.constants import SCREEN_W, SCREEN_H, WORLD_W, WORLD_H, HUD_H


class Camera:
    """Décale le rendu pour centrer sur une cible."""

    def __init__(self):
        self.offset = pygame.Vector2(0, 0)
        self.view_w = SCREEN_W
        self.view_h = SCREEN_H - HUD_H

    def update(self, target_x, target_y):
        """Centre la caméra sur la position cible."""
        ox = target_x - self.view_w // 2
        oy = target_y - self.view_h // 2
        # Limiter aux bords du monde
        ox = max(0, min(ox, WORLD_W - self.view_w))
        oy = max(0, min(oy, WORLD_H - self.view_h))
        self.offset.x = ox
        self.offset.y = oy

    def apply(self, x, y):
        """Convertit coordonnées monde → écran."""
        return x - self.offset.x, y - self.offset.y

    def apply_rect(self, rect):
        return pygame.Rect(rect.x - self.offset.x,
                           rect.y - self.offset.y,
                           rect.width, rect.height)

    def world_pos(self, sx, sy):
        """Convertit coordonnées écran → monde."""
        return sx + self.offset.x, sy + self.offset.y

    def visible(self, rect):
        """Teste si un rect monde est visible à l'écran."""
        screen_rect = pygame.Rect(self.offset.x, self.offset.y, self.view_w, self.view_h)
        return screen_rect.colliderect(rect)
