import pygame
from requests.packages import target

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

        #attacks
        self.attack_frames = import_attack('graphics','attacks')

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
        self.selected_attack=None
        self.is_switch=False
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
                     'opponent attack':Timer(600, func=self.opponent_attack)
                     }
        self.setup=True


    def check_active(self):
        for monster_sprite in self.player_sprites.sprites()+self.opponent_sprites.sprites():
            if monster_sprite.monster.initiative>=100 +(1 if monster_sprite in self.opponent_sprites.sprites() else 0):
                self.update_all_monsters('pause')
                monster_sprite.monster.initiative=0
                self.current_monster=monster_sprite
                monster_sprite.monster.is_selected=True
                monster_sprite.set_highlight(True)
                if self.player_sprites in monster_sprite.groups():
                    self.selection_mode='general'
                else:
                    self.selection_side='opponent'
                    self.timers['opponent attack'].activate()
                monster_sprite.monster.recive_ep()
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

        monster_sprite=MonsterSprite(pos, frames, group, monster , index, pos_index, entity, self.apply_attack, self.create_monster, self.display_surf)

        #ui
        MonsterNameSprite(pos, self.battle_sprites, monster_sprite, index, entity, self.fonts['regular'])
        MonsterLvlSprite(pos, self.battle_sprites, monster_sprite, index, entity,self.fonts['regular'])
        MonsterStatSprite(pos, self.battle_sprites, monster_sprite, index, entity, self.fonts['regular'], self.display_surf)


    def input(self):
        keys=pygame.key.get_just_pressed()

        if keys[pygame.K_ESCAPE] and self.selection_mode=='general' :

            self.update_all_monsters('resume')
            self.current_monster, self.selection_mode=None, None
            self.indexes['general']=0
            self.end_battle()
            for monsters in self.monsters.values():
                for monster in monsters.values():
                    monster.is_selected = False
        if self.selection_mode and self.current_monster:
            match self.selection_mode:
                case 'general': limiter=len(BATTLE_CHOICES['full'])
                case 'attacks': limiter=len(self.current_monster.monster.get_ability(False))
                case 'switch': limiter=len(self.monsters['player'])-3
                case 'target': limiter = len(self.player_sprites) if self.selection_side=='player' else len( self.opponent_sprites)
            if keys[pygame.K_UP] :
                    self.indexes[self.selection_mode] = (self.indexes[self.selection_mode]-1)%limiter
            if keys[pygame.K_DOWN]:
                    self.indexes[self.selection_mode] = (self.indexes[self.selection_mode]+1)%limiter
            if self.selection_mode == 'target':

                sprite_group_highlight = self.player_sprites if self.selection_side == 'player' else self.opponent_sprites
                sprites_highlight = {sprite.pos_index: sprite for sprite in sprite_group_highlight}
                monster_highlight = sprites_highlight[list(sprites_highlight.keys())[self.indexes['target']]]
                for index, monster in sprites_highlight.items():
                    monster.monster.is_selected=(True if monster==monster_highlight else False)

            if keys[pygame.K_SPACE] :
                if self.selection_mode=='target':
                        sprite_group=self.player_sprites if self.selection_side=='player' else self.opponent_sprites
                        sprites={sprite.pos_index: sprite for sprite in sprite_group}
                        monster_sprite=sprites[list(sprites.keys())[self.indexes['target']]]
                        monster_sprite.set_highlight(True)
                        self.apply_attack(monster_sprite, self.selected_attack,monster_sprite.pos_index, self.selection_side )


                if self.selection_mode=='attacks':

                    self.selection_mode='target'
                    self.selected_attack=self.current_monster.monster.get_ability(False)[self.indexes['attacks']]
                    self.selection_side=self.selected_attack['target']

                if self.selection_mode=='general':

                    if self.indexes['general']==0:
                        if len(self.current_monster.monster.get_ability(False)) > 0:
                            self.selection_mode='attacks'
                        else:self.selection_mode='general'
                    if self.indexes['general']==1:
                            self.current_monster.is_defending=True
                            self.update_all_monsters('resume')
                            self.current_monster, self.selection_mode=None,None
                            self.indexes['general']=0
                    if self.indexes['general']==2:
                            self.selection_mode='switch'
                    if self.indexes['general']==3:
                            pass
                if self.selection_mode=='switch':

                    if self.is_switch:
                        index = self.current_monster.pos_index

                        self.player_sprites.remove(self.current_monster)
                        self.current_monster.dead()

                        self.create_monster(index,self.monsters['player'][self.indexes['switch']+3],index,'player' )


                        from_monster = self.monsters['player'][index]
                        to_monster = self.monsters['player'][self.indexes['switch'] + 3]
                        self.monsters['player'][index] = to_monster
                        self.monsters['player'][self.indexes['switch'] + 3] = from_monster
                        self.update_all_monsters('resume')
                        self.player_sprites.sprites()[index]=0

                        
                        self.current_monster, self.selection_mode=None, None
                        self.is_switch = False


                    else:self.is_switch=True
            if keys[pygame.K_ESCAPE]:
                self.selection_mode='general'

    def apply_attack(self, target, attack, pos_index, side):
        self.current_monster.set_attack()
        AttackSprite(self.battle_sprites,target, pos_index, attack, side, self.attack_frames)

        amount=attack['amount']
        current_element=self.current_monster.monster.element
        target_element=target.monster.element

        multiply=1
        match (current_element, target_element)  :
            case  ('fire','plant')|('plant','water')|('water','fire'): multiply*=2
            case ('fire','water')|('plant','fire')|('water','plant'): multiply*=0.5

        defense=1-target.monster.base_stats['defense']/2000
        if target.is_defending:
            defense*=0.2
        defense=max(0, min(defense, 1))

        damage=amount*multiply*defense*self.current_monster.monster.base_stats['attack']*self.current_monster.monster.lvl*0.7
        target.monster.hp-=int(damage)
        self.current_monster.monster.is_selected = False
        target.is_selected=False
        self.update_all_monsters('reasume')
        self.current_monster.monster.drain_energy(attack)

        self.current_monster, self.selection_mode = None, None

        self.check_alive()
    def opponent_attack(self):
        if self.current_monster:
            decisions=('attack', 'defense')
            decisions_weights=(2,1)
            decision=choices(decisions, decisions_weights)[0]
            abilities=self.current_monster.monster.get_ability(False)
            if decision=='attack':

                if len(abilities)>0:
                    attack = choice(abilities)
                    side='player' if attack['target']=='opponent' else 'opponent'
                    target=choice(self.opponent_sprites.sprites() if side=='opponent' else self.player_sprites.sprites())


                    self.apply_attack(target, attack, target.pos_index,side )

                else:
                    self.current_monster.is_defending = True
                    self.update_all_monsters('reasume')
                    self.current_monster, self.selection_mode = None, None

            elif decision=='defense':
                self.current_monster.is_defending = True
                self.update_all_monsters('reasume')

                self.current_monster, self.selection_mode = None, None
    def check_alive(self):
        for monster_sprite in self.player_sprites.sprites()+self.opponent_sprites.sprites():
            if monster_sprite.monster.hp <=0:
                print(f'{monster_sprite.monster} is dead' )
                monster_sprite.timers['death timer'].activate()
                if monster_sprite in self.opponent_sprites:
                    self.opponent_sprites.remove(monster_sprite)

                if monster_sprite in self.player_sprites:
                    self.player_sprites.remove(monster_sprite)


                self.indexes= {key:0 for key in self.indexes.keys()}
    def check_end_battle(self):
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

        for index,  attack in enumerate(self.current_monster.monster.get_ability(False)):
            if self.indexes['attacks'] >3:
                offset=self.indexes['attacks'] -3
            else:
                offset=0


            bg = pygame.Rect(bg_rect.topleft + vector(0, (index - offset) * height / 4), (width, height / 4))
            text_surf=self.fonts['regular'].render(attack['name'], False,
                                                   (colors['picked_grey'] if self.indexes['attacks'] != index else
                                                    (colors[attack['element']] if attack['element'] !='normal' else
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
        #print(f"opponent:{self.opponent_sprites}"
         #     f"player:{self.player_sprites}")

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
