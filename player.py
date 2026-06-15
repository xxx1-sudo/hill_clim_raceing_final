"""
player.py – Spieler-Auto mit eigenem Bild (car.png)
"""
import pygame
import math
import os


class Player:
    MAX_SPEED     = 400
    ACCELERATION  = 220
    BRAKE_FORCE   = 320
    GRAVITY       = 600
    WHEEL_RADIUS  = 18
    FUEL_CAPACITY = 40.0
    FUEL_CONSUME  = 3.5
    FUEL_IDLE     = 0.5

    CAR_W = 160
    CAR_H = None  # wird proportional berechnet

    def __init__(self, x, y, terrain):
        self.x       = float(x)
        self.y       = float(y)
        self.terrain = terrain

        self.vel_x       = 0.0
        self.vel_y       = 0.0
        self.angle       = 0.0
        self.angular_vel = 0.0

        self.fuel         = self.FUEL_CAPACITY
        self.is_dead      = False
        self.death_reason = ""
        self.flip_timer   = 0.0
        self.distance     = 0.0
        self.facing_right = True
        self.pickup_radius = 40

        # Bild laden
        img_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "car.png")
        try:
            raw = pygame.image.load(img_path)
            if pygame.display.get_init():
                raw = raw.convert_alpha()
            orig_w, orig_h = raw.get_size()
            target_w = 160
            target_h = int(orig_h * target_w / orig_w)
            self.car_img = pygame.transform.smoothscale(raw, (target_w, target_h))
            print(f"[Player] car.png geladen: {target_w}x{target_h}")
        except Exception as e:
            print(f"[Player] Bild-Fehler: {e} – benutze Fallback")
            self.car_img = pygame.Surface((160, 60), pygame.SRCALPHA)
            self.car_img.fill((40, 40, 180))
            pygame.draw.rect(self.car_img, (80, 80, 220), (0, 0, 160, 60), 2)

        self.car_img_flip = pygame.transform.flip(self.car_img, True, False)

        # Tatsächliche Größe nach Skalierung
        self.CAR_W = self.car_img.get_width()
        self.CAR_H = self.car_img.get_height()

        self.wheel_offsets = [(36, self.CAR_H // 2 - 5), (-32, self.CAR_H // 2 - 5)]

    def update(self, dt, keys):
        if self.is_dead:
            return

        gas     = keys[pygame.K_e]
        reverse = keys[pygame.K_q]

        if gas:
            self.fuel -= self.FUEL_CONSUME * dt
        else:
            self.fuel -= self.FUEL_IDLE * dt
        self.fuel = max(0.0, self.fuel)
        if self.fuel <= 0:
            self.is_dead = True
            self.death_reason = "Kraftstoff leer!"
            return

        slope_deg = self.terrain.get_slope_at(self.x)
        slope_rad = math.radians(slope_deg)

        if gas:
            self.vel_x += self.ACCELERATION * dt
        if reverse:
            self.vel_x -= self.BRAKE_FORCE * dt

        self.vel_x -= math.sin(slope_rad) * self.GRAVITY * 0.3 * dt

        if not gas and not reverse:
            self.vel_x *= (1 - 2.5 * dt)

        self.vel_x = max(-self.MAX_SPEED * 0.4, min(self.MAX_SPEED, self.vel_x))

        if self.vel_x > 10:
            self.facing_right = True
        elif self.vel_x < -10:
            self.facing_right = False

        # self.y = Mittelpunkt des Autos; Unterkante des Bildes auf terrain_y legen
        # CAR_H * 0.75 statt // 2 weil das Bild oben viel Leerraum hat
        terrain_y = self.terrain.get_height_at(self.x)
        ground_y  = terrain_y - int(self.CAR_H * 0.25)

        if self.y < ground_y:
            self.vel_y += self.GRAVITY * dt
        else:
            self.y = ground_y
            if self.vel_y > 200:
                self.angular_vel += self.vel_y * 0.04
            self.vel_y = min(0, self.vel_y)

        self.x += self.vel_x * dt
        self.y += self.vel_y * dt
        self.x = max(0, self.x)

        if self.vel_x > 0:
            self.distance += self.vel_x * dt

        target_angle = slope_deg * 0.7
        self.angular_vel += (target_angle - self.angle) * 5 * dt
        self.angular_vel *= (1 - 6 * dt)
        self.angle += self.angular_vel * dt

        abs_angle = abs(self.angle) % 360
        if abs_angle > 180:
            abs_angle = 360 - abs_angle
        if abs_angle > 100:
            self.flip_timer += dt
            if self.flip_timer > 0.8:
                self.is_dead = True
                self.death_reason = "Auto überschlagen!"
        else:
            self.flip_timer = max(0, self.flip_timer - dt)

        self.terrain.extend_if_needed(self.x)

    def draw(self, screen, camera_x):
        # self.y = Mittelpunkt des Autos in Weltkoordinaten (== screen-y, da kein separates scroll-y)
        sx = int(self.x - camera_x)
        sy = int(self.y)

        angle_rad = math.radians(self.angle)

        # Auto-Bild zentriert auf (sx, sy)
        img = self.car_img if self.facing_right else self.car_img_flip
        rotated = pygame.transform.rotate(img, -self.angle)
        rect = rotated.get_rect(center=(sx, sy))
        screen.blit(rotated, rect)

        self._draw_hud(screen)

    def _draw_hud(self, screen):
        font = pygame.font.SysFont("Arial", 14, bold=True)
        tx, ty, tw, th = 20, screen.get_height() - 50, 200, 22
        pygame.draw.rect(screen, (40, 40, 40), (tx-2, ty-2, tw+4, th+4), border_radius=5)
        pygame.draw.rect(screen, (20, 20, 20), (tx, ty, tw, th), border_radius=4)
        ratio = self.fuel / self.FUEL_CAPACITY
        fw    = int(tw * ratio)
        color = (50,200,50) if ratio > 0.5 else (220,180,0) if ratio > 0.25 else (220,50,50)
        if fw > 0:
            pygame.draw.rect(screen, color, (tx, ty, fw, th), border_radius=4)
        screen.blit(font.render(f"TANK  {int(ratio*100)}%", True, (255,255,255)), (tx+5, ty+4))

    @property
    def rect(self):
        return pygame.Rect(self.x - self.CAR_W//2, self.y - self.CAR_H//2, self.CAR_W, self.CAR_H)