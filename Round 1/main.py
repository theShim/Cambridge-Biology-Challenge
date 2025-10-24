import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.environ['SDL_VIDEO_CENTERED'] = '1'

import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *
    pygame.font.init() #font stuff
    
import random
import sys
import math
import time
import numpy as np

from scripts.state_loading.state_machine import State_Loader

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
        pygame.display.toggle_fullscreen()

        self.right_clicked_pos = None
        self.offset = vec()
        self.texting = False
        self.events = None

        #groups
        self.all_sprites = pygame.sprite.Group()

        self.state_loader = State_Loader(self, "intro")
        self.state_loader.populate_states() #initialising all the states

    def initialise(self):
        pygame.init()  #general pygame
        pygame.display.set_caption(WINDOW_TITLE) #Window Title 

        pygame.mixer.pre_init(44100, 16, 2, 4096) #music stuff
        pygame.mixer.init()

        pygame.event.set_blocked(None) #setting allowed events to reduce lag
        pygame.event.set_allowed([pygame.QUIT, pygame.KEYDOWN, pygame.KEYUP, pygame.MOUSEWHEEL])

    def calculate_offset(self):
        mouse = pygame.mouse.get_pressed()
        mousePos = pygame.mouse.get_pos()

        if mouse[0]:
            if self.right_clicked_pos == None:
                self.right_clicked_pos = vec(mousePos) + self.offset
            else:
                self.offset = (self.right_clicked_pos - mousePos)
        else:
            self.right_clicked_pos = None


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
            
            self.events = [e for e in pygame.event.get()]
            for event in self.events:
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        running = False

            self.calculate_offset()
            self.state_loader.update()

            # self.screen.fill((14, 26, 37))
                    
            # self.all_sprites.update()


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