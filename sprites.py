import pygame.sprite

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
        weights=[1,50]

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
class BattleSpritesGroup(pygame.sprite.Sprite):
        def __init__(self, pos, group, monster, index, entity, font):
            super().__init__(group)
            self.pos = pos
            self.monster_sprite=monster
            self.monster = monster.monster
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


class MonsterSprite(pygame.sprite.Sprite):
    def __init__(self, pos, frames, groups, monster, index, pos_index, entity, apply_attack, create_monster, surf):
        super().__init__(groups)
        self.monster=monster
        self.pos_index=pos_index
        self.frame_index, self.frames, self.state = 0, frames, 'idle'
        self.target_sprite = None
        self.current_attack = None
        self.apply_attack = apply_attack
        self.create_monster = create_monster
        self.display_surf=surf
        self.monster=monster
        self.highlight=False
        self.is_defending=False
        self.is_alive=True
        self.index = index
        self.entity = entity

        if entity == 'player':
            self.dir = 1
        else:
            self.dir = -1

        self.is_hiding = False
        # tilt
        self.tilt_index = 0
        self.tilt_speed = 500


        # sprite setup
        self.image = self.frames[self.state][self.frame_index]
        self.rect = self.image.get_frect(center=pos)
        self.z = BATTLE_LAYERS['monster']
        self.timers={
            'remove highlight':Timer(300, func=lambda: self.set_highlight(False)),
            'death timer':Timer(500, func=self.dead)
        }

    def set_highlight(self, value):
        self.highlight=value
        if value:
            self.timers['remove highlight'].activate()
    def set_attack(self):

            self.state='attack'
            self.frame_index=0
    def dead(self):
        self.set_highlight(True)
        self.is_alive=False

    def animate(self, dt):
        if self.monster.is_selected :
            mask = pygame.mask.from_surface(self.image)
            mask_surf = mask.to_surface(setcolor='white', unsetcolor='black')
            mask_surf.set_colorkey('black')
            for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
                self.display_surf.blit(mask_surf, (dx + self.rect.x, dy + self.rect.y))
        if self.highlight:

            mask = pygame.mask.from_surface(self.image)
            mask_surf = mask.to_surface(setcolor='white', unsetcolor='black')
            mask_surf.set_colorkey('black')
            self.image = mask_surf
        if not self.is_hiding and not self.highlight:
            if self.state=='idle':
                self.frame_index+=dt*randint(5,6)

            if self.state=='attack':
                if self.frame_index<4:
                    self.frame_index+=dt*7
                else:
                    self.state='idle'
            self.image = self.frames[self.state][int(self.frame_index % 4)]
            self.image.set_alpha(self.tilt_index)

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
        if self.is_alive:
            for timer in self.timers.values():
                timer.update()
            self.catch(dt)
            self.appear(dt)
            self.animate(dt)
            self.image.set_alpha(self.tilt_index)
            self.monster.update(dt)
        else:self.kill()

class MonsterNameSprite(BattleSpritesGroup):
    def __init__(self,pos, group, monster, index, entity,font):
        super().__init__(pos, group, monster, index, entity,font)
        self.z = BATTLE_LAYERS['name']

    def update(self,dt):

            self.text = self.font.render(self.monster.name, False, 'Black')
            width = self.text.width + self.padding
            height = self.text.height
            self.text_surf = pygame.Surface((width, height), pygame.SRCALPHA)
            self.text_surf.fill((0, 0, 0, 0))
            pygame.draw.rect(self.text_surf, 'White', self.text_surf.get_rect(topleft=(0, 0)), width=0, border_radius=5)
            self.text_surf.blit(self.text, self.text.get_rect(center=(width / 2, height / 2)))
            self.image = self.text_surf
            self.rect = self.image.get_rect(center=(self.pos - vector(self.dir * 100, 80)))
            self.catch(dt)
            self.appear(dt)
            self.image.set_alpha(int(self.tilt_index))
            if  not self.monster_sprite.groups():
                self.kill()


class MonsterLvlSprite(BattleSpritesGroup):
    def __init__(self,pos, group, monster, index, entity,font):
        super().__init__(pos, group, monster, index, entity,font)
        self.z = BATTLE_LAYERS['name']

    def update(self,dt):

        self.text=self.font.render(f"lvl: {self.monster.lvl}",False, 'Black')
        width=self.text.width+self.padding
        height=self.text.height
        surf=pygame.Surface((width, height),pygame.SRCALPHA)
        surf.fill((0,0,0,0))
        pygame.draw.rect(surf,'White', surf.get_rect(topleft=(0,0)),0,2)
        surf.blit(self.text, self.text.get_rect(center=(width/2, height/2)))
        self.image=surf
        self.rect=self.image.get_rect(center=(self.pos -vector(self.dir*100, 60)))
        self.appear(dt)
        self.catch(dt),
        self.image.set_alpha(self.tilt_index)
        if  not self.monster_sprite.groups():
            self.kill()



class MonsterStatSprite(BattleSpritesGroup):
    def __init__(self,pos, group, monster, index, entity,font, surf):
        super().__init__(pos, group, monster, index, entity,font)
        self.display_surf=surf
        self.tilt_speed=10000
        self.image = pygame.Surface((160, 70))
        self.z = BATTLE_LAYERS['overlay']
        self.rect = self.image.get_rect(midbottom=(self.pos+vector(0,150)))
        self.image_rect = pygame.Rect(self.rect.topleft+vector(-2,-2), (164, 74))
        self.image.fill('white')

    def update(self, dt):
            self.image.fill('white')
            pygame.draw.rect(self.display_surf, 'white', self.image_rect, 0, 3)
            bar_colors={0:colors['health'], 1:colors['energy'], 2:'grey'}
            names={0:'HP', 1:'EP'}

            for index, (now, max) in enumerate(self.monster.get_info()):
                if index <2:


                    text= self.font.render(f'{names[index]}: {now}/{max}', False, 'Black')
                    text_rect = text.get_rect(topleft=(self.rect.width*0.05 , index*self.rect.height/2))
                    self.image.blit(text, text_rect)
                    if not self.is_hiding:
                        bar_draw(self.image,
                                 pygame.Rect(text_rect.bottomleft, (self.rect.width*0.9, 4)),
                                 max,
                                 now,
                                 bar_colors[index],
                                 'black'
                                 )
                else:
                    bar_draw(self.image,
                                 pygame.Rect((0 , self.rect.height -4), (self.rect.width, 4)),
                                 max,
                                 now,
                                 bar_colors[index],
                                 'black'
                                 )
            self.catch(dt),
            self.appear(dt)
            if not self.monster_sprite.groups():
                self.kill()
class AttackSprite(pygame.sprite.Sprite):
    def __init__(self,group ,target, pos, attack, side,frames):
        super().__init__(group)
        self.target=target
        self.pos_index=pos
        self.attack=attack
        self.animation_name=self.attack['animation']
        self.side=side
        self.frames=frames
        self.frames=self.frames[self.animation_name]
        self.z=BATTLE_LAYERS['effects']
        if self.side=='opponent':
            self.pos=BATTLE_POSITIONS['right'][self.pos_index]
        else:self.pos=BATTLE_POSITIONS['left'][self.pos_index]
        self.frame_index=0
        self.animation_speed=6
    def animate(self, dt):
        if self.frame_index<len(self.frames)-1:
            self.frame_index+=self.animation_speed*dt
        else:self.kill()

        self.image=self.frames[int(self.frame_index)]
        self.rect=self.image.get_rect(center=self.pos)
    def update(self, dt):
        self.animate(dt)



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