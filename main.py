# -*- coding: utf-8 -*-
"""
Program to simulate nuclear reactor with a GUI
Roberto S. Pinna 2020
"""

# %% import
import src.power_plant_sim as pwr
import src.constant as constant

phcost = constant.phys_const()  # inizializzo la classe di costanti fisiche
plantcost = constant.plant_specs()  # inizializzo la classe di costanti fisiche
init_state = constant.initial_state()  # inizializzo la classe di stato iniziale

# %% simulator
if __name__ == "__main__":
    reactor = pwr.reactor()
    reactor.update()
    reactor.root.mainloop()

# %% test
print(phcost.T0)
print(plantcost.coolantmass)
print(init_state.coreTemp)

# %%

# %%
