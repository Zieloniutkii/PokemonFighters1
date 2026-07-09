from game_data import MONSTER_DATA, ATTACK_DATA
from support import *
class Monster:
    def __init__(self,name, lvl):
        self.name=name
        self.lvl=lvl
        self.experience=30


        #stats
        self.element=MONSTER_DATA[self.name]['stats']['element']
        self.base_stats=MONSTER_DATA[self.name]['stats']
        self.abilities=MONSTER_DATA[self.name]['abilities']
        self.attack=ATTACK_DATA
        self.icon=import_image('graphics','icons',self.name)
        self.initiative=0

        #hp ep
        self.max_hp=self.base_stats['max_health']*self.lvl
        self.hp = int(self.max_hp)

        self.max_ep = self.base_stats['max_energy'] * self.lvl
        self.ep = int(self.max_ep)

    def __repr__(self):
        return f'monster: {self.name}'

    def get_info(self):
        return [
            (self.hp, self.max_hp),
            (self.ep, self.max_ep),
            (self.initiative, 100)

        ]




    def exp(self):
        A=50
        B=1.12
        return int(A*B**self.lvl)

    def lvl_up(self):
        if self.experience>=self.exp():
            self.lvl+=int(self.experience/self.exp())
            self.experience-self.exp()

    def update(self,dt):
        self.lvl_up()
