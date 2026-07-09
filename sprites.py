import pygame
from pygame.surface import Surface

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
        for n in range(self.monsters.count(',')+1):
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

    def update(self, dt):
        self.find()
class BattleSprites(pygame.sprite.Sprite):
        def __init__(self, pos, group, monster, index, entity, font):
            super().__init__(group)
            self.pos = pos
            self.monster = monster
            self.index = index
            self.entity = entity
            self.font = font
            self.padding = 10
            if entity == 'player':
                self.dir = 1
            else:
                self.dir = -1
            self.is_hiding = False
            # tilt
            self.tilt_index = 255
            self.tilt_speed = 500

        def catch(self, dt):
            if self.is_hiding:
                self.tilt_index -= self.tilt_speed * dt
                if self.tilt_index < 0:
                    self.tilt_index = 0

        def appear(self, dt):
            if not self.is_hiding:
                self.tilt_index += self.tilt_speed * dt
                if self.tilt_index > 255:
                    self.tilt_index = 255

        def update(self, dt):
            self.catch(dt),
            self.appear(dt)
            self.image.set_alpha(self.tilt_index)


class MonsterSprite(BattleSprites):
    def __init__(self, pos, frames, groups, monster, index, pos_index, entity, apply_attack, create_monster, surf):
        super().__init__(pos, groups, monster, index, entity, font=None)
        self.pos_index=pos_index
        self.frame_index, self.frames, self.state = 0, frames, 'idle'
        self.target_sprite = None
        self.current_attack = None
        self.apply_attack = apply_attack
        self.create_monster = create_monster
        self.display_surf=surf
        # sprite setup
        self.image = self.frames[self.state][self.frame_index]
        self.rect = self.image.get_frect(center=pos)
    def selected(self):
        mouse=pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse):
            mask=pygame.mask.from_surface(self.image)
            mask_surf=mask.to_surface(setcolor='white', unsetcolor='black')
            mask_surf.set_colorkey('black')
            for dx ,dy in ((-3,0),(3,0),(0,-3),(0,3)):
                self.display_surf.blit(mask_surf, (dx+self.rect.x,dy+self.rect.y))

    def animate(self, dt):
        if not self.is_hiding:
                self.frame_index+=dt*6
                self.image=self.frames[self.state][int(self.frame_index%len(self.frames))]

    def update(self, dt):
        self.catch(dt),
        self.appear(dt)
        self.animate(dt)
        self.selected()
        self.image.set_alpha(self.tilt_index)

class MonsterNameSprite(BattleSprites):
    def __init__(self,pos, group, monster, index, entity,font):
        super().__init__(pos, group, monster, index, entity,font)

    def update(self,dt):

            self.text = self.font.render(self.monster.name, False, 'Black')
            width = self.text.width + self.padding
            height = self.text.height

            self.text_surf = pygame.Surface((width, height), pygame.SRCALPHA)
            self.text_surf.fill((0, 0, 0, 0))
            pygame.draw.rect(self.text_surf, 'White', self.text_surf.get_rect(topleft=(0, 0)), width=0, border_radius=5)
            self.text_surf.blit(self.text, self.text.get_rect(center=(width / 2, height / 2)))

            self.image = self.text_surf
            self.rect = self.image.get_rect(center=(self.pos - vector(self.dir * 100, 100)))


            self.catch(dt)
            self.appear(dt)
            self.image.set_alpha(int(self.tilt_index))


class MonsterLvlSprite(BattleSprites):
    def __init__(self,pos, group, monster, index, entity,font):
        super().__init__(pos, group, monster, index, entity,font)

    def update(self,dt):
        self.text=self.font.render(f"lvl: {self.monster.lvl}",False, 'Black')
        width=self.text.width+self.padding
        height=self.text.height
        surf=pygame.Surface((width, height),pygame.SRCALPHA)
        surf.fill((0,0,0,0))
        pygame.draw.rect(surf,'White', surf.get_rect(topleft=(0,0)),0,2)
        surf.blit(self.text, self.text.get_rect(center=(width/2, height/2)))
        self.image=surf
        self.rect=self.image.get_rect(center=(self.pos -vector(self.dir*100, 80)))

        self.appear(dt)
        self.catch(dt),

        self.image.set_alpha(self.tilt_index)


class MonsterStatSprite(BattleSprites):
    def __init__(self,pos, group, monster, index, entity,font, surf):
        super().__init__(pos, group, monster, index, entity,font)
        self.display_surf=surf
        self.tilt_speed=10000

    def hp(self):
        # hp
        text = self.font.render(f'HP: {self.monster.hp}/{self.monster.max_hp}', False, 'Black')
        text_rect = text.get_rect(center=(self.pos - vector(30, -90)))
        width = 150
        height = text_rect.height
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 0))
        pygame.draw.rect(surf, 'white', surf.get_rect(topleft=(0, 0)), 0, 3)
        surf.blit(text, text.get_rect(center=(width / 2, height / 2)))
        self.image=surf
        self.rect=text_rect

        if not self.is_hiding:

            bar_draw(self.display_surf,
                 pygame.Rect(text_rect.bottomleft, (150, 5)),
                 self.monster.max_hp,
                 self.monster.hp,
                 colors['health'],
                 'black'
                 )

            self.display_surf.blit(surf, text_rect)
    def ep(self):
        # ep
        text = self.font.render(f'EP: {self.monster.ep}/{self.monster.max_ep}', False, 'Black')
        text_rect = text.get_rect(center=(self.pos - vector(30, -120)))
        width = 150
        height = text_rect.height
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 0))
        pygame.draw.rect(surf, 'white', surf.get_rect(topleft=(0, 0)), 0, 3)
        surf.blit(text, text.get_rect(center=(width / 2, height / 2)))
        if not self.is_hiding:
            bar_draw(self.display_surf,
                 pygame.Rect(text_rect.bottomleft, (150, 5)),
                 self.monster.max_ep,
                 self.monster.ep,
                 colors['energy'],
                 'black'
                 )

            self.display_surf.blit(surf, text_rect)
    def update(self,dt):
        self.hp()
        self.ep()
        self.catch(dt),
        self.appear(dt)
        self.image.set_alpha(self.tilt_index)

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