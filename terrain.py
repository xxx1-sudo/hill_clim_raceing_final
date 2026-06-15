"""
terrain.py - Streckengenerierung für Hill Climb Racer
"""
import pygame
import math
import random


class Terrain:
    """Generiert und zeichnet das hügelige Terrain."""

    SEGMENT_WIDTH = 40
    SCREEN_HEIGHT = 600

    def __init__(self):
        self.points = []
        self.surface_cache = {}
        self.seed = random.randint(0, 10000)
        self._generate_terrain()

    def _height_at(self, x_world):
        """Berechnet Terrainhöhe an Position x (Weltkoordinaten)."""
        # Mehrere überlagerte Sinuswellen für organisches Terrain
        h = 350
        h += math.sin(x_world * 0.005 + self.seed) * 80
        h += math.sin(x_world * 0.012 + self.seed * 1.3) * 50
        h += math.sin(x_world * 0.025 + self.seed * 0.7) * 30
        h += math.sin(x_world * 0.05 + self.seed * 2.1) * 15
        h += math.sin(x_world * 0.003 + self.seed * 0.4) * 100  # große Hügel
        return max(200, min(500, h))

    def _generate_terrain(self):
        """Generiert initiale Terrain-Punkte."""
        for i in range(200):
            x = i * self.SEGMENT_WIDTH
            y = self._height_at(x)
            self.points.append((x, y))

    def extend_if_needed(self, camera_x):
        """Erweitert Terrain bei Bedarf."""
        max_x = self.points[-1][0] if self.points else 0
        needed_x = camera_x + 1600

        while max_x < needed_x:
            max_x += self.SEGMENT_WIDTH
            y = self._height_at(max_x)
            self.points.append((max_x, y))

    def get_height_at(self, x_world):
        """Gibt Terrainhöhe an Weltposition x zurück."""
        idx = x_world / self.SEGMENT_WIDTH
        i = int(idx)
        frac = idx - i

        if i < 0:
            return self._height_at(x_world)
        if i >= len(self.points) - 1:
            return self._height_at(x_world)

        y1 = self.points[i][1]
        y2 = self.points[i + 1][1]
        return y1 + (y2 - y1) * frac

    def get_slope_at(self, x_world):
        """Gibt den Neigungswinkel des Terrains zurück (in Grad)."""
        delta = 20
        y1 = self.get_height_at(x_world - delta)
        y2 = self.get_height_at(x_world + delta)
        dx = 2 * delta
        dy = y2 - y1
        return math.degrees(math.atan2(dy, dx))

    def draw(self, screen, camera_x):
        """Zeichnet das Terrain."""
        screen_w = screen.get_width()
        screen_h = screen.get_height()

        # Terrain-Punkte im Sichtbereich sammeln
        draw_points = []
        for px, py in self.points:
            sx = px - camera_x
            if -self.SEGMENT_WIDTH <= sx <= screen_w + self.SEGMENT_WIDTH:
                draw_points.append((sx, py))

        if len(draw_points) < 2:
            return

        # Gefülltes Terrain (Erde)
        poly_points = [(draw_points[0][0], screen_h)]
        poly_points.extend(draw_points)
        poly_points.append((draw_points[-1][0], screen_h))

        # Erde (braun)
        pygame.draw.polygon(screen, (101, 67, 33), poly_points)

        # Gras-Linie oben
        pygame.draw.lines(screen, (34, 139, 34), False, draw_points, 4)

        # Hintergrund-Details (Felsen etc.)
        for i in range(0, len(draw_points) - 1, 3):
            x, y = draw_points[i]
            # Kleine Steine
            if (int(x + camera_x) // 40) % 7 == 0:
                pygame.draw.circle(screen, (90, 90, 90), (int(x), int(y - 5)), 6)
