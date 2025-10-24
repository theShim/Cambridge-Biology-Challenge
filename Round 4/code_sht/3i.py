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
from scripts.cells.anthracus import GoSpore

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

        #groups
        self.all_sprites = pygame.sprite.Group()
        self.cells = pygame.sprite.Group()
        self.offset = vec()

        for i in range(30):
            GoSpore(self, [self.all_sprites, self.cells], [vec(p) for p in [(247, 582), (-30 + (423 + 247) / 2, (582 + 277)/2), (423, 277), random.choice([(603, 181), (555, 230)]), (630, 324), (646, 451), random.choice([(580, 494), (715, 491)])]])
        
        # Macrophage(self, [self.all_sprites, self.cells])
        # Macrophage(self, [self.all_sprites, self.cells], pos=vec(SIZE)/2 + [60, 60], size=60 * 1.6, col=(82, 21, 161), nucleus=True)
        # for i in range(8):
        #     AttackSpore(self, [self.all_sprites, self.cells])

        self.bg = pygame.transform.scale_by(pygame.image.load("assets/anatomy.png"), 1.5).convert_alpha()
        self.letter = pygame.transform.scale_by(pygame.image.load("assets/letter.png"), 2).convert_alpha()

    def initialise(self):
        pygame.init()  #general pygame
        pygame.font.init() #font stuff
        pygame.display.set_caption(WINDOW_TITLE) #Window Title 

        pygame.mixer.pre_init(44100, 16, 2, 4096) #music stuff
        pygame.mixer.init()

        pygame.event.set_blocked(None) #setting allowed events to reduce lag
        pygame.event.set_allowed([pygame.QUIT, pygame.KEYDOWN, pygame.KEYUP, pygame.MOUSEWHEEL])

    def calculate_offset(self):
        pass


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
            self.screen.blit(self.bg, self.bg.get_rect(center=vec(SIZE)/2))
            self.screen.blit(self.letter, self.letter.get_rect(center=(247, 582)))
            self.all_sprites.update()

            # print(pygame.mouse.get_pos())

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