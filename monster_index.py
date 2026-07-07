import pygame

from settings import *
from support import *
class MonsterIndex:
    def __init__(self, monsters, fonts):
        self.display_surf=pygame.display.get_surface()
        self.fonts=fonts
        self.monsters=monsters
        self.chosen_index=None
        #tint
        self.tint_surf=pygame.Surface((window_width, window_height))
        self.tint_surf.set_alpha(200)

        # dimensions
        self.main_rect=pygame.Rect(0,0, window_width*0.4, window_height*0.6).move_to(center=(window_width/2, window_height/2))
        self.screen_rect=pygame.Rect(0,0, self.main_rect.width*0.7, self.main_rect.height*0.34).move_to(topright=self.main_rect.topright)

        #list
        self.visible_items=6
        self.current_index = 0
        self.list_width=self.main_rect.width*0.3
        self.list_height=self.main_rect.height/self.visible_items

        #stats_list
        self.stat_list_height=self.list_height/2
        self.stat_list_width=self.list_width*0.6

        #animation
        self.monsters_frames=monster_index_import('graphics','monsters')
        self.frame_index=0

        #imports
        self.ui_images = import_folder_dict('graphics', 'ui')

    def input(self):
        keys=pygame.key.get_just_pressed()
        if keys[pygame.K_DOWN] and self.current_index<len(self.monsters)-1:
            self.current_index+=1
        if keys[pygame.K_UP] and self.current_index>0:
            self.current_index-=1
        if keys[pygame.K_SPACE]:
            if self.chosen_index is None:

                self.chosen_index=self.current_index
            else:
                current_monster=self.monsters[self.current_index]
                chosen_monster=self.monsters[self.chosen_index]
                self.monsters[self.current_index]=chosen_monster
                self.monsters[self.chosen_index]=current_monster
                self.chosen_index = None

    def display_list(self):
        chosen_color=colors['chosen']

        for index, monster in self.monsters.items():
                if self.current_index>=self.visible_items:
                    delta= self.current_index - self.visible_items + 1
                else:delta=0

                list_rect=pygame.Rect(self.main_rect.left, (self.main_rect.top + (index - delta) * self.list_height), self.list_width, self.list_height)
                info_surf=self.fonts['regular'].render(f'{monster.name}', False, (chosen_color if self.chosen_index is not None and self.chosen_index == index else 'white'))


                if list_rect.colliderect(self.main_rect):

                    pygame.draw.rect(self.display_surf, colors['light_grey'] if not index==self.current_index else colors['picked_grey'], list_rect, 0,
                                     border_top_left_radius=20 if list_rect.top==self.main_rect.top else 0,
                                     border_bottom_left_radius=20 if list_rect.bottom==self.main_rect.bottom else 0)
                    self.display_surf.blit(monster.icon, monster.icon.get_rect(center=list_rect.center-vector(40,0)))
                    self.display_surf.blit(info_surf, info_surf.get_rect(center=list_rect.center+vector(45,0)))
        #shadow
        shadow_surf=pygame.Surface((8,self.main_rect.height))
        shadow_surf.fill('black')
        shadow_surf.set_alpha(80)
        self.display_surf.blit(shadow_surf, (self.main_rect.left+self.list_width-8, self.main_rect.top))
    def screen(self, dt):
        #animation
        self.frame_index += dt * 6
        monster_surf=self.monsters_frames[self.monsters[self.current_index].name][int(self.frame_index % 4)]
        self.display_surf.blit(monster_surf,monster_surf.get_rect(center=self.screen_rect.center) )
        #name
        name_surf=self.fonts['bold'].render(f'{self.monsters[self.current_index].name}', False, 'white')
        self.display_surf.blit(name_surf, name_surf.get_rect(topleft=self.screen_rect.topleft+vector(20,20)))
        #element
        element_surf=self.fonts['regular'].render(f'{self.monsters[self.current_index].base_stats['element']}', False, 'White')
        self.display_surf.blit(element_surf, element_surf.get_rect(bottomright=self.screen_rect.bottomright+vector(-20,-20)))
        #lvl
        lvl_surf = self.fonts['regular'].render(f'lvl: {self.monsters[self.current_index].lvl}', False, 'White')
        self.display_surf.blit(lvl_surf,lvl_surf.get_rect(bottomleft=self.screen_rect.bottomleft + vector(20, -20)))
        max_exp_rect=pygame.Rect(0,0,80,5).move_to(bottomleft=self.screen_rect.bottomleft+vector(20,-10))
        pygame.draw.rect(self.display_surf, colors['grey'], max_exp_rect)
        exp_width=(80 * (self.monsters[self.current_index].experience / self.monsters[self.current_index].exp()))
        exp_rect=pygame.Rect(0,0,exp_width,5).move_to(bottomleft=self.screen_rect.bottomleft+vector(20,-10))

        pygame.draw.rect(self.display_surf, 'white', exp_rect)

    def monster_info(self):
        #HP
        #max
        max_hp_rect=pygame.Rect(0,0,self.screen_rect.width / 2.4 , 30).move_to(
            topleft=(self.screen_rect.bottomleft + vector(20 , 20)))
        pygame.draw.rect(self.display_surf, 'black', max_hp_rect,0,5)
        #current
        hp_rect = pygame.Rect(0, 0, (self.screen_rect.width/2.4) * self.monsters[self.current_index].hp / self.monsters[self.current_index].max_hp, 30).move_to(
            topleft=(self.screen_rect.bottomleft + vector(20, 20)))
        pygame.draw.rect(self.display_surf, colors['health'], hp_rect, 0, 5)
        #text
        hp_text_surf=self.fonts['regular'].render(f'HP: {self.monsters[self.current_index].hp}/{self.monsters[self.current_index].max_hp}', False, 'White')
        hp_text_rect=hp_text_surf.get_rect(center=(max_hp_rect.center +vector(-40, 0)))
        self.display_surf.blit(hp_text_surf, hp_text_rect)
        #EP
        # max
        max_ep_rect = pygame.Rect(0, 0, self.screen_rect.width / 2.4, 30).move_to(
            topleft=(self.screen_rect.bottomleft + vector(self.screen_rect.width/2, 20)))
        pygame.draw.rect(self.display_surf, 'black', max_ep_rect, 0, 2)
        # current
        ep_rect = pygame.Rect(0, 0, (self.screen_rect.width/2.4) * self.monsters[self.current_index].ep / self.monsters[self.current_index].max_ep, 30).move_to(
            topleft=(self.screen_rect.bottomleft + vector(self.screen_rect.width / 2, 20)))
        pygame.draw.rect(self.display_surf, colors['energy'], ep_rect, 0, 2)
        # text
        ep_text_surf = self.fonts['regular'].render(
            f'EP: {self.monsters[self.current_index].ep}/{self.monsters[self.current_index].max_ep}', False, 'White')
        ep_text_rect = hp_text_surf.get_rect(center=(max_ep_rect.center + vector(-40, 0)))
        self.display_surf.blit(ep_text_surf, ep_text_rect)

        #Stats text
        front_text_surf = self.fonts['regular'].render('Stats', False, 'white')
        front_text_rect = front_text_surf.get_rect(
            topleft=(self.screen_rect.bottomleft + vector(20 , 70)))
        self.display_surf.blit(front_text_surf, front_text_rect)

        for index, stat in list(enumerate(self.monsters[self.current_index].base_stats.items())):
           if index !=0:
               #icon
                icon_surf=self.ui_images[stat[0]]
                icon_rect=icon_surf.get_rect(topleft=self.screen_rect.bottomleft+vector(20,65+index*self.stat_list_height))
                self.display_surf.blit(icon_surf, icon_rect)
                #name
                name_surf=self.fonts['regular'].render(stat[0], False, 'white')
                name_rect =name_surf.get_rect(topleft=self.screen_rect.bottomleft + vector(50, 50 + index * self.stat_list_height))
                self.display_surf.blit(name_surf, name_rect)
                # chars
                max_char_rect=pygame.Rect(0,0, self.stat_list_width, 5).move_to(topleft=self.screen_rect.bottomleft + vector(50, 75 + index * self.stat_list_height))
                pygame.draw.rect(self.display_surf, 'black', max_char_rect)

                char_rect=pygame.Rect(0,0, self.stat_list_width*stat[1]/30, 5).move_to(topleft=self.screen_rect.bottomleft + vector(50, 75 + index * self.stat_list_height))

                pygame.draw.rect(self.display_surf, 'white', char_rect)
    def abilites(self):


        front_text_surf =self.fonts['regular'].render('Ability', False, 'white')
        front_text_rect = front_text_surf.get_rect(topleft=(self.screen_rect.bottomleft +vector(self.screen_rect.width/2, 70)))
        self.display_surf.blit(front_text_surf, front_text_rect)
        for index , ability in list(enumerate(self.monsters[self.current_index].abilities.items())):
            #text
            text_surf=self.fonts['regular'].render(ability[1], False, 'black')
            text_rect=text_surf.get_rect(topleft=(front_text_rect.topleft+vector(150*(index%2),50+30*(index if index%2==0 else index-1))))
            #rects
            background_rect=pygame.Rect(0,0, text_rect.width+10, 40).move_to(center=text_rect.center)

            pygame.draw.rect(self.display_surf, colors[self.monsters[self.current_index].attack[ability[1]]['element']], background_rect, 0, 3)



            self.display_surf.blit(text_surf, text_rect)


    def update(self,dt):
        self.monsters[self.current_index].update()

        self.input()
        self.display_surf.blit(self.tint_surf, (0,0))
        pygame.draw.rect(self.display_surf, colors['grey'], self.main_rect, 0, 20)
        pygame.draw.rect(self.display_surf, colors[self.monsters[self.current_index].base_stats['element']], self.screen_rect, 0, border_top_right_radius=20)
        self.display_list()
        self.monster_info()
        self.abilites()
        self.screen(dt)




        