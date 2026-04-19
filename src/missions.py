# ============================================================
# missions.py — Système de missions
# ============================================================

import pygame
import math
import random
from src.constants import *


# ──────────────────────────────────────────────────────────────────────
MISSION_DEFS = [
    {
        "id":    1,
        "title": "Livraison Express",
        "desc":  "Récupère le colis au nord et livre-le au sud de la ville.",
        "steps": [
            {"label": "Récupère le colis",   "color": C_GREEN,  "zone": (800,  400)},
            {"label": "Livre le colis",       "color": C_ORANGE, "zone": (2400, 2800)},
        ],
        "reward": 500,
        "time_limit": 0,   # 0 = pas de limite
    },
    {
        "id":    2,
        "title": "Course de rue",
        "desc":  "Monte dans une voiture et passe par les 3 checkpoints !",
        "steps": [
            {"label": "Checkpoint 1", "color": C_YELLOW, "zone": (1200, 800)},
            {"label": "Checkpoint 2", "color": C_YELLOW, "zone": (2000, 1600)},
            {"label": "Checkpoint 3", "color": C_YELLOW, "zone": (800,  2400)},
        ],
        "reward": 800,
        "time_limit": 3600,  # 60 secondes à 60fps
    },
    {
        "id":    3,
        "title": "Taxi Urgence",
        "desc":  "Un PNJ a besoin d'un transport d'urgence ! Amène-le à l'hôpital.",
        "steps": [
            {"label": "Prends le passager", "color": C_BLUE,  "zone": (600,  1600)},
            {"label": "Dépose-le à l'hôpital", "color": C_RED, "zone": (2200, 600)},
        ],
        "reward": 600,
        "time_limit": 0,
    },
    {
        "id":    4,
        "title": "Exploration",
        "desc":  "Atteins les 4 coins de la ville.",
        "steps": [
            {"label": "Quartier Nord-Ouest", "color": C_GREEN,  "zone": (300,  300)},
            {"label": "Quartier Nord-Est",   "color": C_GREEN,  "zone": (2900, 300)},
            {"label": "Quartier Sud-Est",    "color": C_GREEN,  "zone": (2900, 2900)},
            {"label": "Quartier Sud-Ouest",  "color": C_GREEN,  "zone": (300,  2900)},
        ],
        "reward": 1000,
        "time_limit": 0,
    },
]


class Mission:
    """Une mission active avec ses étapes."""

    def __init__(self, definition):
        self.id         = definition["id"]
        self.title      = definition["title"]
        self.desc       = definition["desc"]
        self.steps      = definition["steps"]
        self.reward     = definition["reward"]
        self.time_limit = definition["time_limit"]
        self.step_idx   = 0
        self.completed  = False
        self.failed     = False
        self.timer      = self.time_limit
        self.font_big   = pygame.font.SysFont("monospace", 18, bold=True)
        self.font_sm    = pygame.font.SysFont("monospace", 13)

    @property
    def current_step(self):
        if self.step_idx < len(self.steps):
            return self.steps[self.step_idx]
        return None

    @property
    def target_pos(self):
        step = self.current_step
        if step:
            return pygame.Vector2(step["zone"])
        return None

    def update(self, player_pos):
        if self.completed or self.failed:
            return

        # Compte à rebours
        if self.time_limit > 0:
            self.timer -= 1
            if self.timer <= 0:
                self.failed = True
                return

        # Vérifier si le joueur atteint le checkpoint courant
        step = self.current_step
        if step:
            dist = player_pos.distance_to(pygame.Vector2(step["zone"]))
            if dist < MISSION_RADIUS:
                self.step_idx += 1
                if self.step_idx >= len(self.steps):
                    self.completed = True

    def draw_world(self, surface, camera):
        """Dessine le marqueur de destination dans le monde."""
        step = self.current_step
        if not step:
            return
        tx, ty = step["zone"]
        sx, sy = camera.apply(tx, ty)
        color  = step["color"]

        # Cercle clignotant
        tick   = pygame.time.get_ticks() // 300 % 2
        radius = MISSION_RADIUS if tick else MISSION_RADIUS - 8
        pygame.draw.circle(surface, color, (int(sx), int(sy)), radius, 3)

        # Étoile centrale
        for angle in range(0, 360, 72):
            rad  = math.radians(angle)
            ex   = int(sx + math.cos(rad) * 10)
            ey   = int(sy + math.sin(rad) * 10)
            pygame.draw.line(surface, color, (int(sx), int(sy)), (ex, ey), 2)

        # Label
        label  = self.font_sm.render(step["label"], True, color)
        surface.blit(label, (int(sx) - label.get_width() // 2, int(sy) - MISSION_RADIUS - 18))

    def draw_hud(self, surface, x, y):
        """Affiche le statut de la mission dans le HUD."""
        t = self.font_big.render(f"MISSION : {self.title}", True, C_YELLOW)
        surface.blit(t, (x, y))

        step = self.current_step
        if step:
            s = self.font_sm.render(f"  ▶ {step['label']}", True, C_WHITE)
            surface.blit(s, (x, y + 22))

        if self.time_limit > 0 and not self.completed and not self.failed:
            secs   = self.timer // FPS
            tc     = C_RED if secs < 10 else C_WHITE
            tl_txt = self.font_sm.render(f"  ⏱ {secs}s", True, tc)
            surface.blit(tl_txt, (x + 200, y + 22))


# ──────────────────────────────────────────────────────────────────────
class MissionManager:
    """Gère la liste et la progression des missions."""

    def __init__(self):
        self.all_missions    = [Mission(d) for d in MISSION_DEFS]
        self.active_mission  = None
        self.completed_ids   = set()
        self.score           = 0
        self.font            = pygame.font.SysFont("monospace", 14)
        self.font_big        = pygame.font.SysFont("monospace", 20, bold=True)

        # Notification temporaire
        self.notif_text  = ""
        self.notif_timer = 0
        self.notif_color = C_GREEN

    # ------------------------------------------------------------------
    def start_mission(self, mission_id):
        for m in self.all_missions:
            if m.id == mission_id and m.id not in self.completed_ids:
                self.active_mission = Mission(MISSION_DEFS[mission_id - 1])
                self.notify(f"Mission démarrée : {self.active_mission.title}", C_YELLOW)
                return True
        return False

    def next_available_mission(self):
        for m in self.all_missions:
            if m.id not in self.completed_ids:
                return m.id
        return None

    # ------------------------------------------------------------------
    def update(self, player_pos):
        m = self.active_mission
        if not m:
            return

        m.update(player_pos)

        if m.completed:
            self.score        += m.reward
            self.completed_ids.add(m.id)
            self.notify(f"✓ Mission accomplie ! +{m.reward}$", C_GREEN)
            self.active_mission = None
            # Auto-démarrer la suivante
            nxt = self.next_available_mission()
            if nxt:
                self.start_mission(nxt)
            else:
                self.notify("Toutes les missions complétées ! Bravo !", C_YELLOW)

        elif m.failed:
            self.notify("✗ Mission échouée !", C_RED)
            self.active_mission = None

    # ------------------------------------------------------------------
    def notify(self, text, color=C_WHITE, duration=180):
        self.notif_text  = text
        self.notif_timer = duration
        self.notif_color = color

    # ------------------------------------------------------------------
    def draw_world(self, surface, camera):
        if self.active_mission:
            self.active_mission.draw_world(surface, camera)

    def draw_hud(self, surface):
        # Score
        sc = self.font_big.render(f"${self.score}", True, C_GREEN)
        surface.blit(sc, (SCREEN_W - sc.get_width() - 12, SCREEN_H - HUD_H + 8))

        # Mission active
        if self.active_mission:
            self.active_mission.draw_hud(surface, 12, SCREEN_H - HUD_H + 8)
        else:
            t = self.font.render("Appuie sur M pour une mission", True, C_GREY)
            surface.blit(t, (12, SCREEN_H - HUD_H + 12))

        # Notification
        if self.notif_timer > 0:
            self.notif_timer -= 1
            alpha = min(255, self.notif_timer * 4)
            ntxt  = self.font_big.render(self.notif_text, True, self.notif_color)
            nx    = SCREEN_W // 2 - ntxt.get_width() // 2
            ny    = SCREEN_H // 2 - 60
            surface.blit(ntxt, (nx, ny))
