

import pygame
from pygame import surface

from sprites import *
from groups import Allsprites
from settings import *
from entities import *
from support import *
from dialog import *
from game_data import *
from monster import  Monster
from monster_index import MonsterIndex
from battle import Battle
class Game():

    def __init__(self):
        pygame.init()
        self.display_surf=pygame.display.set_mode((window_width, window_height))
        self.clock=pygame.time.Clock()

       #bools
        self.is_running = True
        self.is_dialog_cooldown = False
        self.is_index=False
        self.is_transition = False
        self.is_battle=False
        # groups
        self.all_sprites=Allsprites()
        self.collision_group=pygame.sprite.Group()
        self.character_group=pygame.sprite.Group()
        self.transition_group=pygame.sprite.Group()
        self.grass_group=pygame.sprite.Group()

        #player_monsters
        self.player_monsters={
            0: Monster('Jacana', 20),
            1: Monster('Charmadillo', 20),
            2: Monster('Pluma', 20),
            3: Monster('Ivieron', 32),
            4: Monster('Cindrill', 16),
            5: Monster('Atrox', 10),
            6: Monster('Sparchu', 11),
            7: Monster('Gulfin', 9),
            8: Monster('Cleaf', 10),
            9: Monster('Pouch', 10),

        }

        self.dummy_monsters = {
            0: Monster('Jacana', 21),
            1: Monster('Charmadillo', 21),
            2: Monster('Pluma', 21),
            3: Monster('Ivieron', 32),
            4: Monster('Cindrill', 16),
            5: Monster('Atrox', 10),
            6: Monster('Sparchu', 11),
            7: Monster('Gulfin', 9),
            8: Monster('Cleaf', 10),
            9: Monster('Pouch', 10),

        }

        self.dialog_tree=None
        self.timers={'dialog timer':Timer(1000),
                     'transition timer': Timer(1000, func=self.load_transition),
                     'battle_cooldown':Timer(2000)}
        self.load_assets()
        self.maps = import_map('data', 'maps')
        self.setup(self.maps['world'], 'house')

        #transition
        self.tint_mode='untint'
        self.tint_surf=pygame.Surface((window_width, window_height))
        self.tint_progress=0
        self.tint_dir=-1
        self.tint_speed=6
        # overlays
        self.monster_index=MonsterIndex(self.player_monsters, self.fonts)
        self.battle=None
        self.is_battle = True

        self.player.block()
        self.battle = Battle(self.player_monsters, self.dummy_monsters, 'enemy', 'forest', self.fonts, self.end_battle)
    def load_assets(self):
        self.overworld_frames={'water': import_folder(join('graphics', 'tilesets', 'water')),
                                 'coast':coast_importer(24,12, 'graphics', 'tilesets','coast'),
                                'characters':character_import(join('graphics','characters'))}

        self.fonts= {'dialog':import_font('graphics', 'fonts', 'PixeloidSans'),
                     'regular':import_font('graphics', 'fonts', 'PixeloidSans', size=18),
                     'small':import_font('graphics', 'fonts', 'PixeloidSans', size=14),
                     'bold':import_font('graphics', 'fonts', 'dogicapixel',format='otf', size=20)}

    def input(self):
        keys = pygame.key.get_just_pressed()
        if not self.dialog_tree:
            for character in self.character_group:
                if check_relation(400 ,self.player,character ):

                        if keys[pygame.K_SPACE] and not self.is_dialog_cooldown:

                            self.player.block()

                            character.turn()
        if self.monster_index:
            if not self.is_index:
                if keys[pygame.K_m]:
                    self.is_index=True
                    self.player.block()
            elif self.is_index:
                if keys[pygame.K_m]:
                    self.is_index=False
                    self.player.unblock()

    def create_dialog(self, character):
        if not  self.dialog_tree and not self.is_battle:
            self.player.block()
            self.dialog_tree=DialogTree(character, self.player, self.all_sprites, self.fonts['dialog'], self.end_dialog, self.start_battle)

    def end_dialog(self, character):
        self.dialog_tree=None
        character.speed=0
        self.player.unblock()
        self.timers['dialog timer'].activate()
        self.is_dialog_cooldown=True
        character.can_rotate=True
        self.player.noticed=False

    def transition(self):

        for sprite in self.transition_group:
            if self.player.hitbox.colliderect(sprite.rect) and not self.is_transition:
                self.player.block()
                self.tint_mode='tint'

                self.is_transition=True

    def load_transition(self, dt):


        if self.is_transition:
            self.tint_progress += self.tint_speed + dt
            self.tint_surf.set_alpha(self.tint_progress)
            self.display_surf.blit(self.tint_surf, (0,0))

            for sprite in self.transition_group:
                if self.player.hitbox.colliderect(sprite.rect) :

                    if self.tint_progress>=255:

                        self.setup(self.maps[sprite.target[0]], sprite.spawn[0])
                        self.is_transition=False
                        self.tint_progress=0

    def start_battle(self, opponent_monsters, opponent_type, bg):
        self.is_battle = True
        self.battle=Battle(self.player_monsters, opponent_monsters, opponent_type,bg,self.fonts,self.end_battle )
        self.player.block()

    def end_battle(self):
        self.battle=None
        self.player.unblock()
        self.timers['battle_cooldown'].activate()


    def setup(self, tmx_map, player_start_pos):

        for group in (self.all_sprites, self.collision_group, self.character_group, self.transition_group):
            group.empty()

        #terrain
        for layer in ['Terrain', 'Terrain Top']:
            for x, y, image in tmx_map.get_layer_by_name(layer).tiles():
                Sprite(self.all_sprites,
                       image,
                      (x*tile_size, y*tile_size),
                       'ground')
        #Collision
        for obj in tmx_map.get_layer_by_name('Collisions'):
            Sprite((self.collision_group, self.all_sprites),
                   pygame.Surface((obj.width, obj.height), pygame.SRCALPHA),
                   (obj.x,obj.y))
        #Water
        for obj in tmx_map.get_layer_by_name('Water'):
            for x in range(int(obj.x),int(obj.x+obj.width ),tile_size):
                for y in range(int(obj.y), int(obj.y+obj.height), tile_size):
                    AnimatedSprite(self.all_sprites,
                                   self.overworld_frames['water'],
                                   (x, y),
                                   'water')
        #Coast
        for obj in tmx_map.get_layer_by_name('Coast'):
            AnimatedSprite(self.all_sprites,
                           self.overworld_frames['coast'][obj.properties['terrain']][obj.properties['side']],
                           (obj.x, obj.y),
                           'coast')
        #Objects
        for obj in tmx_map.get_layer_by_name('Objects'):
            if obj.name:
                Sprite((self.all_sprites),
                       obj.image,
                       (obj.x,obj.y),
                       'top')
            else:CollidableSprite((self.all_sprites, self.collision_group),
                       obj.image,
                       (obj.x,obj.y))
        #Transition
        for obj in tmx_map.get_layer_by_name('Transition'):
            TransitionSprite((self.transition_group, self.all_sprites),
                   pygame.Surface((obj.width, obj.height), pygame.SRCALPHA),
                   (obj.x, obj.y),
                             [obj.properties['pos'] if obj.properties['pos']else None],
                             [obj.properties['target'] if obj.properties['target'] else None]
                   )
        #Entities
        for obj in tmx_map.get_layer_by_name('Entities'):
            if obj.name=="Player" and obj.properties['pos']==player_start_pos :

                self.player=Player(self.all_sprites,
                                   (obj.x, obj.y),
                                   self.collision_group,
                                   self.overworld_frames['characters']['player'],
                                   obj.properties['direction'])

        for obj in tmx_map.get_layer_by_name('Entities'):
            if obj.name=='Character':
                self.character = Character((self.all_sprites, self. collision_group, self.character_group),
                                           (obj.x, obj.y),
                                           self.collision_group,
                                           self.overworld_frames['characters'][obj.properties['graphic']],
                                           obj.properties['direction'],
                                           self.player,
                                           TRAINER_DATA[obj.properties['character_id']],
                                           self.create_dialog,
                                           obj.properties['radius'],

                                           game=self)

        for obj in tmx_map.get_layer_by_name('Monsters'):
            MonsterPatchSprite((self.all_sprites, self.grass_group),
                                obj.image,
                                (obj.x, obj.y),
                                self.player,
                                obj.properties['biome'],
                               obj.properties['monsters'],
                               obj.properties['level'],

                               self.start_battle
                               )

    def run(self):
        while self.is_running:
            self.display_surf.fill('White')
            dt=self.clock.tick(120)/1000
            for event in pygame.event.get():
                if event.type==pygame.QUIT:
                    self.is_running=False
                    pygame.quit()
                    exit()
            #overlays
            self.all_sprites.draw(self.player)
            if self.dialog_tree:
                self.dialog_tree.update()

            if self.is_index:
                self.monster_index.update(dt)

            if self.battle:
                self.battle.update(dt)
            #func
            self.input()
            self.transition()
            self.load_transition(dt)
            #draw

            #timers

            if not self.timers['dialog timer']:
                self.is_dialog_cooldown = False
            for timer in self.timers.values():
                timer.update()
            if not self.timers['battle_cooldown'] and not self.battle:
                self.is_battle=False

            self.all_sprites.update(dt)
            pygame.display.update()


if __name__=='__main__':
    game=Game()
    game.run()