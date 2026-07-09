from os import walk, makedirs

from os.path import join, exists, dirname
import pygame
import json
from random import randint, choice, uniform, choices
from pytmx import  load_pygame
from pygame.math import Vector2 as vector
from sys import  exit


window_width=2000
window_height=1200
tile_size=64

colors={'light_grey':"#474747",
         'grey':'#373838',
         'picked_grey':'#868787',
        'plant':'#9acf61',
        'fire':'#de9b54',
        'water':'#6bb5b5',
        'normal':'white',
        'health':'#c76d54',
        'energy':'#57c2b2',
        'chosen':'#d7d977'}



BATTLE_POSITIONS = {
    'left': {0: (633, 500), 1: (333, 750), 2: (633, 1000)},
    'right': {0: (1566, 500), 1: (1266, 750), 2: (1566, 100)}
}

BATTLE_LAYERS = {
    'outline': 0,
    'name': 1,
    'monster': 2,
    'effects': 3,
    'overlay': 4
}

BATTLE_CHOICES = {
    'full': {
        'fight': {'pos': vector(30, -60), 'icon': 'sword'},
        'defend': {'pos': vector(40, -20), 'icon': 'shield'},
        'switch': {'pos': vector(40, 20), 'icon': 'arrows'},
        'catch': {'pos': vector(30, 60), 'icon': 'hand'}},

    'limited': {
        'fight': {'pos': vector(30, -40), 'icon': 'sword'},
        'defend': {'pos': vector(40, 0), 'icon': 'shield'},
        'switch': {'pos': vector(30, 40), 'icon': 'arrows'}}
}


