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


