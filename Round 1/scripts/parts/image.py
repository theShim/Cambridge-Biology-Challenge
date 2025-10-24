import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *

from scripts.config.SETTINGS import *
from scripts.utils.CORE_FUNCS import *

    ##############################################################################################

class Image(pygame.sprite.Sprite):
    def __init__(self, game, groups, filepath, pos, cooldown=FPS, fade_in=FPS, scale=1, border_radius=16, control_strand=None,):
        super().__init__(groups)
        self.game = game
        self.screen = self.game.screen

        self.image = pygame.image.load(filepath).convert_alpha()
        border = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        pygame.draw.rect(border, (255, 255, 255), (0, 0, *border.size), border_radius=border_radius)
        self.image.blit(border, (0, 0), None, pygame.BLEND_RGBA_MIN)
        self.shadow = pygame.mask.from_surface(self.image).to_surface(setcolor=(14 - 12, 26 - 12, 37 - 12, 255), unsetcolor=(0, 0, 0, 0))

        if scale != 1:
            self.image = pygame.transform.scale(self.image, vec(self.image.size) * scale)
            self.shadow = pygame.transform.scale(self.shadow, vec(self.shadow.size) * scale)

        self.control_strand = control_strand
        self.pos = vec(pos)
        self.cooldown = Timer(cooldown, 1)
        self.fade_timer = Timer(fade_in, 1)

    def update(self):
        if self.control_strand:
            if self.control_strand.waking:
                self.cooldown.update()
                if self.cooldown.finished:
                    self.fade_timer.update()
        else:
            self.cooldown.update()
            if self.cooldown.finished:
                self.fade_timer.update()
        
        try:
            prop = (self.fade_timer.t / self.fade_timer.end)
        except ZeroDivisionError:
            prop = 1
        self.image.set_alpha(255 * prop)
        self.shadow.set_alpha(255 * prop)
        self.screen.blit(self.shadow, self.pos - self.game.offset + vec(3, 3))
        self.screen.blit(self.image, self.pos - self.game.offset)