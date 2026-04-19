#!/usr/bin/env python3
# ============================================================
# main.py — Point d'entrée principal du jeu Urban Chaos
#
# Contrôles :
#   ZQSD / Flèches  : Déplacer le personnage / tourner en voiture
#   Shift           : Courir
#   E               : Entrer/sortir d'un véhicule
#   M               : Démarrer / relancer une mission
#   Espace          : Action contextuelle (provoquer la police, etc.)
#   Echap           : Quitter
# ============================================================

import sys
import os

# Ajouter le dossier racine au path pour les imports relatifs
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame
import random
import math

from src.constants  import *
from src.camera     import Camera
from src.world      import World
from src.player     import Player
from src.vehicle    import Vehicle, CAR_COLORS
from src.npc        import Pedestrian, AICar, PoliceOfficer
from src.missions   import MissionManager
from src.hud        import HUD


# ──────────────────────────────────────────────────────────────────────
class Game:
    """Classe principale qui orchestre tout le jeu."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock  = pygame.time.Clock()

        # Objets principaux
        self.world   = World()
        self.camera  = Camera()
        self.hud     = HUD()
        self.mission = MissionManager()

        # Zones solides du monde (bâtiments)
        self.solid_rects = self.world.all_solid_rects()

        # Joueur
        self.player = Player(1600, 1600)

        # Véhicules en ville (garés ou conduits par l'IA)
        self.vehicles = self._spawn_vehicles(10)

        # IA : piétons
        self.pedestrians = self._spawn_pedestrians(NUM_PEDESTRIANS)

        # IA : voitures sur les routes
        self.ai_cars = self._spawn_ai_cars(NUM_AI_CARS)

        # Police : 4 agents en patrouille
        self.police = self._spawn_police(4)

        # Système de wanted (0.0 → 5.0)
        self.wanted = 0.0

        # Démarrer la première mission
        self.mission.start_mission(1)

        # Overlay de bienvenue
        self.show_intro = True
        self.intro_timer = 300

        # Particules (petites explosions de collision)
        self.particles = []

    # ── Spawn helpers ──────────────────────────────────────────────────
    def _spawn_vehicles(self, count):
        veh = []
        rng = random.Random(99)
        for i in range(count):
            x, y = self.world.get_spawn_on_road(rng)
            color = rng.choice(CAR_COLORS)
            v = Vehicle(x, y, color, rng.choice([0, 90, 180, 270]))
            veh.append(v)
        return veh

    def _spawn_pedestrians(self, count):
        peds = []
        rng  = random.Random(11)
        for _ in range(count):
            x, y = self.world.get_spawn_on_road(rng)
            peds.append(Pedestrian(x, y))
        return peds

    def _spawn_ai_cars(self, count):
        cars = []
        rng  = random.Random(77)
        for _ in range(count):
            x, y = self.world.get_spawn_on_road(rng)
            cars.append(AICar(x, y, self.world))
        return cars

    def _spawn_police(self, count):
        cops = []
        positions = [(600, 600), (2600, 600), (600, 2600), (2600, 2600)]
        for i in range(count):
            x, y = positions[i % len(positions)]
            cops.append(PoliceOfficer(x + random.randint(-50, 50),
                                      y + random.randint(-50, 50)))
        return cops

    # ── Boucle principale ──────────────────────────────────────────────
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS)

            # ── Événements ─────────────────────────────────────────────
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    if event.key == pygame.K_e:
                        self._handle_vehicle_interaction()
                    if event.key == pygame.K_m:
                        nxt = self.mission.next_available_mission()
                        if nxt:
                            self.mission.start_mission(nxt)
                    if event.key == pygame.K_SPACE:
                        self._player_action()
                    if event.key == pygame.K_r:
                        # Réinitialiser la wanted
                        self.wanted = 0.0

            # ── Update ─────────────────────────────────────────────────
            keys = pygame.key.get_pressed()
            self.player.update(keys, self.solid_rects)
            self.camera.update(self.player.x, self.player.y)

            # Missions
            self.mission.update(self.player.pos)

            # Piétons
            for ped in self.pedestrians:
                flee = self.wanted > 1.0
                ped.set_flee(flee)
                ped.update(self.solid_rects)

            # Voitures IA
            for car in self.ai_cars:
                car.update(self.solid_rects, self.player.pos)

            # Police
            for cop in self.police:
                cop.update(self.player.pos, self.wanted, self.solid_rects)

            # Wanted decay
            if self.wanted > 0:
                self.wanted = max(0, self.wanted - WANTED_DECAY)

            # Collision joueur vs police
            self._check_police_collision()

            # Collision voitures IA vs piétons (simple)
            self._check_ai_pedestrian_collision()

            # Particules
            self._update_particles()

            # Intro
            if self.show_intro:
                self.intro_timer -= 1
                if self.intro_timer <= 0:
                    self.show_intro = False

            # ── Rendu ──────────────────────────────────────────────────
            self._draw()

        pygame.quit()
        sys.exit()

    # ── Rendu ─────────────────────────────────────────────────────────
    def _draw(self):
        # Zone jeu (au-dessus du HUD)
        game_surf = pygame.Surface((SCREEN_W, SCREEN_H - HUD_H))

        # Monde
        self.world.draw(game_surf, self.camera)

        # Marqueurs de mission
        self.mission.draw_world(game_surf, self.camera)

        # Véhicules garés
        for v in self.vehicles:
            if self.camera.visible(v.rect):
                v.draw(game_surf, self.camera)

        # Voitures IA
        for car in self.ai_cars:
            if self.camera.visible(car.veh.rect):
                car.draw(game_surf, self.camera)

        # Piétons
        for ped in self.pedestrians:
            pr = pygame.Rect(ped.x - 20, ped.y - 20, 40, 40)
            if self.camera.visible(pr):
                ped.draw(game_surf, self.camera)

        # Police
        for cop in self.police:
            cr = pygame.Rect(cop.x - 20, cop.y - 20, 40, 40)
            if self.camera.visible(cr):
                cop.draw(game_surf, self.camera)

        # Joueur
        self.player.draw(game_surf, self.camera)

        # Particules
        self._draw_particles(game_surf)

        # Zone de proximité véhicule (indication d'interaction)
        if not self.player.vehicle:
            nearby = self._find_nearby_vehicle()
            if nearby:
                sx, sy = self.camera.apply(nearby.x, nearby.y)
                pygame.draw.circle(game_surf, C_WHITE, (int(sx), int(sy)), 36, 2)
                font = pygame.font.SysFont("monospace", 12)
                t = font.render("[E] Entrer", True, C_WHITE)
                game_surf.blit(t, (int(sx) - t.get_width() // 2, int(sy) - 44))

        # Blit sur l'écran principal
        self.screen.blit(game_surf, (0, 0))

        # HUD
        self.hud.draw(self.screen, self.player, self.world, self.pedestrians,
                      self.ai_cars, self.police, self.wanted,
                      self.vehicles + [c.veh for c in self.ai_cars], self.camera)
        self.mission.draw_hud(self.screen)

        # Écran d'intro
        if self.show_intro:
            self._draw_intro()

        pygame.display.flip()

    # ── Interactions ──────────────────────────────────────────────────
    def _find_nearby_vehicle(self, radius=50):
        """Trouve le véhicule le plus proche dans un rayon donné."""
        pp = self.player.pos
        best = None
        best_d = radius
        for v in self.vehicles:
            d = pp.distance_to(v.pos)
            if d < best_d and v.driver is None:
                best_d = d
                best = v
        # Véhicules IA aussi
        for car in self.ai_cars:
            d = pp.distance_to(car.veh.pos)
            if d < best_d and car.veh.driver is None:
                best_d = d
                best = car.veh
        return best

    def _handle_vehicle_interaction(self):
        """Entrée ou sortie de véhicule."""
        if self.player.vehicle:
            self.player.exit_vehicle()
        else:
            nearby = self._find_nearby_vehicle()
            if nearby:
                # Voler un véhicule = +1 wanted
                if nearby not in self.vehicles:
                    self.wanted = min(WANTED_MAX, self.wanted + 1.0)
                    self.mission.notify("Véhicule volé ! La police est alertée.", C_RED)
                self.player.enter_vehicle(nearby)

    def _player_action(self):
        """Action contextuelle : klaxon, provocation police…"""
        if self.player.vehicle:
            # Klaxonner depuis la voiture : +0.3 wanted
            self.wanted = min(WANTED_MAX, self.wanted + 0.3)
            self.mission.notify("HONK! Attention à la police !", C_ORANGE, 60)
        else:
            # Provoquer les passants
            self.wanted = min(WANTED_MAX, self.wanted + 0.5)
            self._spawn_particles(self.player.x, self.player.y, C_ORANGE, 6)

    def _check_police_collision(self):
        """Si un policier touche le joueur, réduire la santé."""
        for cop in self.police:
            if cop.chasing:
                d = math.hypot(self.player.x - cop.x, self.player.y - cop.y)
                if d < POLICE_SIZE + PLAYER_SIZE + 4:
                    self.player.health = max(0, self.player.health - 0.5)
                    if self.player.health <= 0:
                        self._respawn_player()

    def _check_ai_pedestrian_collision(self):
        """Voitures IA vs piétons : particules visuelles."""
        for car in self.ai_cars:
            for ped in self.pedestrians:
                d = math.hypot(car.veh.x - ped.x, car.veh.y - ped.y)
                if d < 20 and abs(car.veh.speed) > 1:
                    self._spawn_particles(ped.x, ped.y, C_ORANGE, 3)

    def _respawn_player(self):
        """Réapparition du joueur après mort."""
        if self.player.vehicle:
            self.player.exit_vehicle()
        self.player.x      = 1600
        self.player.y      = 1600
        self.player.health = 100
        self.wanted        = 0
        self.mission.notify("Mort ! Réapparition...", C_RED)

    # ── Particules ────────────────────────────────────────────────────
    def _spawn_particles(self, x, y, color, count=5):
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1, 4)
            self.particles.append({
                "x": x, "y": y,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "life": random.randint(20, 40),
                "color": color,
                "size": random.randint(2, 5),
            })

    def _update_particles(self):
        for p in self.particles:
            p["x"]    += p["vx"]
            p["y"]    += p["vy"]
            p["life"] -= 1
            p["size"]  = max(1, p["size"] - 0.05)
        self.particles = [p for p in self.particles if p["life"] > 0]

    def _draw_particles(self, surface):
        for p in self.particles:
            sx, sy = self.camera.apply(p["x"], p["y"])
            alpha  = max(0, min(255, p["life"] * 6))
            col    = p["color"]
            pygame.draw.circle(surface, col, (int(sx), int(sy)), int(p["size"]))

    # ── Écran intro ───────────────────────────────────────────────────
    def _draw_intro(self):
        alpha = min(255, self.intro_timer * 2)
        ov = pygame.Surface((SCREEN_W, SCREEN_H - HUD_H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, min(180, alpha)))
        self.screen.blit(ov, (0, 0))

        font_title = pygame.font.SysFont("monospace", 48, bold=True)
        font_sub   = pygame.font.SysFont("monospace", 18)
        font_ctrl  = pygame.font.SysFont("monospace", 14)

        t1 = font_title.render("URBAN CHAOS", True, C_YELLOW)
        t2 = font_sub.render("Un monde ouvert tout à toi", True, C_WHITE)
        t3 = font_ctrl.render("ZQSD / Flèches : Bouger   |   E : Entrer véhicule", True, C_GREY)
        t4 = font_ctrl.render("Shift : Courir   |   M : Mission   |   Espace : Action   |   Echap : Quitter", True, C_GREY)
        t5 = font_ctrl.render("Appuie sur n'importe quelle touche pour commencer", True, C_YELLOW)

        cx = SCREEN_W // 2
        cy = (SCREEN_H - HUD_H) // 2

        self.screen.blit(t1, (cx - t1.get_width() // 2, cy - 80))
        self.screen.blit(t2, (cx - t2.get_width() // 2, cy - 20))
        self.screen.blit(t3, (cx - t3.get_width() // 2, cy + 30))
        self.screen.blit(t4, (cx - t4.get_width() // 2, cy + 52))

        tick = pygame.time.get_ticks() // 500 % 2
        if tick:
            self.screen.blit(t5, (cx - t5.get_width() // 2, cy + 90))


# ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    game = Game()
    game.run()
