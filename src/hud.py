# ============================================================
# hud.py — Interface graphique (barre de vie, wanted, minimap)
# ============================================================

import pygame
import math
from src.constants import *


class HUD:
    """Affiche toutes les informations à l'écran."""

    def __init__(self):
        self.font_big  = pygame.font.SysFont("monospace", 22, bold=True)
        self.font_med  = pygame.font.SysFont("monospace", 16)
        self.font_sm   = pygame.font.SysFont("monospace", 12)

        # Minimap
        self.mm_w = 160
        self.mm_h = 160
        self.mm_x = SCREEN_W - self.mm_w - 10
        self.mm_y = 10

    # ------------------------------------------------------------------
    def draw(self, surface, player, world, npcs, ai_cars, police,
             wanted, vehicles, camera):
        """Point d'entrée principal du HUD."""
        self._draw_background(surface)
        self._draw_health(surface, player.health)
        self._draw_wanted(surface, wanted)
        self._draw_controls(surface, player)
        self._draw_minimap(surface, player, world, npcs, ai_cars, police, vehicles)
        self._draw_speed(surface, player)

    # ------------------------------------------------------------------
    def _draw_background(self, surface):
        """Fond semi-transparent du HUD."""
        bar = pygame.Surface((SCREEN_W, HUD_H), pygame.SRCALPHA)
        bar.fill((10, 10, 20, 200))
        surface.blit(bar, (0, SCREEN_H - HUD_H))
        pygame.draw.line(surface, C_YELLOW,
                         (0, SCREEN_H - HUD_H), (SCREEN_W, SCREEN_H - HUD_H), 2)

    # ------------------------------------------------------------------
    def _draw_health(self, surface, health):
        """Barre de vie."""
        bx, by = SCREEN_W - 220, SCREEN_H - HUD_H + 42
        bw, bh = 180, 16
        # Label
        lbl = self.font_sm.render("SANTÉ", True, C_WHITE)
        surface.blit(lbl, (bx, by - 16))
        # Fond
        pygame.draw.rect(surface, C_DARK_GREY, (bx, by, bw, bh), border_radius=4)
        # Remplissage
        fill = max(0, int(bw * health / 100))
        col  = C_GREEN if health > 60 else C_ORANGE if health > 30 else C_RED
        if fill > 0:
            pygame.draw.rect(surface, col, (bx, by, fill, bh), border_radius=4)
        pygame.draw.rect(surface, C_WHITE, (bx, by, bw, bh), 1, border_radius=4)
        # Valeur
        val = self.font_sm.render(f"{health}%", True, C_WHITE)
        surface.blit(val, (bx + bw // 2 - val.get_width() // 2, by))

    # ------------------------------------------------------------------
    def _draw_wanted(self, surface, wanted):
        """Étoiles de wanted."""
        wx, wy = 10, SCREEN_H - HUD_H + 42
        lbl = self.font_sm.render("RECHERCHÉ", True, C_WHITE)
        surface.blit(lbl, (wx, wy - 16))
        for i in range(WANTED_MAX):
            col = C_YELLOW if i < int(wanted) else C_DARK_GREY
            cx  = wx + i * 22 + 10
            # Dessiner étoile simplifiée
            for j in range(5):
                angle = math.radians(j * 72 - 90)
                ex = int(cx + math.cos(angle) * 8)
                ey = int(wy + math.sin(angle) * 8 + 8)
                sx = int(cx + math.cos(angle + math.radians(36)) * 4)
                sy = int(wy + math.sin(angle + math.radians(36)) * 4 + 8)
                next_a = math.radians((j + 1) * 72 - 90)
                nx2 = int(cx + math.cos(next_a) * 8)
                ny2 = int(wy + math.sin(next_a) * 8 + 8)
                pygame.draw.polygon(surface, col,
                                    [(cx, wy + 8), (ex, ey), (sx, sy)])
                pygame.draw.polygon(surface, col,
                                    [(cx, wy + 8), (sx, sy), (nx2, ny2)])

    # ------------------------------------------------------------------
    def _draw_controls(self, surface, player):
        """Affiche les touches (compact)."""
        in_veh = player.vehicle is not None
        if in_veh:
            tips = ["↑↓ Accélérer/Freiner", "←→ Tourner", "E Sortir"]
        else:
            tips = ["ZQSD/Flèches : Bouger", "Shift : Courir", "E : Entrer voiture",
                    "M : Mission", "Espace : Action"]

        ty = SCREEN_H - HUD_H + 6
        for tip in tips:
            t = self.font_sm.render(tip, True, (160, 160, 180))
            surface.blit(t, (SCREEN_W // 2 - 110, ty))
            ty += 14

    # ------------------------------------------------------------------
    def _draw_speed(self, surface, player):
        """Affiche la vitesse si dans un véhicule."""
        if player.vehicle:
            spd = abs(int(player.vehicle.speed * 20))
            t   = self.font_big.render(f"{spd} km/h", True, C_WHITE)
            surface.blit(t, (SCREEN_W - 220, SCREEN_H - HUD_H + 8))

    # ------------------------------------------------------------------
    def _draw_minimap(self, surface, player, world, npcs, ai_cars, police, vehicles):
        """Minimap en bas à droite."""
        mx, my = self.mm_x, self.mm_y
        mw, mh = self.mm_w, self.mm_h

        # Fond
        mm = pygame.Surface((mw, mh))
        mm.fill(C_SKY)

        scale_x = mw / WORLD_W
        scale_y = mh / WORLD_H

        # Routes
        for road in world.roads:
            r = pygame.Rect(int(road.rect.x * scale_x),
                            int(road.rect.y * scale_y),
                            max(1, int(road.rect.w * scale_x)),
                            max(1, int(road.rect.h * scale_y)))
            pygame.draw.rect(mm, C_ROAD, r)

        # Bâtiments
        for b in world.buildings:
            r = pygame.Rect(int(b.rect.x * scale_x),
                            int(b.rect.y * scale_y),
                            max(1, int(b.rect.w * scale_x)),
                            max(1, int(b.rect.h * scale_y)))
            pygame.draw.rect(mm, C_DARK_GREY, r)

        # Véhicules parqués
        for v in vehicles:
            if v.driver is None:
                vx = int(v.x * scale_x)
                vy = int(v.y * scale_y)
                pygame.draw.circle(mm, v.color, (vx, vy), 2)

        # Police
        for p in police:
            px = int(p.x * scale_x)
            py = int(p.y * scale_y)
            pygame.draw.circle(mm, C_POLICE, (px, py), 3)

        # Joueur
        px = int(player.x * scale_x)
        py = int(player.y * scale_y)
        pygame.draw.circle(mm, C_WHITE, (px, py), 3)
        pygame.draw.circle(mm, C_RED,   (px, py), 3, 1)

        # Blit sur l'écran principal + bordure
        surface.blit(mm, (mx, my))
        pygame.draw.rect(surface, C_YELLOW, (mx, my, mw, mh), 2)

        # Label
        lbl = self.font_sm.render("CARTE", True, C_YELLOW)
        surface.blit(lbl, (mx + mw // 2 - lbl.get_width() // 2, my + mh + 2))
