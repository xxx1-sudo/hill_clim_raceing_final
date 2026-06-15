"""
collectibles.py – Münzen und Kraftstoff-Kanister
"""
import pygame
import math
import random


class Coin:
    RADIUS = 12

    def __init__(self, x, terrain):
        self.x      = float(x)
        self.y      = float(terrain.get_height_at(x)) - 35
        self.active = True
        self.anim   = random.uniform(0, math.pi * 2)

    def update(self, dt):
        self.anim += dt * 3

    def draw(self, screen, camera_x):
        if not self.active:
            return
        sx = int(self.x - camera_x)
        sy = int(self.y + math.sin(self.anim) * 5)
        pygame.draw.circle(screen, (200, 150, 0), (sx, sy), self.RADIUS)
        pygame.draw.circle(screen, (255, 215, 0), (sx, sy), self.RADIUS - 2)
        pygame.draw.circle(screen, (255, 240, 100), (sx - 3, sy - 3), 4)
        font = pygame.font.SysFont("Arial", 12, bold=True)
        screen.blit(font.render("$", True, (120, 80, 0)), (sx - 4, sy - 7))

    def get_rect(self):
        return pygame.Rect(self.x - self.RADIUS, self.y - self.RADIUS,
                           self.RADIUS * 2, self.RADIUS * 2)


class FuelCan:
    WIDTH  = 28
    HEIGHT = 36

    def __init__(self, x, terrain):
        self.x      = float(x)
        self.y      = float(terrain.get_height_at(x)) - self.HEIGHT // 2 - 5
        self.active = True
        self.glow   = 0.0

    def update(self, dt):
        self.glow += dt * 2

    def draw(self, screen, camera_x):
        if not self.active:
            return
        sx = int(self.x - camera_x)
        sy = int(self.y)
        gr = int(abs(math.sin(self.glow)) * 15)
        if gr > 2:
            pygame.draw.circle(screen, (255, 200, 0), (sx, sy), gr + 20, 3)
        pygame.draw.rect(screen, (200, 80, 20),  (sx-12, sy-15, 24, 30), border_radius=4)
        pygame.draw.rect(screen, (240, 120, 40), (sx-10, sy-13, 20, 26), border_radius=3)
        pygame.draw.rect(screen, (150, 60, 10),  (sx-5,  sy-20, 10,  8), border_radius=2)
        pygame.draw.rect(screen, (150, 60, 10),  (sx-12, sy-18, 24,  5), border_radius=2)
        font = pygame.font.SysFont("Arial", 10, bold=True)
        screen.blit(font.render("GAS", True, (255, 255, 200)), (sx-10, sy-5))

    def get_rect(self):
        return pygame.Rect(self.x - self.WIDTH//2, self.y - self.HEIGHT//2,
                           self.WIDTH, self.HEIGHT)
