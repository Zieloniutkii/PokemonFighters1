

from Programs.pygame.platformer_game.settings import animation_speed
from settings import *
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
    def __init__(self,groups, image, pos, player, biome):
        self.biome=biome
        super().__init__(groups, image, pos, map_layer='object' if not self.biome=='sand' else 'coast')

        self.player=player
        self.is_on=False
        self.hitbox=self.rect.inflate(-40,-40)


    def find(self):
        options=['find', '']
        weights=[1,50]
        if self.player.rect.colliderect(self.hitbox):
            if not self.is_on:
                print(choices(options, weights=weights)[0])
            self.is_on=True
        else:
            self.is_on=False

    def update(self, dt):

        self.find()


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