"""
game.py – Haupt-Spielklasse (ohne Monster/Waffen)
"""
import pygame
import math
import random
import sys
from terrain      import Terrain
from player       import Player
from collectibles import Coin, FuelCan
from spawner      import Spawner
from hud          import HUD, GameOverScreen
from db           import save_highscore


class ParticleEffect:
    def __init__(self, x, y, color, count=10):
        self.particles = []
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(60, 180)
            life  = random.uniform(0.3, 0.7)
            self.particles.append({
                'x': x, 'y': y,
                'vx': math.cos(angle)*speed,
                'vy': math.sin(angle)*speed - 40,
                'life': life, 'max_life': life,
                'r': random.randint(3, 7),
            })
        self.color  = color
        self.active = True

    def update(self, dt):
        for p in self.particles:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['vy'] += 280 * dt
            p['life'] -= dt
        self.particles = [p for p in self.particles if p['life'] > 0]
        if not self.particles:
            self.active = False

    def draw(self, screen, camera_x):
        for p in self.particles:
            a  = p['life'] / p['max_life']
            c  = tuple(int(ch * a) for ch in self.color)
            sx = int(p['x'] - camera_x)
            sy = int(p['y'])
            if 0 <= sx <= screen.get_width():
                pygame.draw.circle(screen, c, (sx, sy), p['r'])


class Game:
    STATE_PLAYING  = "playing"
    STATE_GAMEOVER = "gameover"

    def __init__(self, screen):
        self.screen   = screen
        self.screen_w = screen.get_width()
        self.screen_h = screen.get_height()
        self._init()

    def _init(self):
        self.terrain = Terrain()

        # start_y = Mittelpunkt des Autos (terrain_y - halbe Autohöhe ~40px)
        start_terrain_y = self.terrain.get_height_at(200)
        start_y         = start_terrain_y - 40

        self.player    = Player(200, start_y, self.terrain)

        self.coins     = []
        self.fuel_cans = []
        self.effects   = []

        self.spawner         = Spawner(self.terrain)
        self.hud             = HUD(self.screen_w, self.screen_h)
        self.gameover_screen = GameOverScreen(self.screen_w, self.screen_h)

        self.score      = 0
        self.coin_count = 0
        self.camera_x   = 0.0
        self.state      = self.STATE_PLAYING
        self.last_score_dist = 0
        self._score_saved    = False  # Verhindert doppeltes Speichern

        self.clouds = [
            (random.randint(0, 2000), random.randint(40, 180),
             random.randint(70, 130), random.randint(30, 55))
            for _ in range(15)
        ]

    # ---- Events ----
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.state == self.STATE_GAMEOVER:
                if event.key == pygame.K_r:
                    self._init()
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

    # ---- Update ----
    def update(self, dt):
        if self.state == self.STATE_GAMEOVER:
            self.gameover_screen.update(dt)
            return

        keys = pygame.key.get_pressed()
        self.player.update(dt, keys)

        # Punkte pro Meter
        dist_m = int(self.player.distance / 100)
        if dist_m > self.last_score_dist:
            self.score += dist_m - self.last_score_dist
            self.last_score_dist = dist_m

        # Kamera
        target = self.player.x - self.screen_w * 0.35
        self.camera_x += (target - self.camera_x) * min(1, dt * 4)
        self.camera_x = max(0, self.camera_x)

        # Spawner
        self.spawner.update(self.player.x, self.coins, self.fuel_cans)
        self.spawner.cleanup(self.player.x, self.coins, self.fuel_cans)

        # Münzen
        for c in self.coins:
            if c.active:
                c.update(dt)
                if (abs(c.x - self.player.x) < self.player.pickup_radius and
                        abs(c.y - self.player.y) < self.player.pickup_radius):
                    c.active = False
                    self.coin_count += 1
                    self.score += 5
                    self.hud.trigger_coin()
                    self.effects.append(ParticleEffect(c.x, c.y, (255, 215, 0), 8))
        self.coins = [c for c in self.coins if c.active]

        # Kanister
        for f in self.fuel_cans:
            if f.active:
                f.update(dt)
                if (abs(f.x - self.player.x) < self.player.pickup_radius + 10 and
                        abs(f.y - self.player.y) < self.player.pickup_radius + 10):
                    f.active = False
                    self.player.fuel = self.player.FUEL_CAPACITY
                    self.effects.append(ParticleEffect(f.x, f.y, (50, 200, 50), 14))
        self.fuel_cans = [f for f in self.fuel_cans if f.active]

        # Partikel
        for e in self.effects:
            e.update(dt)
        self.effects = [e for e in self.effects if e.active]

        # HUD
        self.hud.update(dt, self.score, self.coin_count, self.player.distance / 100)

        # Game Over – Score einmalig in DB speichern
        if self.player.is_dead:
            if not self._score_saved:
                save_highscore(self.score, self.coin_count, self.player.distance / 100)
                self._score_saved = True
            self.state = self.STATE_GAMEOVER

    # ---- Draw ----
    def draw(self):
        self.screen.fill((100, 160, 220))
        self._draw_clouds()
        self.terrain.draw(self.screen, self.camera_x)

        for f in self.fuel_cans:
            f.draw(self.screen, self.camera_x)
        for c in self.coins:
            c.draw(self.screen, self.camera_x)
        for e in self.effects:
            e.draw(self.screen, self.camera_x)

        self.player.draw(self.screen, self.camera_x)
        self.hud.draw(self.screen)

        if self.state == self.STATE_GAMEOVER:
            self.gameover_screen.draw(
                self.screen,
                self.player.death_reason,
                self.score,
                self.coin_count,
                self.player.distance / 100,
            )

    def _draw_clouds(self):
        for cx, cy, cw, ch in self.clouds:
            sx = int(cx - self.camera_x * 0.2) % (self.screen_w + 200) - 100
            pygame.draw.ellipse(self.screen, (255, 255, 255), (sx, cy, cw, ch))
            pygame.draw.ellipse(self.screen, (255, 255, 255), (sx + cw//3, cy - ch//3, cw*2//3, ch))