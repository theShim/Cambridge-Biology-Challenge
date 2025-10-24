import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *

    ##############################################################################################

def poly_crop(img: pygame.Surface, polygon: list[pygame.math.Vector2 | list | tuple]):
    img = img.copy()
    img.set_colorkey((0, 0, 0))

    overlay = pygame.Surface(img.size, pygame.SRCALPHA)
    overlay.fill((255, 255, 255))
    pygame.draw.polygon(overlay, (0, 0, 0), polygon)
    img.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGB_SUB)

    return img