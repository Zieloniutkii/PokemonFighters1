from settings import *
from timer import Timer
class DialogTree:
    def __init__(self, character, player, groups, font,end_dialog , start_battle):
        self.player=player
        self.end_dialog=end_dialog
        self.character=character
        self.font=font
        self.groups=groups
        self.dialog = character.get_dialog()
        self.dialog_num=len(self.dialog)
        self.dialog_index=0
        self.start_battle=start_battle
        self.current_dialog=DialogSprite(self.character,self.dialog[int(self.dialog_index)], self.groups, self.font )
        self.space_cooldown=Timer(500, autostart=True)
    def input(self):

        keys=pygame.key.get_just_pressed()
        if keys[pygame.K_SPACE] and not self.space_cooldown:

            self.dialog_index+=1
            self.current_dialog.kill()


            if self.dialog_index<self.dialog_num:
                self.current_dialog=DialogSprite(self.character, self.dialog[int(self.dialog_index)], self.groups, self.font)
                self.space_cooldown.activate()
            else:
                self.end_dialog(self.character)
                print(self.character.monsters)
                self.start_battle(self.character.monsters, 'enemy', self.character.biome)

    def update(self):
        self.space_cooldown.update()
        self.input()

class DialogSprite(pygame.sprite.Sprite):
    def __init__(self, character, message, groups, font, map_layer='top'):
        super().__init__(groups)
        self.map_layer=map_layer
        self.font=font
        #text
        text_surf=self.font.render(message, False, 'Black')
        self.padding=5
        width=max(30,text_surf.get_width()+self.padding*2)
        height= text_surf.get_height()+self.padding*2
        #background
        surf= pygame.Surface((width, height), pygame.SRCALPHA)

        surf.fill((0,0,0,0))
        pygame.draw.rect(surf, 'White', surf.get_rect(topleft=(0,0)),0, 6)
        surf.blit(text_surf,text_surf.get_rect(center=(width/2, height/2)) )


        self.image=surf
        self.rect=self.image.get_rect(center=character.rect.center+vector(0, -90))


