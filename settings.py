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


