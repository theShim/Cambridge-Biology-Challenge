import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *
    
import random
import sys
import math
import time
import numpy as np

from scripts.particles.wisp import Wisp_Particle

from scripts.config.SETTINGS import *
from scripts.utils.CORE_FUNCS import *

    ##############################################################################################

class AttackSpore(pygame.sprite.Sprite):
    def __init__(self, game, groups, col=0):
        super().__init__(groups)
        self.game = game
        self.screen = self.game.screen

        self.size = random.randint(40, 80) // 2
        self.surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        c = [[(0, 255, 0, 128), (17, 159, 34)], [(255, 0, 0, 192), (159, 17, 34)], [(242, 255, 0, 192), (203, 187, 9)]][col]
        self.col = c[0][:-1]
        pygame.draw.circle(self.surf, c[0], (self.size/2, self.size/2), self.size/2)
        pygame.draw.circle(self.surf, c[1], (self.size/2, self.size/2), self.size/2, 3)
        self.pos = vec(-40, random.uniform(80, HEIGHT - 80))
        self.vel = vec(random.uniform(2, 4), 0)
        self.stage = 0
        self.duped = 0

        self.wisper = Timer(32, 1)
        for i in range(random.randint(0, 16)):
            self.wisper.update()

        self.edema_delay = Timer(140, 1)

    def update(self):
        f = True
        if self.stage == 0:
            if (v := vec(SIZE) / 2 - self.game.offset - self.pos - vec(100, 40)).magnitude() < self.size / 2:
                self.stage = 1
            elif (v := vec(SIZE) / 2 - self.game.offset - self.pos - vec(100, 40)).magnitude() < 520:
                self.vel = v.normalize() * random.uniform(1, 3) * 4
                self.vel += vec(random.uniform(-0.5, 0.5), random.uniform(-1, 1) / 2)
            else:
                self.vel += vec(random.uniform(-0.5, 1), random.uniform(-1, 1))
            self.pos += self.vel
            
            self.wisper.update()
            if self.wisper.finished:
                self.wisper.reset()
                Wisp_Particle(self.game, [self.game.all_sprites], self.pos - self.vel + self.game.offset, -self.vel, self.col)
            f = False
        
        elif self.stage == 1:
            self.pos += vec(random.uniform(-1, 1), random.uniform(-1, 1)) * random.uniform(0, 10) * 1.2
            if (v := (vec(SIZE)/2 - self.pos)).magnitude() > 520:
                self.pos += v.normalize() * random.uniform(1, 5) * 5

            if self.duped < 2 and not random.randint(0, 10):
                self.duped += 1
                s = AttackSpore(self.game, [self.game.all_sprites, self.game.cells])
                s.stage = 1
                s.duped = 5
                s.pos = self.pos.copy()

            elif self.duped == 2:
                self.edema_delay.update()
                if self.edema_delay.finished:
                    for i in range(4):
                        s = AttackSpore(self.game, [self.game.all_sprites, self.game.cells], random.randint(1, 2))
                        s.stage = 1
                        s.duped = 5
                        s.pos = self.pos.copy()
                    self.duped = 5
                    self.game.screen_shaking = True
        if f:
            self.game.left = True

        self.draw()

    def draw(self):
        self.screen.blit(self.surf, self.pos)

class GoSpore(pygame.sprite.Sprite):
    def __init__(self, game, groups, positions):
        super().__init__(groups)
        self.game = game
        self.screen = self.game.screen

        self.positions: list[vec] = positions
        self.current_i = 0
        self.speed = 1
        self.current_pos = self.pos.copy()
        self.offset = vec(random.uniform(-1, 1), random.uniform(-1, 1)) * 3

        self.size = random.randint(40, 80) // 5
        self.surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        pygame.draw.circle(self.surf, (0, 255, 0, 192), (self.size/2, self.size/2), self.size/2)
        pygame.draw.circle(self.surf, (17, 159, 34), (self.size/2, self.size/2), self.size/2, 2)

        self.wisper = Timer(16, 1)
        for i in range(random.randint(0, 16)):
            self.wisper.update()

    @property
    def pos(self):
        p1 = self.positions[i := math.floor(self.current_i)]
        try:
            p2 = self.positions[i + 1]
        except IndexError:
            p2 = self.positions[-1]

        return p1.lerp(p2, self.current_i % 1)

    def update(self):
        last = self.pos.copy()
        self.current_i += self.speed * self.game.dt
        self.current_i = min(self.current_i, len(self.positions) - 1)
        self.offset += vec(random.uniform(-1, 1), random.uniform(-1, 1)) * 1.5

        self.wisper.update()
        if self.wisper.finished:
            self.wisper.reset()
            now = self.pos.copy()
            Wisp_Particle(self.game, [self.game.all_sprites], now + self.offset, (last - now + self.offset).normalize() * 2, (38, 207, 22))

        self.draw()

    def draw(self):
        self.screen.blit(self.surf, self.surf.get_rect(center=self.pos + self.offset))