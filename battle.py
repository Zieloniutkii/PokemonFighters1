from sprites import *

from settings import *
from support import *
from timer import Timer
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

        #groups
        self.battle_sprites=pygame.sprite.Group()
        self.player_sprites=pygame.sprite.Group()
        self.opponent_sprites = pygame.sprite.Group()


        #monsters_animation
        self.monsters_frames=monster_index_import('graphics', 'monsters')
        self.frame_index = 0
        self.monster_alpha_index = 0
        self.selected_monster=None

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

        #timers
        self.timers={'pokeball_timer':Timer(1000),
                     'free':Timer(3000)}

        self.setup=True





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
        self.display(dt)
    
        self.battle_sprites.update(dt)
        self.battle_sprites.draw(self.display_surf)
        if self.opponent_type=='wild':
            self.catch()
            self.catch_check(dt)
            if not self.timers['free'] and self.has_escaped:
                for monster in self.battle_sprites:
                    if monster.entity != 'player':
                        monster.is_hiding = False
                        self.pokeball_hide=True


        for timer in self.timers.values():
            timer.update()
