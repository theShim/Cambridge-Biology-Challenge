import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.environ['SDL_VIDEO_CENTERED'] = '1'

import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *
    
import random
import sys
import math
import time
import numpy as np

from scripts.cells.macrophage import Macrophage
from scripts.cells.anthracus import AttackSpore
from scripts.utils.fracture_sprite import FractureSprite

from scripts.config.SETTINGS import *
from scripts.utils.CORE_FUNCS import *

if DEBUG:
    #code profiling for performance optimisations
    import pstats
    import cProfile
    import io

    ##############################################################################################

class Game:
    def __init__(self):
        #intiaising pygame stuff
        self.initialise()

        #initalising pygame window
        flags = pygame.RESIZABLE | pygame.SCALED
        self.screen = pygame.display.set_mode(SIZE, flags)
        self.clock = pygame.time.Clock()
        self.offset = vec(-100, 0)

        #groups
        self.all_sprites = pygame.sprite.Group()
        self.cells = pygame.sprite.Group()
        
        Macrophage(self, [self.all_sprites, self.cells])
        Macrophage(self, [self.all_sprites, self.cells], pos=vec(SIZE)/2 + [60, 60], size=60 * 1.6, col=(82, 21, 161), nucleus=True)
        for i in range(20):
            AttackSpore(self, [self.all_sprites, self.cells])

        self.left = False
        self.screen_shaking = False
        self.shaker = 0

        self.exploder = Timer(60 * 5.5, 1)
        self.explode = False
        self.to_break = None

    def initialise(self):
        pygame.init()  #general pygame
        pygame.font.init() #font stuff
        pygame.display.set_caption(WINDOW_TITLE) #Window Title 

        pygame.mixer.pre_init(44100, 16, 2, 4096) #music stuff
        pygame.mixer.init()

        pygame.event.set_blocked(None) #setting allowed events to reduce lag
        pygame.event.set_allowed([pygame.QUIT, pygame.KEYDOWN, pygame.KEYUP, pygame.MOUSEWHEEL])

    def calculate_offset(self):
        if self.screen_shaking:
            self.shaker += 2
            self.offset = vec(random.uniform(-1, 1), random.uniform(-1, 1)) * random.uniform(1, 4) * (1 + min(1.5, self.shaker / 100))
            self.exploder.update()
            if self.exploder.finished:
                self.explode = True
                self.screen_shaking = False
        self.offset = self.offset.lerp(vec(), 0.1)

    def run(self):
        if DEBUG:
            PROFILER = cProfile.Profile()
            PROFILER.enable()

        last_time = pygame.time.get_ticks()
        running = True
        while running:
            #deltatime
            self.dt = (current_time := pygame.time.get_ticks()) - last_time
            self.dt /= 1000
            last_time = current_time
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        running = False
                    
            self.screen.fill((28, 31, 51))
            self.all_sprites.update()

            if self.left:
                self.calculate_offset()

            if self.explode:
                self.all_sprites.empty()
                self.explode = False

                pygame.image.save(self.screen, "thing.png")
                self.to_break = FractureSprite(self, [self.all_sprites], "thing.png", vec(0, 0), 1, 10)

            if DEBUG or not DEBUG:
                debug_info = f"FPS: {int(self.clock.get_fps())}"
                pygame.display.set_caption(f"{WINDOW_TITLE} | {debug_info}")

            pygame.display.update()
            self.clock.tick(FPS)

        if DEBUG:
            PROFILER.disable()
            PROFILER.dump_stats("test.stats")
            pstats.Stats("test.stats", stream=(s:=io.StringIO())).sort_stats((sortby:=pstats.SortKey.CUMULATIVE)).print_stats()
            print(s.getvalue())

        pygame.quit()
        sys.exit()
    

    ##############################################################################################

if __name__ == "__main__":
    game = Game()
    game.run()