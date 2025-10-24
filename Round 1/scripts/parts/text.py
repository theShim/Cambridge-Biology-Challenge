import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *
    
import math
import numpy as np
from tkinter.filedialog import askopenfilename

from scripts.utils.CORE_FUNCS import vec, Timer
from scripts.config.SETTINGS import WIDTH, HEIGHT, FPS

    ##############################################################################################

class TextBox(pygame.sprite.Sprite):
    def __init__(self, game, groups, pos, text, speed=0.2, start_up_delay=0, control_strand = None, fontsize=32, shadow=False):
        super().__init__(groups)
        self.game = game
        self.screen = self.game.screen

        self.pos = pos
        self.text = text
        self.t = 0
        self.speed = speed
        self.alpha = 0

        self.start_up_delay = start_up_delay
        self.delay_timer = Timer(start_up_delay, 1)
        self.control_strand = control_strand

        self.font = pygame.Font("fonts/avenir.ttf", fontsize)
        self.shadow_flag = shadow

    ##############################################################################################

    def reset(self):
        self.t = 0
        self.finished = False

    def end(self):
        self.t = len(self.text)
        self.finished = True
    
    def finish(self):
        self.t = len(self.text)
        self.finished = True

    def change_speed(self, speed):
        self.speed = speed

    ##############################################################################################

    def update(self):
        self.game.texting = False

        if self.control_strand:
            if self.control_strand.waking:
                self.delay_timer.update()
        if not self.delay_timer.finished:
            return
        
        if self.t < len(self.text):
            self.t += self.speed * (self.game.dt * 50)

        if self.alpha < 255:
            self.alpha += 2 * (self.game.dt * 50)

        self.render()
        

    def render(self):
        if self.shadow_flag:
            text = self.font.render(self.text[:int(self.t)], False, pygame.Color(0, 0, 0).lerp(pygame.Color((14 - 12, 26 - 12, 37 - 12)), min(1, self.alpha / 255)))
            self.screen.blit(text, self.pos - self.game.offset + vec(2, 2))
        text = self.font.render(self.text[:int(self.t)], False, pygame.Color(0, 0, 0).lerp(pygame.Color(239, 247, 247), min(1, self.alpha / 255)))
        self.screen.blit(text, self.pos - self.game.offset)