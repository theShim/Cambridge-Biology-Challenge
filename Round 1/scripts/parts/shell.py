import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *
    
import math
import numpy as np
import random

from scripts.utils.CORE_FUNCS import vec
from scripts.config.SETTINGS import WIDTH, HEIGHT, FPS

    ##############################################################################################

class Shell(pygame.sprite.Sprite):
    def __init__(self, game, groups, pos, initial_t = 0):
        super().__init__(groups)
        self.game = game
        self.screen = self.game.screen

        self.pos = pos
        self.t = initial_t
        self.final_t = 6.7 * math.pi
        self.rot = random.uniform(0, math.pi)
        self.size = 2
        self.n = [0 for i in range(12)]

    def update(self):
        if self.t < self.final_t:
            self.t += 0.1
        else:
            self.t = self.final_t

        screen_pos = self.pos - self.game.offset
        r = pygame.Rect(0, 0, 100, 100)
        r.center = screen_pos
        if pygame.Rect(0, 0, WIDTH, HEIGHT).colliderect(r):
            self.draw()

        keys_ = pygame.key.get_just_pressed()
        if keys_[pygame.K_r]:
            self.n = [0 for i in range(12)]
            self.t = 0

    def draw(self):
        t_values = np.arange(0, self.t, 0.025) 
        x_points = self.pos.x + self.size * t_values * np.cos(t_values + self.rot) - self.game.offset[0]
        y_points = self.pos.y + self.size * t_values * np.sin(t_values + self.rot) - self.game.offset[1]
        points = np.column_stack((x_points, y_points))
        try:
            pygame.draw.lines(self.screen, (239, 247, 247), False, points.tolist(), 2)
        except:
            return

        for n, a in enumerate([i + 6.7 for i in range(-3, 9)]):
            if a > self.t - 2 * math.pi:
                break

            self.n[n] += 0.1
            self.n[n] = min(1, self.n[n])

            p1 = [self.pos.x + self.size * a * math.cos(a + self.rot), self.pos.y + self.size * a * math.sin(a + self.rot)]
            p2 = [self.pos.x + self.size * (a + 2 * math.pi) * math.cos((a + 2 * math.pi + self.rot)), self.pos.y + self.size * (a + 2 * math.pi) * math.sin((a + 2 * math.pi + self.rot))]
            p = vec(p1).lerp(p2, self.n[n])
            pygame.draw.line(self.screen, (239, 247, 247), p1 - self.game.offset, p - self.game.offset, 2)