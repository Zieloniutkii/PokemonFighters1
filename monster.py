from game_data import MONSTER_DATA, ATTACK_DATA
from support import *
class Monster:
    def __init__(self,name, lvl):
        self.name=name
        self.lvl=lvl
        self.experience=30
        self.paused=False
        self.is_selected = False

        #stats
        self.element=MONSTER_DATA[self.name]['stats']['element']
        self.base_stats=MONSTER_DATA[self.name]['stats']
        self.abilities=MONSTER_DATA[self.name]['abilities']

        self.attack=ATTACK_DATA
        self.icon=import_image('graphics','icons',self.name)
        self.initiative=0

        #hp ep
        self.max_hp=self.base_stats['max_health']*self.lvl
        self.hp = randint(0, self.max_hp)

        self.max_ep = self.base_stats['max_energy'] * self.lvl
        self.ep = randint(0,self.max_ep)

    def __repr__(self):
        return f'monster: {self.name}'

    def recive_ep(self):
        if self.ep <self.max_ep:
            self.ep+=int(self.base_stats['recovery']*self.lvl*0.1)
        else:
            self.ep=self.max_ep

    def get_ability(self, all):
        if all:
            return [self.attack[ability] for lvl, ability in self.abilities.items()]
        else:
            return [self.attack[ability] for lvl, ability in self.abilities.items() if self.lvl >= lvl and ATTACK_DATA[ability]['cost'] < self.ep]


    def get_info(self):
        return [
            (self.hp, self.max_hp),
            (self.ep, self.max_ep),
            (self.initiative, 100)
        ]
    def ready(self, dt):
        if self.initiative<=110:
           self.initiative+=dt*self.base_stats['speed']*self.lvl*0.1
        else:self.initiative=110

    def exp(self):
        A=50
        B=1.12
        return int(A*B**self.lvl)

    def drain_energy(self, attack):
        self.ep -=attack['cost']

    def lvl_up(self):
        if self.experience>=self.exp():
            self.lvl+=int(self.experience/self.exp())
            self.experience-self.exp()

    def update(self,dt):
        if not self.paused:
            self.ready(dt)
            self.lvl_up()

