import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *
    
import random
import sys
import math
import time
import numpy as np

from scripts.config.SETTINGS import *
from scripts.utils.CORE_FUNCS import *

    ##############################################################################################

def catmull_rom_spline(p0, p1, p2, p3, t):
    """Computes the point on a Catmull-Rom spline for parameter t."""

    t2 = t * t
    t3 = t2 * t

    x = 0.5 * (
        2 * p1[0]
        + (-p0[0] + p2[0]) * t
        + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
        + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
    )

    y = 0.5 * (
        2 * p1[1]
        + (-p0[1] + p2[1]) * t
        + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
        + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
    )

    return (x, y)

def draw_catmull_rom_polygon(surface, points, color, width=0, steps=100, extra_points = []):
    if len(points) < 4:
        return
    
    to_draw = []
    for i in range(1, len(points) - 2):
        p0, p1, p2, p3 = points[i - 1], points[i], points[i + 1], points[i + 2]

        for j in range(steps):
            t1 = j / steps
            t2 = (j + 1) / steps
            point1 = catmull_rom_spline(p0, p1, p2, p3, t1)
            to_draw.append(point1)
        to_draw.append(catmull_rom_spline(p0, p1, p2, p3, t2))
    pygame.draw.polygon(surface, color, to_draw + extra_points, width)

class Macrophage(pygame.sprite.Sprite):
    def __init__(self, game, groups, pos=vec(SIZE)/2, size=200 * 1.6, col=(0, 255, 229), nucleus=False):
        super().__init__(groups)
        self.game = game
        self.window = self.game.screen
        self.screen = pygame.Surface((size * 2 + 20, size * 2 + 20), pygame.SRCALPHA)
        self.screen.set_colorkey((0, 0, 0))

        self.size = size
        self.col = col
        self.pos = pos
        self.n = int(36 * 1.5 * (size / (200 * 1.6))) 
        self.points = [size * vec(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in np.linspace(0, 360, self.n)[:-1]]
        self.og = [p.copy() for p in self.points]
        
        self.nucleus = nucleus
        self.sin_timer = Timer(FPS, 1)
        self.current_i = random.randint(0, self.n - 3)

        self.dist_buffer = 10 * (size / (200 * 1.6))

    def move(self):
        for i in range(len(self.points)):
            p = self.points[i]
            p += vec(random.uniform(-1, 1), random.uniform(-1, 1)) * random.uniform(0, 2) * (self.size / (200 * 1.6))
            if (v := (self.og[i] - p)).magnitude() > self.dist_buffer:
                p += v.normalize() * random.uniform(0, 5)

            for j in range(len(self.points)):
                if i != j:
                    q = self.points[j]
                    if (v := (p - q)).magnitude() < 10:
                        p += v.normalize() * 2
                        q -= v.normalize() * 2

        # if not self.nucleus:
        #     self.sin_timer.update()
        #     if self.sin_timer.finished:
        #         self.sin_timer.reset()      
        #         self.current_i = random.randint(2, self.n - 3)

        #     p = self.points[self.current_i]
        #     p += (vec(self.size, self.size) / 2 - p).normalize() * random.uniform(0, 10) * 0.8
        #     p = self.points[self.current_i - 1]
        #     p += (vec(self.size, self.size) / 2 - p).normalize() * random.uniform(0, 5) * 0.8
        #     p = self.points[self.current_i + 1]
        #     p += (vec(self.size, self.size) / 2 - p).normalize() * random.uniform(0, 5) * 0.8


    def update(self):
        self.move()
        self.draw()

    def draw(self):
        offset = -vec(self.size, self.size)
        self.screen.fill((0, 0, 0))
        # pygame.draw.polygon(self.screen, (0, 255, 0), self.points, 2)
        if pygame.key.get_pressed()[pygame.K_SPACE]:
            for p in self.points:
                pygame.draw.circle(self.screen, (255, 0, 0), p - offset, 5)

        off = self.screen.get_rect(center=self.pos).topleft + vec(5, 5)
        draw_catmull_rom_polygon(self.window, [p - offset + off - self.game.offset for p in self.points], (10, 11, 19), 0, extra_points=[self.points[-1] - offset + off - self.game.offset, self.points[0] - offset + off - self.game.offset], steps=10)
        draw_catmull_rom_polygon(self.screen, [p - offset for p in self.points], self.col, 0, extra_points=[self.points[-1] - offset, self.points[0] - offset], steps=10)
        self.screen.set_alpha(160)
        # pygame.draw.circle(self.screen, (255, 128, 0), vec(self.size, self.size) / 2, 5)
        # pygame.draw.line(self.screen, (255, 128, 0), vec(self.size, self.size) / 2, self.points[self.current_i], 2)
        self.window.blit(self.screen, self.screen.get_rect(center=self.pos - self.game.offset))