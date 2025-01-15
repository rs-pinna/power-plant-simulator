# -*- coding: utf-8 -*-
"""
Program to simulate nuclear reactor with a GUI
Roberto S. Pinna 2020
"""

# %% import
import src.power_plant_sim as pwr

# %% simulator
if __name__ == "__main__":
    reactor = pwr.reactor()
    reactor.update()
    reactor.root.mainloop()
