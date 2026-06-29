

import pygame
from sprites import *
from groups import Allsprites
from settings import *
from entities import *
from support import *
from dialog import *
from game_data import *
class Game():

    def __init__(self):
        pygame.init()
        self.display_surf=pygame.display.set_mode((window_width, window_height))
        self.clock=pygame.time.Clock()
        self.is_running=True



        #groups
        self.all_sprites=Allsprites()
        self.collision_group=pygame.sprite.Group()
        self.character_group=pygame.sprite.Group()
        self.transition_group=pygame.sprite.Group()


        self.dialog_tree=None
        self.is_dialog_cooldown = False
        self.is_transition=False

        self.timers={'dialog timer':Timer(1000),
                     'transition timer': Timer(1000, func=self.load_transition)}

        self.load_assets()
        self.maps = import_map('data', 'maps')

        self.setup(self.maps['world'], 'house')




    def input(self):
        keys = pygame.key.get_just_pressed()
        if not self.dialog_tree:
            for character in self.character_group:
                if check_relation(400 ,self.player,character ):

                        if keys[pygame.K_SPACE] and not self.is_dialog_cooldown:

                            self.player.block()
                            print(character.distance)
                            print(character.rect.center)
                            print(self.player.rect.center)
                            print(character.player == self.player)
                            character.turn()

    def create_dialog(self, character):
        if not  self.dialog_tree:
            self.dialog_tree=DialogTree(character, self.player, self.all_sprites, self.fonts['dialog'], self.end_dialog)

    def end_dialog(self, character):
        self.dialog_tree=None
        character.speed=0
        self.player.unblock()
        self.timers['dialog timer'].activate()
        self.is_dialog_cooldown=True
        character.can_rotate=True
        self.player.noticed=False
    def load_assets(self):
        self.overworld_frames={'water': import_folder(join('graphics', 'tilesets', 'water')),
                                 'coast':coast_importer(24,12, 'graphics', 'tilesets','coast'),
                                'characters':character_import(join('graphics','characters'))}

        self.fonts= {'dialog':import_font('graphics', 'fonts', 'PixeloidSans')}

    def transition(self):

        for sprite in self.transition_group:
            if self.player.hitbox.colliderect(sprite.rect) and not self.is_transition:
                self.player.block()
                self.timers['transition timer'].activate()
                self.is_transition=True

    def load_transition(self):

        for sprite in self.transition_group:
            if self.player.hitbox.colliderect(sprite.rect) :

                self.setup(self.maps[sprite.target[0]], sprite.spawn[0])
                self.is_transition=False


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
            MonsterPatchSprite(self.all_sprites,
                                obj.image,
                                (obj.x, obj.y),
                                self.player,
                                obj.properties['biome'])

    def run(self):
        while self.is_running:
            dt=self.clock.tick(120)/1000
            for event in pygame.event.get():
                if event.type==pygame.QUIT:
                    self.is_running=False
                    pygame.quit()
                    exit()

            self.display_surf.fill('White')

            if self.dialog_tree:
                self.dialog_tree.update()
            self.all_sprites.draw(self.player)
            self.all_sprites.update(dt)
            self.input()
            for timer in self.timers.values():
                timer.update()

            self.transition()
            if not self.timers['dialog timer']:
                self.is_dialog_cooldown = False
            self.timers['dialog timer'].update()


            pygame.display.update()

if __name__=='__main__':
    game=Game()
    game.run()