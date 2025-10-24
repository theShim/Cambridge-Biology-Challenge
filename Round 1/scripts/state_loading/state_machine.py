import contextlib
with contextlib.redirect_stdout(None):
    import pygame
    from pygame.locals import *

from scripts.config.SETTINGS import WIDTH, HEIGHT, FPS

    ##############################################################################################

class State_Loader:
    def __init__(self, game, start="intro"):
        self.game = game
        self.stack: list[State] = []

        self.start = start #what the state machine should begin on
        self.states = {}

    #storing all the states. has to be done post initialisation as the states are created after the State class below
    #is created
    def populate_states(self):
        from scripts.state_loading.states.intro import Intro
        from scripts.state_loading.states.scene1 import Scene1

        self.states = {
            "intro" : Intro(self.game),
            "scene_1" : Scene1(self.game),
        }

        #adding the first state
        if self.start:
            self.add_state(self.states[self.start])

        #############################################################################
    
    @property
    def current_state(self):
        return self.stack[-1]

        #############################################################################

    def add_state(self, state):
        self.stack.append(state)

    def pop_state(self):
        self.last_state = self.stack.pop(-1)

    def get_state(self, name):
        return self.states.get(name, default=None)

        #############################################################################

    #the main method, mostly rendering it and all sprite updates
    def update(self):
        self.stack[-1].update()

    ##############################################################################################

class State:
    def __init__(self, game, name, prev=None):
        self.game = game
        self.screen = self.game.screen

        self.name = name
        self.prev = prev #the previous state

        self.bg_music = None
        self.end = False

    def update(self):
        self.render()

    def render(self):
        pass