import pygame

from sprites import *

from settings import *
from support import *
from timer import Timer
from groups import BattleSprites
class Battle:
    def __init__(self, player_monsters, opponent_monsters,opponent_type, bg, fonts, end_battle):
        self.display_surf = pygame.display.get_surface()
        self.opponent_type=opponent_type
        self.bg_image=bg
        self.fonts=fonts
        self.end_battle=end_battle
        self.monsters={'player':player_monsters, 'opponent':opponent_monsters}
        self.monster_rect=None
        self.monster_rects={}
        self.highlight=False

        #groups
        self.battle_sprites=BattleSprites()
        self.player_sprites=pygame.sprite.Group()
        self.opponent_sprites = pygame.sprite.Group()


        #monsters
        self.monsters_frames=monster_index_import('graphics', 'monsters')
        self.frame_index = 0
        self.monster_alpha_index = 0
        self.current_monster=None

        #pokeball
        self.pokeball_index = 0
        self.pokeball_frames = None
        self.roll=None
        self.has_escaped=False
        self.pokeball_hide=False
        #tint
        self.tint_on=True
        self.monster_caught=False
        self.tint_surf=pygame.Surface((window_width, window_height))
        self.tint_speed=600
        self.tint_index=0
        self.tint_surf.fill('black')
        self.tint_surf.set_alpha(self.tint_index)

        #control
        self.selection_mode=None
        self.general_option=None
        self.selection_side='player'
        self.indexes={
            'general':0,
            'monster': 0,
            'attacks': 0,
            'switch': 0,
            'target': 0
        }

        #timers
        self.timers={'pokeball_timer':Timer(1000),
                     'free':Timer(3000),
                     }
        self.setup=True

    def input(self):
        keys=pygame.key.get_just_pressed()

        if keys[pygame.K_ESCAPE]:

            self.update_all_monsters('reasume')
            self.current_monster, self.selection_mode=None, None
            self.indexes['general']=0
            self.end_battle()
        if self.selection_mode and self.current_monster:
            match self.selection_mode:
                case 'general': limiter=len(BATTLE_CHOICES['full'])
                case 'attacks': limiter=len(self.current_monster.monster.held_abilities)
                case 'switch': limiter=len(self.monsters['player'])-3
            if keys[pygame.K_UP] :
                    self.indexes[self.selection_mode] = (self.indexes[self.selection_mode]-1)%limiter
            if keys[pygame.K_DOWN]:
                    self.indexes[self.selection_mode] = (self.indexes[self.selection_mode]+1)%limiter
            if keys[pygame.K_SPACE] :
                if self.indexes['general']==0:
                        self.selection_mode='attacks'
                if self.indexes['general']==1:
                        self.update_all_monsters('reasume')
                        self.current_monster, self.selection_mode=None,None
                        self.indexes['general']=0
                if self.indexes['general']==2:
                        self.selection_mode='switch'
                if self.indexes['general']==3:
                        pass


    def check_active(self):
        for monster_sprite in self.player_sprites.sprites()+self.opponent_sprites.sprites():
            if monster_sprite.monster.initiative>=100:
                self.update_all_monsters('pause')
                monster_sprite.monster.initiative=0
                self.current_monster=monster_sprite
                monster_sprite.monster.is_selected=True
                monster_sprite.set_highlight(True)
                if self.player_sprites in monster_sprite.groups():
                    self.selection_mode='general'
    def update_all_monsters(self, option):
        for monster_sprite in self.player_sprites.sprites()+self.opponent_sprites.sprites():
            monster_sprite.monster.paused=True if option=='pause' else False

    def display(self,dt):
        if self.monsters:
                if self.tint_on:
                    self.tint_index += self.tint_speed * dt
                    self.display_surf.blit(self.tint_surf, self.tint_surf.get_rect(topleft=(0,0)))
                    self.tint_surf.set_alpha(self.tint_index)

                if self.tint_index >=255:
                    self.tint_on=False
                    #background
                    self.background_image = import_image('graphics', 'backgrounds', self.bg_image)
                    self.background_image=pygame.transform.rotozoom(self.background_image, 0 ,2)
                    self.display_surf.blit(self.background_image, self.background_image.get_rect(topleft=(0,0)))
                   # monster

                    if self.setup:
                        for entity in self.monsters:
                            for n in range(len(self.monsters[entity]) if len(self.monsters[entity])<3 else 3):
                                self.create_monster(n, self.monsters[entity][n], n, entity)
                        self.setup=False


    def create_monster(self, index,monster, pos_index, entity):
        frames=self.monsters_frames[monster.name]

        if entity=='player':
            group=(self.player_sprites, self.battle_sprites)
            pos=BATTLE_POSITIONS['left'][pos_index]
            frames = {state: [pygame.transform.flip(frame, True, False) for frame in frames] for state, frames in frames.items()}
        else:
            group = (self.opponent_sprites, self.battle_sprites)
            pos = BATTLE_POSITIONS['right'][pos_index]

        MonsterSprite(pos, frames, group, monster , index, pos_index, entity, self.apply_attack, self.create_monster, self.display_surf)

        #ui
        MonsterNameSprite(pos, self.battle_sprites, monster, index, entity, self.fonts['regular'])
        MonsterLvlSprite(pos, self.battle_sprites, monster, index, entity,self.fonts['regular'])
        MonsterStatSprite(pos, group, monster, index, entity, self.fonts['regular'], self.display_surf)

    def apply_attack(self):
        pass

    def catch(self):
        keys = pygame.key.get_just_pressed()
        if keys[pygame.K_SPACE]:
            self.has_escaped=False
            self.pokeball_hide=False

            options=['caught', 'no', 'flee']
            chances=[1,5,0.1]
            self.roll=choices(options, chances)
            self.timers['pokeball_timer'].activate()
            self.pokeball_frames = pokeball_import('graphics', 'ui', 'grass')
            self.pokeball_index=0
            for monster in self.battle_sprites:
                if monster.entity != 'player':
                    monster.is_hiding = False
    #UI

    def draw_ui(self):
        if self.current_monster:
            if self.selection_mode=='general':
                self.draw_general()
            if self.selection_mode=='attacks':
                self.draw_attacks()
            if self.selection_mode=='switch':
                self.draw_switch()

    def draw_general(self):
        if self.selection_mode=='general':
            if self.opponent_type != 'wild':
                for index, data in enumerate(BATTLE_CHOICES['full'].items()):
                    icon=import_image('graphics','ui', (data[1]['icon'] if index!=self.indexes['general'] else f'{data[1]['icon']}_highlight'))
                    icon_rect=icon.get_rect(center=(self.current_monster.rect.center+data[1]['pos']))
                    self.display_surf.blit(icon, icon_rect)
    def draw_attacks(self):
        width=120
        height=200
        bg_color='white'
        bg_rect=pygame.Rect(self.current_monster.rect.topright, (width, height))
        pygame.draw.rect(self.display_surf, bg_color, bg_rect, 0 ,5)

        for index, (name, data) in enumerate(self.current_monster.monster.held_abilities.items()):
            if self.indexes['attacks'] >3:
                offset=self.indexes['attacks'] -3
            else:
                offset=0
            # bg
            bg = pygame.Rect(bg_rect.topleft + vector(0, (index - offset) * height / 4), (width, height / 4))
            text_surf=self.fonts['regular'].render(name, False,
                                                   (colors['picked_grey'] if self.indexes['attacks'] != index else
                                                    (colors[data['element']] if data['element'] !='normal' else
                                                     colors['grey'])))
            text_rect=text_surf.get_rect(topleft=(bg_rect.topleft +vector(10, (index-offset)*height/4 )))
            if bg_rect.colliderect(text_rect):
                pygame.draw.rect(self.display_surf, ('white' if self.indexes['switch'] + 3 != index
                                                     else colors['dark_white']), bg, 0,
                                                    (3 if self.indexes['switch']  != 0 or self.indexes['switch'] !=
                                                    len(self.monsters['player']) else 0))
                self.display_surf.blit(text_surf, text_rect)


    def draw_switch(self):
        width = 240
        height = 300
        bg_color = 'white'
        bg_rect = pygame.Rect(self.current_monster.rect.topright, (width, height))
        pygame.draw.rect(self.display_surf, bg_color, bg_rect, 0, 5)
        monster_icons=import_folder_dict('graphics','icons')
        for index , monster in self.monsters['player'].items():
            if index>2:
                if self.indexes['switch'] > 3:
                    offset = self.indexes['switch'] - 3
                else:
                    offset = 0
                #text
                text=self.fonts['regular'].render(f'{monster.name}({monster.lvl})', False,
                                                  ('Black' if self.indexes['switch']+3!=index
                                                   else colors['chosen']))
                text_rect=text.get_rect(topleft=(bg_rect.topleft +vector(90, 10+ (index-offset-3)*height/4 )))
                #bg
                bg=pygame.Rect(bg_rect.topleft+vector(0, (index-offset-3)*height/4), (width, height/4))

                #icon
                icon=monster_icons[monster.name]
                icon_rect=icon.get_rect(topleft=(bg_rect.topleft +vector(5,  5+(index-offset-3)*height/4 )))

                if bg_rect.colliderect(text_rect):
                    pygame.draw.rect(self.display_surf,('white' if self.indexes['switch']+3!=index
                                                   else colors['dark_white']),bg,0,
                                                    (3 if self.indexes['switch']+3!=3 or self.indexes['switch']+3!=
                                                     len(self.monsters['player']) else 0))
                    self.display_surf.blit(text, text_rect)
                    self.display_surf.blit(icon, icon_rect)

                    #bars
                    bar_draw(self.display_surf,
                             pygame.Rect(text_rect.bottomleft, (100,4)),
                             monster.max_hp,
                             monster.hp,
                             colors['health'],
                             'white',
                             )
                    bar_draw(self.display_surf,
                             pygame.Rect(text_rect.bottomleft+vector(0,7), (100, 4)),
                             monster.max_ep,
                             monster.ep,
                             colors['energy'],
                             'white',
                             )

    def catch_check(self, dt):
        # pokeball
        if self.pokeball_frames :
            if self.pokeball_index <len(self.pokeball_frames['pokeball'])-1 :
                self.pokeball_index += 12 * dt
            else:
                        self.pokeball_index = len(self.pokeball_frames['pokeball'])-1
                        for monster in self.battle_sprites:
                            if monster.entity !='player':
                                monster.is_hiding=True

            self.pokeball_image = self.pokeball_frames['pokeball'][int(self.pokeball_index)]

            if not self.pokeball_hide:
                self.display_surf.blit(self.pokeball_image,
                                       self.pokeball_image.get_rect(center=(window_width *4.6/6, window_height / 3)))

        if self.roll and not self.timers['pokeball_timer']:

            if self.roll[0] == 'caught':
                self.end_battle()
                self.roll=None
                print('caught')

            elif self.roll[0] == 'no':
                self.roll = None
                self.timers['free'].activate()
                self.has_escaped=True

            elif self.roll[0] == 'flee':
                self.end_battle()
                self.roll = None
                print('flee')

    def update(self, dt):

        #default
        self.display(dt)
        self.input()
        # update
        self.battle_sprites.update(dt)

        #monsters
        self.check_active()


        #catching
        if self.opponent_type=='wild':
            self.catch()
            self.catch_check(dt)
            if not self.timers['free'] and self.has_escaped:
                for monster in self.battle_sprites:
                    if monster.entity != 'player':
                        monster.is_hiding = False
                        self.pokeball_hide=True


        #drawing
        self.battle_sprites.draw()
        self.draw_ui()

        #timers
        for timer in self.timers.values():
            timer.update()
