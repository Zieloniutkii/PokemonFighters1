
from support import import_image
from settings import *
from entities import AnimatedEntity
class Allsprites(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.surf=pygame.display.get_surface()
        self.off_set=vector()
        self.shadow=import_image('graphics','other','shadow')
        self.notice_mark=import_image('graphics','ui','notice')

    def draw(self, target):
        self.target=target
        self.off_set.x=-(self.target.pos_vector[0]-window_width/2)
        self.off_set.y=-(self.target.pos_vector[1]-window_height/2)


        water_sprites=[sprite for sprite in self if sprite.map_layer=='water']
        ground_sprites = [sprite for sprite in self if  sprite.map_layer=='ground']
        coast_sprites=[sprite for sprite in self if sprite.map_layer=='coast']
        object_sprite = [sprite for sprite in self if sprite.map_layer=='object']
        top_object_sprite=[sprite for sprite in self if sprite.map_layer=='top']
        for layer in [water_sprites,ground_sprites,coast_sprites, object_sprite,top_object_sprite]:

            for sprite in sorted(layer, key=lambda sprite: sprite.rect.bottom):

                if isinstance(sprite, AnimatedEntity):
                    self.surf.blit(self.shadow, (sprite.rect.midbottom ) + self.off_set + vector(-25,-25))
                if sprite==target and target.noticed:
                    self.rect=self.notice_mark.get_rect(midbottom=target.rect.midtop+vector(-50,-100))
                    self.surf.blit(self.notice_mark, self.rect.midbottom+self.off_set)
                self.surf.blit(sprite.image, sprite.rect.topleft + self.off_set)

                sprite.old_hitbox=sprite.rect.copy()
class BattleSprites(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surf=pygame.display.get_surface()

    def draw(self):
        for sprite in sorted(self, key=lambda sprite: sprite.z):
            self.display_surf.blit(sprite.image, sprite.rect)


