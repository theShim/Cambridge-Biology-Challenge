import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *
    
import random
import sys
import math
import time
import numpy as np

from scripts.utils.CORE_FUNCS import Timer

    ##############################################################################################

#initialising pygame stuff
pygame.init()  #general pygame
pygame.font.init() #font stuff
pygame.mixer.pre_init(44100, 16, 2, 4096) #music stuff
pygame.mixer.init()
pygame.event.set_blocked(None) #setting allowed events to reduce lag
pygame.event.set_allowed([pygame.QUIT, pygame.KEYDOWN, pygame.KEYUP])
pygame.display.set_caption("")

#initalising pygame window
flags = pygame.DOUBLEBUF | pygame.SCALED #| pygame.FULLSCREEN
SIZE = WIDTH, HEIGHT = (1280, 960)
screen = pygame.display.set_mode(SIZE, flags)
clock = pygame.time.Clock()
pygame.display.toggle_fullscreen()

#renaming common functions
vec = pygame.math.Vector2

#useful functions
def gen_colour():
    return (random.randint(100, 255), random.randint(100, 255), random.randint(100, 255))

def euclidean_distance(point1, point2):
    return vec(point1).distance_to(vec(point2))

def rotate(origin, point, angle):
    ox, oy = origin
    px, py = point
    angle = math.radians(angle)

    qx = ox + math.cos(angle) * (px - ox) - math.sin(angle) * (py - oy)
    qy = oy + math.sin(angle) * (px - ox) + math.cos(angle) * (py - oy)
    return vec(qx, qy)

    ##############################################################################################

class Text(pygame.sprite.Sprite):
    def __init__(self, text, pos, fade_in=0, font=0, offset=True):
        super().__init__()
        self.text = text
        self.font = [font1, font2][font]
        self.fade_in = Timer(fade_in, 1)
        self.surf = self.font.render(self.text, True, (255, 255, 255))
        self.pos = vec(pos)
        self.alpha = 0 if fade_in != 0 else 255
        self.offset_flag = offset

    def update(self):
        self.fade_in.update()
        if self.fade_in.finished:
            if self.alpha < 255:
                self.alpha += 3
            self.surf.set_alpha(self.alpha)
            self.draw()

    def draw(self):
        screen.blit(self.surf, self.surf.get_rect(center=self.pos).topleft - (offset if self.offset_flag else vec()))

class Image(pygame.sprite.Sprite):
    def __init__(self, filename, pos, scale=1, fade_in = 0, rot=None):
        super().__init__()
        self.image = pygame.image.load(filename).convert_alpha()
        self.image = pygame.transform.scale_by(self.image, scale)
        self.pos = vec(pos)
        self.surf = pygame.Surface(vec(20, 20) * 2 + vec(self.image.size)).convert_alpha()
        self.surf.fill((255, 255, 255))
        self.surf.blit(self.image, (20, 20))
        self.rot = rot or 0.5 * random.uniform(-math.pi / 6, math.pi/6) #+ math.pi / 2
        self.surf = pygame.transform.rotate(self.surf, math.degrees(self.rot))
        self.shadow = pygame.mask.from_surface(self.surf).to_surface(setcolor=(100, 100, 100), unsetcolor=(0, 0, 0, 0))

        self.fade_in = Timer(fade_in, 1)
        self.alpha = 0 if fade_in != 0 else 255

    def update(self):
        self.fade_in.update()
        if self.fade_in.finished:
            if self.alpha < 255:
                self.alpha += 3
            self.shadow.set_alpha(self.alpha)
            self.surf.set_alpha(self.alpha)
            self.draw()
    
    def draw(self):
        screen.blit(self.shadow, self.surf.get_rect(center=self.pos).topleft - offset + vec(8, 8))
        screen.blit(self.surf, self.surf.get_rect(center=self.pos).topleft - offset)

    ##############################################################################################

font1 = pygame.font.Font("fonts/font1_thick.ttf", 60)
font2 = pygame.font.Font("fonts/font2_light.ttf", 60)

# texts = [
#     ["[INSERT TITLE]", vec(WIDTH/2, HEIGHT/2  - 60)],
#     ["A Bio Beaters Production", vec(WIDTH/2, HEIGHT/2 + 64 - 60)],
# ]
texts = [
    Text("Bacillus Anthracis", vec(WIDTH/2, HEIGHT/2  - 60)),
    Text("A Bio Beaters Production", vec(WIDTH/2, HEIGHT/2 + 64 - 60), 20),

    Text("Dr Arya | Anthrax Victim", vec(WIDTH/2 - 300, HEIGHT/2 + 320 + 230), 220),
    Text("Arya Chougule", vec(WIDTH/2 - 300, HEIGHT/2 + 320 + 64 + 230), 230),
    Image("assets/credits/arya.jpg", vec(WIDTH/2 + 300, HEIGHT/2 + 400 + 32 + 180), scale=0.25, fade_in=260),   
    Image("assets/credits/arya2.jpg", vec(WIDTH/2 - 250, HEIGHT/2 + 550 + 32 + 250), scale=0.25, fade_in=280),

    Text("Anthrax Victim", vec(WIDTH/2 + 260, HEIGHT/2 + 1000 + 250), 440),
    Text("Boyan Xiang", vec(WIDTH/2 + 250, HEIGHT/2 + 1064 + 250), 460),
    Image("assets/credits/boyan.jpg", vec(WIDTH/2 - 350, HEIGHT/2 + 1100 + 200), scale=0.125, fade_in=490),

    Text("Researcher I | Bruce Ivins", vec(WIDTH/2 - 300, HEIGHT/2 + 1000 + 250 + 500), 650),
    Text("Henry Li", vec(WIDTH/2 - 300, HEIGHT/2 + 1000 + 250 + 564), 670),
    Image("assets/credits/henry.jpg", vec(WIDTH/2 + 300, HEIGHT/2 + 1000 + 250 + 500), scale=1, fade_in=700),

    Text("Dr Harshaa", vec(WIDTH/2 + 300, HEIGHT/2 + 1000 + 750 + 500), 860),
    Text("Harshaa Kumar", vec(WIDTH/2 + 300, HEIGHT/2 + 1000 + 750 + 564), 880),
    Image("assets/credits/harshaa2.jpeg", vec(WIDTH/2 - 300, HEIGHT/2 + 1000 + 750 + 440), scale=1, fade_in=910),
    Image("assets/credits/harshaa.jpeg", vec(WIDTH/2 - 150, HEIGHT/2 + 1000 + 750 + 640), scale=0.25, fade_in=930),

    Text("Researcher II", vec(WIDTH/2 - 300, HEIGHT/2 + 1750 + 600 + 400), 1090 + 40),
    Text("Shyam Ashokan", vec(WIDTH/2 - 300, HEIGHT/2 + 1750 + 600 + 464), 1110 + 40),
    Image("assets/credits/shyam.jpg", vec(WIDTH/2 + 300, HEIGHT/2 + 1750 + 600 + 464), scale=0.125, fade_in=1140 + 40),

    Text("Goat Cameraman", vec(WIDTH/2 + 250, HEIGHT/2 + 2350 + 464 + 400), fade_in=1280 + 70),
    Text("Charles Hennessy", vec(WIDTH/2 + 250, HEIGHT/2 + 2350 + 464 + 464), fade_in=1300 + 70),
    Image("assets/credits/charles.jpg", vec(WIDTH/2 - 300, HEIGHT/2 + 2350 + 464 + 400), scale=0.125, fade_in=1330+70)
]

offset = vec()
thank = Text("Thank you for watching!", vec(SIZE)/2 - vec(0, 30), fade_in=60, offset=False)

    ##############################################################################################

last_time = time.time()
flag = False
k = Timer(60, 1)

running = True
while running:

    dt = time.time() - last_time
    last_time = time.time()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                running = False

    screen.fill((0, 0, 0))
    if pygame.key.get_pressed()[pygame.K_SPACE]:
        flag = True

    if flag:
        if offset.y < 4000:
            k.update()
            for i, t in enumerate(texts):
                t.update()
                if i == 1 and not t.fade_in.finished:
                    k.reset()
                    break
            if k.finished:
                offset.y += 125 * dt

        else:
            offset = vec(0, 4000)
            thank.update()

    # fps
    # fps = font1.render(f'FPS: {round(offset.y, 1)}', False, (215, 215, 215))
    # screen.blit(fps, (0, 0))

    pygame.display.update()
    clock.tick(60)

pygame.quit()
sys.exit()