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

        #monsters_animation
        self.monsters_frames=monster_index_import('graphics', 'monsters')
        self.frame_index = 0
        self.monster_alpha_index = 0

        #pokeball
        self.pokeball_index = 0
        self.pokeball_frames = None
        self.roll=None
        #tint
        self.tint_on=True
        self.monster_caught=False
        self.tint_surf=pygame.Surface((window_width, window_height))
        self.tint_speed=600
        self.tint_index=0
        self.tint_surf.fill('black')
        self.tint_surf.set_alpha(self.tint_index)

        #timers
        self.timers={'pokeball_timer':Timer(1000)}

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

                    for entity in self.monsters:
                        for n in range(len(self.monsters[entity]) if len(self.monsters[entity])<3 else 3):
                            self.frame_index += dt * 2
                            self.monster_image = self.monsters_frames[self.monsters[entity][n].name][int(self.frame_index % 4)]

                            if entity=='opponent':
                                if self.opponent_type=='wild':
                                    self.monster_rect = self.monster_image.get_rect(center=(window_width * 5 / 6,window_height/2+100))
                                    if not self.monster_caught:
                                        if self.monster_alpha_index < 255:
                                            self.monster_alpha_index += 1000 * dt
                                        else:
                                            self.monster_alpha_index = 255
                                    if self.monster_caught:
                                        if self.monster_alpha_index > 0:
                                            self.monster_alpha_index -= 1000 * dt
                                        else:
                                            self.monster_alpha_index = 0
                                    self.monster_image.set_alpha(self.monster_alpha_index)
                            if entity == 'player':
                                self.monster_rect = self.monster_image.get_rect(center=(window_width * 1 / 6, 500 + n * 250))
                            #hp
                            max_hp_rect = (pygame.Rect(0, 0, 200, 5).
                                           move_to(bottomleft=(self.monster_rect.topleft+vector(0,-30))))
                            pygame.draw.rect(self.display_surf, 'black', max_hp_rect, 0, 5)
                            hp_rect = (pygame.Rect(0, 0, (200) * self.monsters[entity][n].hp / self.monsters[entity][n].max_hp, 5).
                                        move_to(bottomleft=(self.monster_rect.topleft+vector(0,-30))))
                            pygame.draw.rect(self.display_surf, colors['health'], hp_rect, 0, 5)
                            hp_text_surf = self.fonts['regular'].render(
                                f'HP: {self.monsters[entity][n].hp}/{self.monsters[entity][n].max_hp}',
                                False, 'Black')
                            hp_text_rect = hp_text_surf.get_rect(center=(max_hp_rect.center + vector(-40, -10)))
                            self.display_surf.blit(hp_text_surf,hp_text_rect)

                            #ep
                            max_ep_rect = (pygame.Rect(0, 0, 200, 5).
                                           move_to(bottomleft=(self.monster_rect.topleft )))
                            pygame.draw.rect(self.display_surf, 'black', max_ep_rect, 0, 5)
                            he_rect = (
                                pygame.Rect(0, 0, (200) * self.monsters[entity][n].ep / self.monsters[entity][n].max_ep,
                                            5).
                                move_to(bottomleft=(self.monster_rect.topleft )))
                            pygame.draw.rect(self.display_surf, colors['energy'], he_rect, 0, 5)
                            ep_text_surf = self.fonts['regular'].render(
                                f'EP: {self.monsters[entity][n].ep}/{self.monsters[entity][n].max_ep}',
                                False, 'Black')
                            ep_text_rect = ep_text_surf.get_rect(center=(max_ep_rect.center + vector(-40, -10)))
                            self.display_surf.blit(ep_text_surf, ep_text_rect)



                            self.display_surf.blit(self.monster_image, self.monster_rect)

    def catch(self):


        keys = pygame.key.get_just_pressed()
        if keys[pygame.K_SPACE]:

            options=['caught', 'no', 'flee']
            chances=[1,5,0.1]
            self.roll=choices(options, chances)
            self.timers['pokeball_timer'].activate()
            self.pokeball_frames = pokeball_import('graphics', 'ui', 'grass')
            self.pokeball_index=0
            self.monster_caught=False
    def catch_check(self, dt):
        # pokeball
        if self.pokeball_frames:
            if self.pokeball_index <len(self.pokeball_frames['pokeball'])-1 :
                self.pokeball_index += 12 * dt
            else:
                self.pokeball_index = len(self.pokeball_frames['pokeball'])-1
                self.monster_caught=True
            self.pokeball_image = self.pokeball_frames['pokeball'][int(self.pokeball_index)]
            self.display_surf.blit(self.pokeball_image,
                                   self.pokeball_image.get_rect(center=(window_width *5/6, window_height / 2)))

        if self.roll and not self.timers['pokeball_timer']:

            if self.roll[0] == 'caught':
                self.end_battle()
                self.roll=None
                print('caught')

            elif self.roll[0] == 'no':
                self.roll = None
                print('none')
            elif self.roll[0] == 'flee':
                self.end_battle()
                self.roll = None
                print('flee')


    def update(self, dt):
        self.display(dt)
        if self.opponent_type=='wild':

            self.catch()
            self.catch_check(dt)
        for timer in self.timers.values():
            timer.update()
