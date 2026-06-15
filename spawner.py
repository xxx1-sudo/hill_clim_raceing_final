"""
spawner.py – Spawnt Münzen und Kanister (keine Monster)
"""
import random
from collectibles import Coin, FuelCan


class Spawner:
    def __init__(self, terrain):
        self.terrain        = terrain
        self.last_coin_x    = 200
        self.last_fuel_x    = 800

        self.coin_min  = 400
        self.coin_max  = 700
        self.fuel_min  = 1500
        self.fuel_max  = 2500

        self.next_coin = random.randint(self.coin_min, self.coin_max)
        self.next_fuel = random.randint(self.fuel_min, self.fuel_max)

    def update(self, player_x, coins, fuel_cans):
        spawn_x = player_x + 900

        if spawn_x > self.last_coin_x + self.next_coin:
            for i in range(random.randint(1, 3)):
                cx = spawn_x + i * 55 + random.randint(-20, 20)
                coins.append(Coin(cx, self.terrain))
            self.last_coin_x = spawn_x
            self.next_coin   = random.randint(self.coin_min, self.coin_max)

        if spawn_x > self.last_fuel_x + self.next_fuel:
            fuel_cans.append(FuelCan(spawn_x, self.terrain))
            self.last_fuel_x = spawn_x
            self.next_fuel   = random.randint(self.fuel_min, self.fuel_max)

    def cleanup(self, player_x, coins, fuel_cans):
        cutoff = player_x - 600
        coins[:]     = [c for c in coins     if c.x > cutoff]
        fuel_cans[:] = [f for f in fuel_cans if f.x > cutoff]
