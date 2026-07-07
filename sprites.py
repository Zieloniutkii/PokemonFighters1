import pygame

from Programs.pygame.platformer_game.settings import animation_speed
from timer import Timer
from settings import *
from monster import Monster
from support import *

from timer import Timer

class Sprite(pygame.sprite.Sprite):
    def __init__(self, groups, image, pos, map_layer='object' ):
        super().__init__(groups)
        self.image = image
        self.rect = self.image.get_rect(topleft=pos)
        self.map_layer=map_layer
        self.hitbox=self.rect.copy()
        self.old_hitbox=self.hitbox

class TransitionSprite(Sprite):
    def __init__(self, groups, image, pos,spawn, target):
        super().__init__( groups, image, pos)
        self.spawn=spawn
        self.target=target
class CollidableSprite(Sprite):
    def __init__(self, groups, image, pos):
        super().__init__(groups, image, pos)
        self.hitbox = self.rect.inflate(0, -40)


class MonsterPatchSprite(Sprite):
    def __init__(self,groups, image, pos, player, biome, monsters,lvl, start_battle):
        self.biome=biome
        super().__init__(groups, image, pos, map_layer='object' if not self.biome=='sand' else 'coast')
        self.display_surf = pygame.display.get_surface()
        self.monsters=monsters
        self.player=player
        self.is_on=False
        self.hitbox=self.rect.inflate(-40,-40)
        self.monsters_list=[]
        self.lvl=lvl
        self.start_battle=start_battle


        self.catching=False

        self.roll=None
        self.found_monster = None

        #tint
        self.tint_on=False
        self.tint_surf=pygame.Surface((window_width, window_height))
        self.tint_speed=600
        self.tint_index=0
        self.tint_surf.fill('black')
        self.tint_surf.set_alpha(self.tint_index)

        #monster animation
        self.frame_index=0
        self.pokeball_index=0
        self.pokeball_frames=None
        self.monster_alpha_index=0

        #timer
        self.catch_timer=Timer(1000)
        self.prev_time = self.catch_timer.active

        for n in range(self.monsters.count(',') + 1):
            self.monsters_list.append(self.monsters.split(',')[n])


    def find(self):
        options=['find', '']
        weights=[1,5]

        if self.player.rect.colliderect(self.hitbox):

            if not self.is_on:
                result = choices(options, weights)
                if result[0]=='find':
                    self.found_monster= {0:Monster(choice(self.monsters_list), self.lvl)}
                    self.start_battle(self.found_monster,'wild' ,self.biome.split('.')[0])

            self.is_on=True
        else:
            self.is_on=False

    def catch(self, dt):
            options=['caught', 'no']
            chances=[1,5]
            self.roll=choices(options, chances)
            self.catch_timer.activate()
            self.pokeball_frames = pokeball_import('graphics', 'ui', 'grass')
            self.pokeball_index=0
            self.monster_display=True
    def catch_check(self, dt):
        # pokeball
        if self.pokeball_frames:
            if self.pokeball_index <len(self.pokeball_frames['pokeball'])-1 :
                self.pokeball_index += 12 * dt
            else:
                self.pokeball_index = len(self.pokeball_frames['pokeball'])-1
                self.monster_display=False
            self.pokeball_image = self.pokeball_frames['pokeball'][int(self.pokeball_index)]
            self.display_surf.blit(self.pokeball_image,
                                   self.pokeball_image.get_rect(center=(window_width / 2, window_height / 2)))

        if self.roll and not self.catch_timer:

            if self.roll[0] == 'caught':
                self.player.unblock()
                self.found_monster = None
                self.pokeball_frames = None
                self.roll=None

            elif self.roll[0] == 'no':
                self.roll = None



    def update(self, dt):
        self.find()
        self.catch_timer.update()
        self.catch_check(dt)


class AnimatedSprite(Sprite):
    def __init__(self, groups, frames, pos, map_layer='object'):
        super().__init__(groups, frames[0], pos, map_layer)
        self.frame_index=0
        self.frames=frames
    def animate(self, dt):
        self.frame_index+=dt*animation_speed
        self.image=self.frames[int(self.frame_index)%len(self.frames)]
    def update(self, dt):
        self.animate(dt)