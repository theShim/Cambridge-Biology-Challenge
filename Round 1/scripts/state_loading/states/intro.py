import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *

from scripts.animals.fish import Fish
from scripts.animals.lizard import Lizard
from scripts.parts.dna import DNA_Strand
from scripts.parts.text import TextBox
from scripts.parts.shell import Shell
from scripts.state_loading.state_machine import State

from scripts.config.SETTINGS import WIDTH, HEIGHT, FPS
from scripts.utils.CORE_FUNCS import vec

    ##############################################################################################

class Intro(State):
    def __init__(self, game):
        super().__init__(game, "intro")

        self.stage = 0
        self.start = True

        self.game.all_sprites.empty()
        DNA_Strand(self.game, [self.game.all_sprites], filename="data/1.json")

        Shell(self.game, [self.game.all_sprites], vec(600, 300))
        Shell(self.game, [self.game.all_sprites], vec(750, 80), initial_t=-2)
        Shell(self.game, [self.game.all_sprites], vec(900, 320), initial_t=-4)

        TextBox(self.game, [self.game.all_sprites], vec(1300, 260), "Parental Care?", FPS*7)
        TextBox(self.game, [self.game.all_sprites], vec(1460, 500), "Genetics?", FPS*9)

        Fish(self.game, [self.game.all_sprites], ai=True, ai_pos=(1700, 0))
        Fish(self.game, [self.game.all_sprites], ai=True, ai_pos=(1950, 200))
        Lizard(self.game, [self.game.all_sprites], (1750, 700), ai=True)

    def update(self):
        self.screen.fill((14, 26, 37))
        self.game.all_sprites.update()