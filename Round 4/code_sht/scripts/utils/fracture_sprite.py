import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *
    
import random
import sys
import math
import time
import numpy as np

from scipy.spatial import Delaunay

from scripts.config.SETTINGS import *
from scripts.utils.CORE_FUNCS import *
from scripts.utils.polygon_crop import poly_crop

    ##############################################################################################

class FractureSprite(pygame.sprite.Sprite):
    def __init__(self, game, groups, filepath: str, pos: vec, scale=3, point_num=20):
        super().__init__(groups)
        self.game = game
        self.screen = self.game.screen

        self.image = pygame.image.load(filepath)
        self.image = pygame.transform.scale_by(self.image, scale)
        self.image.set_colorkey((28, 31, 51))
        self.shadow = pygame.mask.from_surface(self.image).to_surface(setcolor=(40, 40, 40), unsetcolor=(0, 0, 0, 0))
        self.pos = vec(pos)
        self.point_num = point_num

        self.buffer = b = 5
        self.points = np.array([
            vec(random.uniform(-b, self.image.width + b), random.uniform(-b, self.image.height + b)) for i in range(point_num)
        ] + [
            vec(-b, -b),
            vec(-b, self.image.height + b),
            vec(self.image.width + b, -b),
            vec(self.image.width + b, self.image.height + b)
        ])
        
        self.triangles = Delaunay(self.points)
        self.fractures = []
        for polygon in self.triangles.simplices:
            polygon = self.points[polygon]

            img = poly_crop(self.image, polygon)
            rect = img.get_rect()
            a = random.uniform(0, 2 * math.pi)
            vel = vec(math.cos(a), -math.sin(a)) * random.uniform(2, 4) * 8

            self.fractures.append([rect, img, vel])

        self.shatter = False

        self.draw()
        self.draw()

    def reset(self):
        self.buffer = b = 5
        self.points = np.array([
            vec(random.uniform(-b, self.image.width + b), random.uniform(-b, self.image.height + b)) for i in range(self.point_num)
        ] + [
            vec(-b, -b),
            vec(-b, self.image.height + b),
            vec(self.image.width + b, -b),
            vec(self.image.width + b, self.image.height + b)
        ])
        
        self.triangles = Delaunay(self.points)
        self.fractures = []
        for polygon in self.triangles.simplices:
            polygon = self.points[polygon]

            img = poly_crop(self.image, polygon)
            rect = img.get_rect()
            a = random.uniform(math.pi / 4, 3 * math.pi/4)
            vel = vec(0.5 * math.cos(a), -math.sin(a)) * random.uniform(2, 4) * 3

            self.fractures.append([rect, img, vel])

    def update(self):
        self.shatter = True

        self.draw()

    def draw(self):

        if self.shatter:
            for rect, fracture, vel in self.fractures:
                self.screen.blit(fracture, rect.topleft + self.pos)
                vel *= 0.995
                rect.topleft += vel
                # if rect.bottom >= HEIGHT:
                #     rect.bottom = HEIGHT
                #     vel = vec(0, -1)
        else:
            self.screen.blit(self.image, self.pos)