import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *

from scripts.parts.dna import DNA_Strand
from scripts.parts.text import TextBox
from scripts.state_loading.state_machine import State
from scripts.parts.image import Image
from scripts.parts.lightning import Lightning

from scripts.config.SETTINGS import WIDTH, HEIGHT, FPS
from scripts.utils.CORE_FUNCS import vec

    ##############################################################################################

class Scene1(State):
    def __init__(self, game):
        super().__init__(game, "scene_1")

        self.stage = 0
        self.start = True

        self.game.all_sprites.empty()
        self.d = DNA_Strand(self.game, [self.game.all_sprites], wake_up_speed=1.5)

        self.offsets = [(281, 222), (281 + WIDTH, 222), (281 + WIDTH, 222 + HEIGHT)]

    def stage1(self):
        im = Image(self.game, [self.game.all_sprites], "assets/niko.jpg", vec(WIDTH, HEIGHT)/2 + vec(100, 90), cooldown=FPS, fade_in=FPS * 2, scale=0.5, control_strand=self.d)
        TextBox(
            self.game, [self.game.all_sprites], 
            vec(WIDTH, HEIGHT)/2 + vec(100, 90) + vec(-30, im.image.height + 8), 
            "Niko Tinbergen", 
            start_up_delay=FPS * 2, control_strand=self.d, fontsize=18, shadow=True
        )
        TextBox(
            self.game, [self.game.all_sprites], 
            vec(WIDTH, HEIGHT)/2 + vec(120, 150) + vec(-25, im.image.height + 8), 
            "Ethology: The study of Animal Behaviour", 
            start_up_delay=FPS * 5, control_strand=self.d, fontsize=24, shadow=True
        )
        im = Image(self.game, [self.game.all_sprites], "assets/black_headed_gull.png", vec(WIDTH, HEIGHT)/2 + vec(220, 90), cooldown=FPS * 9, fade_in=FPS * 2, scale=0.2, control_strand=self.d)
        im = Image(self.game, [self.game.all_sprites], "assets/gull_egg.jfif", vec(WIDTH, HEIGHT)/2 + vec(430, 95), cooldown=FPS * 10, fade_in=FPS * 2, scale=0.5, control_strand=self.d)

    def stage2(self):
        im = Image(self.game, [self.game.all_sprites], "assets/brain.png", vec(WIDTH, HEIGHT)/2 + vec(130 + WIDTH, 120), cooldown=0, fade_in=0, scale=1, control_strand=self.d)
        for i in range(4):
            Lightning.Spinner(
                self.game, [self.game.all_sprites],
                [vec(-20, 0) + p for p in [(1139.9999999421912, 391.99999999336063), (1139.9999999421912, 391.99999999336063), (1255.999999992191, 371.9999999991031), (1255.999999992191, 371.9999999991031), (1186.9999999993083, 419.99999999992053), (1186.9999999993083, 419.99999999992053), (1274.9999999999452, 439.99999999999375), (1274.9999999999452, 439.99999999999375), (1221.0, 452.99999999999983), (1221.0, 452.99999999999983), (1286.0, 398.99999999999983), (1286.0, 398.99999999999983), 
    (1170.0, 321.99999999999983), (1170.0, 321.99999999999983), (1241.0, 309.99999999999983), (1241.0, 309.99999999999983), (1207.0, 347.99999999999983), (1207.0, 347.99999999999983), (1266.0, 371.99999999999983), (1266.0, 371.99999999999983), (1175.0, 426.99999999999983), (1175.0, 426.99999999999983), (1238.0, 316.99999999999983), (1238.0, 316.99999999999983), (1150.0, 403.99999999999983), (1150.0, 403.99999999999983), (1259.0, 392.99999999999983), (1259.0, 392.99999999999983)]],
                colours=[(0, 221, 255), (17, 170, 194),]
            )
        TextBox(
            self.game, [self.game.all_sprites],
            vec(WIDTH, HEIGHT)/2 + vec(70 + WIDTH, 140 + 200),
            "\"Genes are the Blueprint of Behaviour\"",
            start_up_delay=FPS * 3, control_strand=self.d, fontsize=24, shadow=True, speed=0.6,
        )

        Image(self.game, [self.game.all_sprites], "assets/goose_mum.png", vec(WIDTH, HEIGHT)/2 + vec(370 + WIDTH, 120), cooldown=FPS*10, fade_in=FPS*2, scale=0.1, border_radius=30, control_strand=self.d)
        Image(self.game, [self.game.all_sprites], "assets/polar_bear_mum.jpg", vec(WIDTH, HEIGHT)/2 + vec(370 + WIDTH, 120 + 100), cooldown=FPS*11, fade_in=FPS*2, scale=0.1, border_radius=30, control_strand=self.d)

    def stage3(self):
        pass

    def update(self):
        self.screen.fill((14, 26, 37))
        self.game.all_sprites.update()

        if self.stage:
            i = self.stage - 1
            self.game.offset = self.game.offset.lerp(self.offsets[i], 0.1)

        flag = pygame.key.get_just_pressed()[pygame.K_SPACE]
        if flag:
            self.stage += 1
            self.game.all_sprites.empty()
            self.game.all_sprites.add(self.d)

            if self.stage == 1:
                self.stage1()
            elif self.stage == 2:
                self.stage2()