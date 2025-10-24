import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *
    
import math
import numpy as np
from scipy.interpolate import CubicSpline
from tkinter.filedialog import askopenfilename
import json
import time
import random

from scripts.utils.CORE_FUNCS import vec
from scripts.config.SETTINGS import WIDTH, HEIGHT, FPS

    ##############################################################################################

import numpy as np
from scipy.interpolate import CubicSpline
import matplotlib.pyplot as plt  # Optional, for testing visualization

def generate_spline(points, spacing):
    """
    Generates a smooth spline that goes through the given points and
    samples equidistant points from the spline, respecting the original order of points.

    Parameters:
    points (list of tuples): List of (x, y) tuples representing the points.
    spacing (float): The desired distance between generated points along the spline.

    Returns:
    list of tuples: List of (x, y) tuples representing the equidistant points along the spline.
    """

    # Unzip points into x and y coordinates
    x, y = zip(*points)

    # Parameterize the points by cumulative distance along the path
    distances = np.sqrt(np.diff(x)**2 + np.diff(y)**2)
    cumulative_distances = np.concatenate(([0], np.cumsum(distances)))
    
    # Create parametric cubic splines for x(t) and y(t)
    cs_x = CubicSpline(cumulative_distances, x)
    cs_y = CubicSpline(cumulative_distances, y)

    # Generate target distances for equidistant sampling
    total_distance = cumulative_distances[-1]
    num_points = int(total_distance // spacing) + 1
    target_distances = np.linspace(0, total_distance, num_points)

    # Evaluate the splines at the target distances
    x_equidistant = cs_x(target_distances)
    y_equidistant = cs_y(target_distances)

    # Combine x and y into a list of tuples
    equidistant_points = list(zip(x_equidistant, y_equidistant))

    return equidistant_points

    ##############################################################################################

class DNA_Strand(pygame.sprite.Sprite):
    def __init__(self, game, groups, points=[], start_pos=vec(WIDTH/2, HEIGHT/2), filename=None, wake_up_speed = 3):
        super().__init__(groups)
        self.game = game
        self.screen = self.game.screen

        if points:
            self.base_points = points
            self.start_pos = points[0]
        else:
            self.base_points = [start_pos]
            self.start_pos = start_pos

        self.points = self.base_points
        self.wake_up = np.array([-i / 4 for i in range(len(self.points))], dtype="float64")
        self.wake_up_speed = wake_up_speed
        self.wake_upper = np.array([0.1 for i in range(len(self.points))]) * self.wake_up_speed
        self.cols = [[(111, 122, 194), (191, 122, 114)], [(111, 192, 124), (191, 182, 114)]]
        self.col_pickup = [random.choice(self.cols) for i in range(len(self.points))]
        self.update_spline()

        if filename:
            self.load_file(filename)

        self.slice_width = 120
        self.nucleotide_timer = 0

        self.saving = 0
        self.waking = False
        self.following = False
        self.font = pygame.sysfont.SysFont("verdana", size=14)

            ##################################################################################

    def add_point(self):
        mouse = pygame.mouse.get_just_pressed()
        mousePos = pygame.mouse.get_pos()

        if mouse[2]:
            self.base_points.append(mousePos + self.game.offset)
            self.update_spline()

    def update_spline(self):
        if len(self.base_points) - 1:
            old = len(self.points)
            self.points = generate_spline(self.base_points, 2)

            wake_up = np.array([-i / 4 for i in range(len(self.points))], dtype="float64") + self.wake_up[0]
            self.wake_up = np.append(self.wake_up, wake_up[old - 1:])
            self.wake_upper = np.array([0.1 for i in range(len(self.wake_up))]) * self.wake_up_speed
            self.col_pickup = [random.choice(self.cols)[::(random.choice([-1, 1]))] for i in range(len(self.wake_up) * 2)]

    def load_file(self, filename=None):
        f = filename or askopenfilename(
            title="Open existing level data...",
            initialdir="level_data",
            filetypes=[('JSON File', ".json")]
        )

        try:
            with open(f, 'r') as file:
                data = json.load(file)
        except FileNotFoundError as err:
            return
        except:
            return
        
        self.base_points = [vec(p) for p in data["points"]]
        self.wake_up = np.array([-i / 4 for i in range(len(self.points))], dtype="float64")
        self.wake_upper = np.array([0.1 for i in range(len(self.points))]) * self.wake_up_speed
        self.update_spline()

    def file_stuff(self):
        keys = pygame.key.get_just_pressed()
        if keys[pygame.K_s | pygame.KMOD_LCTRL]:
            if not len(self.base_points) - 1:
                return
            
            points = [(p.x, p.y) for p in self.base_points]
            json_object = {"points" : points}
            with open(f"data/{time.strftime('%d.%m.%Y_%H.%M', time.localtime())}.json", "w") as file:
                file.write(json.dumps(json_object, indent=4))
            self.saving = FPS

        elif keys[pygame.K_o | pygame.KMOD_LCTRL]:
            self.load_file()

    def user_inputs(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_COMMA]:
            self.slice_width -= 5
        if keys[pygame.K_PERIOD]:
            self.slice_width += 5
        self.slice_width = max(1, self.slice_width)

        if not keys[pygame.K_t] and not self.game.texting:
            keys_ = pygame.key.get_just_pressed()
            if keys_[pygame.K_g]:
                self.waking = not self.waking
            if keys_[pygame.K_f]:
                self.following = not self.following
            if keys_[pygame.K_r]:
                self.wake_up = np.array([-i / 4 for i in range(len(self.points))], dtype="float64")
                self.wake_upper = np.array([0.1 for i in range(len(self.wake_up))]) * self.wake_up_speed

            self.file_stuff()
            self.add_point()

            ##################################################################################

    def update(self):
        self.user_inputs()

        if self.waking:
            if len(self.base_points) - 1:
                self.wake_up += self.wake_upper * self.game.dt * 50
            # self.nucleotide_timer += self.wake_up_speed / 5 * self.game.dt * 50

        if self.following:
            for i in range(len(self.wake_up)):
                if self.wake_up[i] < 0:
                    try:
                        following = vec(self.points[int(i)])
                        break
                    except IndexError:
                        pass
            else:
                following = vec(self.points[-1])

            # self.game.offset = following - vec(WIDTH, HEIGHT) / 2
            self.game.offset.x += (following.x - WIDTH/2 - self.game.offset.x) / 12
            self.game.offset.y += (following.y - HEIGHT/2 - self.game.offset.y) / 12

        self.draw()

        if self.saving:
            font = pygame.sysfont.SysFont("verdana", size=20)
            text = font.render("Saved!", False, (239, 247, 247))
            shad = font.render("Saved!", False, (239 - 150, 247 - 150, 247 - 150))
            self.screen.blit(shad, (3, 3))
            self.screen.blit(text, (1, 1))
            self.saving -= 1

        # text = self.font.render(f"Unwrapping: {self.waking}", False, (239, 247, 247))
        # shad = self.font.render(f"Unwrapping: {self.waking}", False, (239 - 200, 247 - 200, 247 - 200))
        # self.screen.blit(shad, (5, HEIGHT - text.get_height() * 2 - 1))
        # self.screen.blit(text, (3, HEIGHT - text.get_height() * 2 - 3))

        # text = self.font.render(f"Following: {self.following}", False, (239, 247, 247))
        # shad = self.font.render(f"Following: {self.following}", False, (239 - 200, 247 - 200, 247 - 200))
        # self.screen.blit(shad, (5, HEIGHT - text.get_height() - 1))
        # self.screen.blit(text, (3, HEIGHT - text.get_height() - 3))

    def draw(self):
        # if len(self.base_points) - 1:
        #     pygame.draw.lines(self.screen, (14 + 10, 26 + 10, 37 + 10), False, [p - self.game.offset for p in self.base_points])
        for p in self.base_points:
            pygame.draw.circle(self.screen, (139 - 25, 147 - 25, 147 - 25), p - self.game.offset, 3, 1)
            break

        # if len(self.base_points) - 1:
        #     pygame.draw.lines(self.screen, (69, 77, 77), False, [p - self.game.offset for p in self.points])

        
        leading = []
        lagging = []

        for i, p in enumerate(self.points):
            displacement = 20 * (math.sin((math.pi * 2) * ((i + self.wake_up[0] * 2) % (self.slice_width / 2)) / (self.slice_width))) * min(1, max(0, self.wake_up[i]))
            # if i == 0:
            #     print(math.sin((math.pi * 2) * ((i + self.wake_up[0]) % (self.slice_width / 2)) / (self.slice_width)))

            try:
                p2 = self.points[i + 1]
                delta = (vec(p2) - vec(p)).normalize()

                rot1 = delta.rotate(90)
                leading.append(p + rot1 * displacement - self.game.offset)
                # pygame.draw.circle(self.screen, (239, 247, 247), p + rot1 * displacement - self.game.offset, 1)

                rot2 = delta.rotate(-90)
                lagging.append(p + rot2 * displacement - self.game.offset)
                # pygame.draw.circle(self.screen, (239, 247, 247), p + rot2 * displacement - self.game.offset, 1)

                if (i + int(self.nucleotide_timer)) % (max(1, self.slice_width // 10)) == 0:
                    col = self.col_pickup[i + int(self.nucleotide_timer)]

                    # if i == 0:
                    #     print(math.sin((math.pi * 2) * ((i + self.wake_up[0]) % (self.slice_width)) / (self.slice_width)))
                    # if math.sin((math.pi * 2) * ((i + self.wake_up[0]) % (self.slice_width)) / (self.slice_width)) > 0:
                    #     col = col[::-1]

                    pygame.draw.line(self.screen, col[0], p - self.game.offset, p + rot1 * displacement - self.game.offset, 2)
                    pygame.draw.line(self.screen, col[1], p - self.game.offset, p + rot2 * displacement - self.game.offset, 2)

            except IndexError:
                break

        if len(self.base_points) - 1:
            pygame.draw.lines(self.screen, (239, 247, 247), False, leading, 2)
            pygame.draw.lines(self.screen, (239, 247, 247), False, lagging, 2)