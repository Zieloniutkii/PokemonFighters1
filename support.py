import pygame

from settings import *
def import_image(*path, format='png', alpha=True):
    file_path=join(*path)+ f'.{format}'
    surf=pygame.image.load(file_path).convert_alpha() if alpha else pygame.image.load(file_path).convert()
    return surf

def import_folder(*path):
    folder=[]
    for file_path, sub_folder, names in list(walk(join(*path))):
        if names:
            for name in sorted(names, key=lambda name: int(name.split('.')[0])):
                full_path=join( file_path, name)
                surf=pygame.image.load(full_path).convert_alpha()
                folder.append(surf)
    return folder

def import_folder_dict(*path):
    folder={}
    for file_path, sub, names in list(walk(join(*path))):
        if names:
            for name in names:
                full_path=join(file_path, name)
                surf=pygame.image.load(full_path).convert_alpha()
                folder[name.split('.')[0]]=surf
    return folder

def import_sub_folder(*path):
    folder={}
    for _,sub_folders,_ in list(walk(join(*path))):
        if sub_folders:
            for sub_folder in sub_folders:
                folder[sub_folder]= import_folder(*path, sub_folder)
    return folder

def import_tile_map(cols, rows, *path):
    folder={}
    surf=import_image(*path)
    cell_width, cell_height= surf.get_width()/cols, surf.get_height()/rows
    for col in range(cols):
        for row in range(rows):
            cutout_rect=pygame.Rect(col*cell_width, row*cell_height, cell_width, cell_height)
            cutout_surf=pygame.Surface((cell_width,cell_height))
            cutout_surf.fill('green')
            cutout_surf.set_colorkey('green')
            cutout_surf.blit(surf, (0,0), cutout_rect)
            folder[(col, row)]=cutout_surf
    return folder
def coast_importer(cols, rows, *path):
    frames=import_tile_map(cols, rows, *path)
    new_dict={}
    terrains = ['grass', 'grass_i', 'sand_i', 'sand', 'rock', 'rock_i', 'ice', 'ice_i']
    sides = {
       'topleft': (0, 0), 'top': (1, 0), 'topright': (2, 0),
       'left': (0, 1), 'right': (2, 1), 'bottomleft': (0, 2),
       'bottom': (1, 2), 'bottomright': (2, 2)}


    for index, terrain in enumerate(terrains):
        new_dict[terrain]={}
        for key, pos in sides.items():
            new_dict[terrain][key]=[frames[(pos[0]+index*3, pos[1]+row)] for row in range(0, rows, 3)]
    return new_dict

def import_map(*path):
    folder={}
    for path, sub, names in list(walk(join(*path))):
        for name in names:
            folder[name.split('.')[0]]=load_pygame(join(path,f'{name}'))

    return folder

def character_support(cols, rows,*path):
    frames= import_tile_map(cols, rows, *path)
    new_dict={}
    dirs=['down', 'left', 'right','up']
    for row, dir in enumerate(dirs):
       new_dict[dir]=[frames[col,row] for col in range(cols)]
       new_dict[f'{dir}_idle']=[frames[0, row] ]
    return new_dict

def character_import(*path):
    new_dict={}
    for __, _, names in list(walk(join(*path))):
        for name in names:
            image_name=name.split('.')[0]
            new_dict[ image_name]=character_support(4,4, join(*path, image_name))
    return new_dict
def monster_index_support(*path, cols, rows):
    frames=import_tile_map(cols,rows, *path)
    states=['idle', 'attack']
    new_dict={}
    for index, state in enumerate(states):
            new_dict[state]=[frames[col, index] for col in range(cols)]
    return new_dict


def monster_index_import(*path):
    new_dict={}
    for __, _, names in list(walk(join(*path))):

        for name in names:
            image_name=name.split('.')[0]
            new_dict[image_name]=monster_index_support(join(*path, image_name),rows= 2,cols= 4)

    return new_dict
def pokeball_support(*path, cols, rows):
    frames=import_tile_map(cols,rows, *path)
    new_dict=[]
    for row in range(rows):
         for col in range(cols):

            new_dict.append(frames[col, row])
    return new_dict


def pokeball_import(*path):
    new_dict={}
    for __, _, names in list(walk(join(*path))):
        for name in names:
            image_name=name.split('.')[0]
            new_dict[image_name]=pokeball_support(join(*path, image_name),rows= 2,cols= 4)

    return new_dict


def import_sound(*path, format='mp3', vol=0.1):
    sound_path=join(*path, f'.{format}')
    sound= pygame.mixer.Sound(sound_path)
    sound.set_volume(vol)
    return sound


def check_relation(radius, entity, target, tolerance=30):
    relation=vector(target.rect.center)-vector(entity.rect.center)
    if relation.length()<radius:
        if entity.pose=='right' and relation.x >0 and abs(relation.y) <tolerance :
            return True
        if entity.pose=='left' and relation.x <0 and abs(relation.y) <tolerance :
            return True
        if entity.pose=='up' and relation.y <0 and abs(relation.x) <tolerance :
            return True
        if entity.pose=='down' and relation.y >0 and abs(relation.x) <tolerance :
            return True

    else: return False

def attack_support(*path, cols, rows):
    new_dict={}
    tiles = import_tile_map(cols, rows, *path)

    for row in range(rows):
        for col in range(cols):
            new_dict[col]=tiles[col, row]
    return new_dict

def import_attack(*path):
    new_dict={}

    for _, __, file_names in list(walk(join(*path))):
        for file_name in file_names:
            name=file_name.split('.')[0]
            new_dict[name]=attack_support(join(*path, name), cols=4, rows=1 )
    return new_dict




def bar_draw(surface, rect, maximum, current,color, bg_color, radius=3):
    bg_rect=rect.copy()
    current_rect=pygame.Rect(rect.topleft, (rect.width*current/maximum, rect.height))
    pygame.draw.rect(surface,bg_color, bg_rect, 0, radius )
    pygame.draw.rect(surface, color, current_rect, 0, radius)


def import_font(*path,size=30,format='ttf' ):
    font=pygame.font.Font(join(*path)+f'.{format}', size)
    return font

