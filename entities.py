


from timer import Timer
from settings import *
from support import check_relation
from monster import Monster
class AnimatedEntity(pygame.sprite.Sprite):
    def __init__(self, groups, pos, collision_group, frames, pose, map_layer='object'):
        super().__init__(groups)
        self.map_layer=map_layer
        self.frames=frames
        self.collision_group = collision_group
        self.image = self.frames['down_idle'][0]
        self.frame_index=0
        self.rect = self.image.get_rect(center=pos)
        self.pos_vector = vector(pos)
        self.dir = vector()
        self.hitbox = self.rect.inflate(-self.rect.width/2, -60)
        self.old_hitbox = self.hitbox.copy()
        self.speed = 0
        self.pose=pose


    def change_dir(self, target):
        relation=vector(target.rect.center)-vector(self.rect.center)

        if abs(relation.y)<30:
            self.pose='right' if relation.x >0 else 'left'
            self.dir.x=1 if relation.x >0 else -1
        else:
            self.pose='up'if relation.y <0 else 'down'
            self.dir.y = -1 if relation.y < 0 else 1
    def movement(self, dt, char):

        if char == 'char':
            self.rect.x += self.speed * self.dir.x * dt
            self.hitbox.center = self.rect.center

        if char=='player':
            self.pos_vector.x += self.speed * self.dir.x * dt
            self.rect.x = self.pos_vector.x
            self.hitbox.center = self.rect.center
            self.collisions('horizontal')

        self.animate_move(dt,'horizontal' )
        if self.dir.x < 0:
            self.pose='left'
        elif self.dir.x > 0:
            self.pose='right'

        if char == 'char':
            self.rect.y += self.speed * self.dir.y * dt
            self.hitbox.center = self.rect.center


        if char=='player':
            self.pos_vector.y += self.speed * self.dir.y * dt
            self.rect.y = self.pos_vector.y
            self.hitbox.center = self.rect.center
            self.collisions('vertical')

        self.animate_move(dt, 'vertical')
        if self.dir.y < 0:
            self.pose = 'up'
        elif self.dir.y > 0:
            self.pose = 'down'

    def collisions(self, direction):

        for sprite in self.collision_group:
            if self.hitbox.colliderect(sprite.hitbox):
                if direction == 'horizontal':
                    if self.dir.x<0:
                        self.hitbox.left = sprite.hitbox.right
                        self.rect.center = self.hitbox.center
                        self.pos_vector.x = self.rect.x
                    if self.dir.x>0:
                        self.hitbox.right = sprite.hitbox.left
                        self.rect.center = self.hitbox.center
                        self.pos_vector.x = self.rect.x
                if direction == 'vertical':
                    if self.dir.y<0:
                        self.hitbox.top = sprite.hitbox.bottom
                        self.rect.center = self.hitbox.center
                        self.pos_vector.y = self.rect.y
                    if self.dir.y>0:
                        self.hitbox.bottom = sprite.hitbox.top
                        self.rect.center = self.hitbox.center
                        self.pos_vector.y = self.rect.y

    def animate_move(self, dt, dir):
        self.frame_index += (dt * 6*0.8)
        if dir =='horizontal':
            if self.dir.x<0:
                self.image=self.frames['left'][int(self.frame_index)% len(self.frames['left'])]
            elif self.dir.x>0:
                self.image = self.frames['right'][int(self.frame_index) % len(self.frames['right'])]
        if dir =='vertical':
            if self.dir.y<0:
                self.image=self.frames['up'][int(self.frame_index)% len(self.frames['up'])]
            elif self.dir.y>0:
                self.image = self.frames['down'][int(self.frame_index) % len(self.frames['down'])]

    def idle(self):
        if self.hitbox==self.old_hitbox:
            self.image=self.frames[f'{self.pose}_idle'][0]


class Player(AnimatedEntity):
    def __init__(self,  groups, pos, collision_group, frames, pose,map_layer='object'):
        super().__init__(groups, pos, collision_group, frames, pose,map_layer)
        self.block_on = False
        self.speed=500
        self.noticed=False


    def movement_player(self ,dt):
        self.movement(dt, 'player')

    def block(self):
        self.block_on = True

    def unblock(self):
        self.block_on=False


    def input(self):
        keys=pygame.key.get_pressed()
        self.dir.x=int(keys[pygame.K_d])-int(keys[pygame.K_a])

        self.dir.y=int(keys[pygame.K_s])-int(keys[pygame.K_w])
        self.dir=self.dir.normalize() if not self.dir.magnitude()==0 else self.dir



    def update(self, dt):
        self.old_hitbox = self.hitbox.copy()
        self.input()
        if not self.block_on:
            self.movement_player(dt)
        self.idle()


class Character(AnimatedEntity):
    def __init__(self, groups, pos, collision_group, frames, pose, player,character_data,dialog
                 ,radius,game,map_layer='object'):
        super().__init__(groups, pos, collision_group, frames, pose,map_layer)
        self.character_data=character_data
        self.player=player
        self.walk_on=False
        self.distance=vector()
        self.dialog=dialog
        self.radius=radius
        self.game=game
        self.distance = vector(self.rect.center) - vector(self.player.rect.center)
        self.is_looking_around=self.character_data['look_around']
        self.can_rotate=True
        self.looking_directions=self.character_data['directions']
        self.looking_directions_index=0
        self.biome=self.character_data['biome']
        self.monsters={}
        for index, (name, lvl) in self.character_data['monsters'].items():
            self.monsters[index]=Monster(name,lvl)
        self.look_timer=Timer(randint(5000,10000))
        self.look_timer.activate()

    def look_around(self):

            if not self.look_timer and self.can_rotate:
                self.looking_directions_index+=1
                self.pose=self.looking_directions[self.looking_directions_index %len(self.looking_directions)]
                self.look_timer.activate()


    def get_dialog(self):
        return self.character_data['dialog'][f'defeated'if self.character_data['defeated'] else f'default']
    def saw(self):


        if check_relation( 400, self,self.player) and not self.game.is_dialog_cooldown and self.is_looking_around:




            if not self.game.is_battle:
                self.change_dir(self.player)
                self.player.change_dir(self)
                self.player.noticed = True
                self.walk_on = True
                self.speed = 300
                self.player.block()

    def turn(self):
        self.walk_on = True
        self.change_dir(self.player)
        self.speed = 300

    def update(self, dt):

        self.look_around()

        self.look_timer.update()
        self.saw()
        self.old_hitbox = self.hitbox.copy()
        self.distance = vector(self.rect.center) - vector(self.player.rect.center)

        if self.walk_on:

           if self.distance.length()>=100:
               self.movement(dt, 'char')

           elif self.distance.length()<100  :

                self.dialog(self)
                self.dir=vector(0,0)
                self.can_rotate=False
                self.walk_on=False
        self.idle()





