# ============================================================
# world.py — Génération et rendu du monde ouvert
# ============================================================

import pygame
import random
from src.constants import *


class Building:
    """Un bâtiment dans la ville."""

    def __init__(self, x, y, w, h, color, name=""):
        self.rect   = pygame.Rect(x, y, w, h)
        self.color  = color
        self.name   = name
        # Fenêtres aléatoires
        self.windows = []
        margin = 8
        ww, wh = 14, 10
        for wy in range(self.rect.top + margin, self.rect.bottom - wh - margin, wh + 6):
            for wx in range(self.rect.left + margin, self.rect.right - ww - margin, ww + 6):
                self.windows.append(pygame.Rect(wx, wy, ww, wh))

    def draw(self, surface, camera):
        r = camera.apply_rect(self.rect)
        pygame.draw.rect(surface, self.color, r)
        pygame.draw.rect(surface, C_DARK_GREY, r, 2)
        for win in self.windows:
            wr = camera.apply_rect(win)
            if surface.get_rect().colliderect(wr):
                pygame.draw.rect(surface, C_BUILDING_WIN, wr)
                pygame.draw.rect(surface, C_DARK_GREY, wr, 1)


class Road:
    """Segment de route (horizontal ou vertical)."""

    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.horizontal = w > h

    def draw(self, surface, camera):
        r = camera.apply_rect(self.rect)
        pygame.draw.rect(surface, C_ROAD, r)
        # Trottoirs
        side = pygame.Rect(self.rect.x, self.rect.y, self.rect.w, self.rect.h)
        if self.horizontal:
            sw = self.rect.w
            sh = 10
            for sy in [self.rect.y, self.rect.bottom - sh]:
                sr = camera.apply_rect(pygame.Rect(self.rect.x, sy, sw, sh))
                pygame.draw.rect(surface, C_SIDEWALK, sr)
            # Ligne centrale pointillée
            center_y = self.rect.centery
            for dx in range(0, self.rect.w, 40):
                lr = camera.apply_rect(pygame.Rect(self.rect.x + dx, center_y - 2, 20, 4))
                if surface.get_rect().colliderect(lr):
                    pygame.draw.rect(surface, C_ROAD_LINE, lr)
        else:
            sh = self.rect.h
            sw = 10
            for sx in [self.rect.x, self.rect.right - sw]:
                sr = camera.apply_rect(pygame.Rect(sx, self.rect.y, sw, sh))
                pygame.draw.rect(surface, C_SIDEWALK, sr)
            center_x = self.rect.centerx
            for dy in range(0, self.rect.h, 40):
                lr = camera.apply_rect(pygame.Rect(center_x - 2, self.rect.y + dy, 4, 20))
                if surface.get_rect().colliderect(lr):
                    pygame.draw.rect(surface, C_ROAD_LINE, lr)


class Zone:
    """Zone colorée (parc, eau…)."""

    def __init__(self, x, y, w, h, color, label=""):
        self.rect  = pygame.Rect(x, y, w, h)
        self.color = color
        self.label = label

    def draw(self, surface, camera):
        r = camera.apply_rect(self.rect)
        pygame.draw.rect(surface, self.color, r)
        if self.label:
            font = pygame.font.SysFont("monospace", 14, bold=True)
            txt  = font.render(self.label, True, C_DARK_GREY)
            cr   = camera.apply_rect(self.rect)
            surface.blit(txt, (cr.centerx - txt.get_width() // 2,
                               cr.centery - txt.get_height() // 2))


class World:
    """Le monde ouvert : routes, bâtiments, zones."""

    def __init__(self):
        self.roads     = []
        self.buildings = []
        self.zones     = []
        self._build()

    # ------------------------------------------------------------------
    def _build(self):
        """Construit la ville procéduralement."""
        rng = random.Random(42)   # Seed fixe pour reproductibilité

        # ── Fond herbe ──────────────────────────────────────────────
        self.background_color = C_SKY

        # ── Zones naturelles ────────────────────────────────────────
        self.zones.append(Zone(200, 200, 300, 260, C_PARK, "Parc Central"))
        self.zones.append(Zone(2600, 400, 400, 300, C_WATER, "Lac"))
        self.zones.append(Zone(100, 2600, 500, 400, C_PARK, "Jardins Sud"))
        self.zones.append(Zone(2500, 2500, 500, 500, C_WATER, "Port"))

        # ── Axes routiers principaux ─────────────────────────────────
        road_w = 64    # largeur d'une route
        # Horizontales
        for ry in [400, 800, 1200, 1600, 2000, 2400, 2800]:
            self.roads.append(Road(0, ry - road_w // 2, WORLD_W, road_w))
        # Verticales
        for rx in [400, 800, 1200, 1600, 2000, 2400, 2800]:
            self.roads.append(Road(rx - road_w // 2, 0, road_w, WORLD_H))

        # ── Bâtiments dans les îlots ─────────────────────────────────
        grid_xs = [0, 400, 800, 1200, 1600, 2000, 2400, 2800]
        grid_ys = [0, 400, 800, 1200, 1600, 2000, 2400, 2800]
        colors  = [C_BUILDING_A, C_BUILDING_B, C_BUILDING_C]

        for i in range(len(grid_xs) - 1):
            for j in range(len(grid_ys) - 1):
                cell_x = grid_xs[i] + road_w // 2
                cell_y = grid_ys[j] + road_w // 2
                cell_w = grid_xs[i + 1] - grid_xs[i] - road_w
                cell_h = grid_ys[j + 1] - grid_ys[j] - road_w

                if cell_w < 60 or cell_h < 60:
                    continue

                # Décider si on met un îlot de bâtiments ou rien (parc/espace)
                chance = rng.random()
                if chance < 0.15:
                    continue   # espace libre

                margin = 12
                # Diviser la cellule en 1 à 4 bâtiments
                sub_cols = rng.randint(1, 2)
                sub_rows = rng.randint(1, 2)
                bw = (cell_w - margin * (sub_cols + 1)) // sub_cols
                bh = (cell_h - margin * (sub_rows + 1)) // sub_rows

                if bw < 30 or bh < 30:
                    continue

                for sc in range(sub_cols):
                    for sr in range(sub_rows):
                        bx = cell_x + margin + sc * (bw + margin)
                        by = cell_y + margin + sr * (bh + margin)
                        shrink = rng.randint(0, 20)
                        color  = rng.choice(colors)
                        self.buildings.append(Building(bx + shrink, by + shrink,
                                                        bw - shrink, bh - shrink, color))

    # ------------------------------------------------------------------
    def get_road_rects(self):
        return [r.rect for r in self.roads]

    def get_building_rects(self):
        return [b.rect for b in self.buildings]

    def all_solid_rects(self):
        """Retourne tous les rectangles solides (bâtiments)."""
        return self.get_building_rects()

    # ------------------------------------------------------------------
    def draw(self, surface, camera):
        # Fond
        surface.fill(self.background_color)
        # Zones
        for z in self.zones:
            if camera.visible(z.rect):
                z.draw(surface, camera)
        # Routes (dessinées sur le fond)
        for r in self.roads:
            if camera.visible(r.rect):
                r.draw(surface, camera)
        # Bâtiments
        for b in self.buildings:
            if camera.visible(b.rect):
                b.draw(surface, camera)

    # ------------------------------------------------------------------
    def get_spawn_on_road(self, rng=None):
        """Retourne une position aléatoire sur une route."""
        if rng is None:
            rng = random
        road = rng.choice(self.roads)
        x = rng.randint(road.rect.left + 20, road.rect.right  - 20)
        y = rng.randint(road.rect.top  + 20, road.rect.bottom - 20)
        return x, y

    def is_on_road(self, x, y):
        pt = pygame.Vector2(x, y)
        for r in self.roads:
            if r.rect.collidepoint(x, y):
                return True
        return False
