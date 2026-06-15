"""
hud.py – HUD und Game-Over-Bildschirm
"""
import pygame
import sys


class HUD:
    def __init__(self, sw, sh):
        self.sw = sw
        self.sh = sh
        self.font_l = pygame.font.SysFont("Arial", 26, bold=True)
        self.font_s = pygame.font.SysFont("Arial", 14)
        self.disp_score = 0
        self.disp_coins = 0
        self.disp_dist  = 0
        self.coin_flash = 0.0

    def trigger_coin(self):
        self.coin_flash = 0.5

    def update(self, dt, score, coins, distance):
        self.disp_score += (score    - self.disp_score) * min(1, dt * 8)
        self.disp_coins += (coins    - self.disp_coins) * min(1, dt * 8)
        self.disp_dist  += (distance - self.disp_dist)  * min(1, dt * 8)
        self.coin_flash  = max(0, self.coin_flash - dt)

    def draw(self, screen):
        panel = pygame.Surface((self.sw, 50), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 120))
        screen.blit(panel, (0, 0))

        score_surf = self.font_l.render(f"Punkte: {int(self.disp_score)}", True, (255, 230, 80))
        screen.blit(score_surf, (20, 8))

        coin_color = (255, 215, 0) if self.coin_flash > 0 else (200, 170, 0)
        coin_surf  = self.font_l.render(f"Münzen: {int(self.disp_coins)}", True, coin_color)
        screen.blit(coin_surf, (280, 8))

        dist_surf = self.font_l.render(f"Strecke: {int(self.disp_dist)}m", True, (150, 220, 255))
        screen.blit(dist_surf, (520, 8))

        ctrl = self.font_s.render("E = Gas   Q = Rückwärts", True, (180, 180, 180))
        screen.blit(ctrl, (self.sw - 220, self.sh - 30))


class GameOverScreen:
    def __init__(self, sw, sh):
        self.sw    = sw
        self.sh    = sh
        self.alpha = 0.0
        self.ft    = pygame.font.SysFont("Arial", 64, bold=True)
        self.fm    = pygame.font.SysFont("Arial", 26, bold=True)
        self.fs    = pygame.font.SysFont("Arial", 20)

    def update(self, dt):
        self.alpha = min(255, self.alpha + dt * 200)

    def draw(self, screen, reason, score, coins, distance):
        ov = pygame.Surface((self.sw, self.sh), pygame.SRCALPHA)
        ov.fill((0, 0, 0, int(self.alpha * 0.7)))
        screen.blit(ov, (0, 0))
        if self.alpha < 50:
            return

        cx, cy = self.sw // 2, self.sh // 2
        panel = pygame.Surface((480, 300), pygame.SRCALPHA)
        panel.fill((20, 10, 10, 220))
        pygame.draw.rect(panel, (180, 40, 40), (0, 0, 480, 300), 3, border_radius=12)
        screen.blit(panel, (cx - 240, cy - 150))

        t = self.ft.render("GAME OVER", True, (220, 50, 50))
        screen.blit(t, (cx - t.get_width()//2, cy - 135))

        r = self.fm.render(reason, True, (255, 180, 100))
        screen.blit(r, (cx - r.get_width()//2, cy - 70))

        for i, txt in enumerate([f"Punkte:  {score}",
                                   f"Münzen:  {coins}",
                                   f"Strecke: {int(distance)} m"]):
            s = self.fs.render(txt, True, (220, 220, 220))
            screen.blit(s, (cx - 90, cy - 15 + i * 32))

        restart = self.fm.render("R = Neustart     ESC = Beenden", True, (150, 200, 255))
        screen.blit(restart, (cx - restart.get_width()//2, cy + 115))
