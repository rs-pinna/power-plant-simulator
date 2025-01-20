# -*- coding: utf-8 -*-
"""
Program to simulate nuclear reactor with a GUI
Roberto S. Pinna 2020
"""

import sys

sys.path.append("src")

# %% import
from src.power_plant_sim import Simulation

# %% simulator
if __name__ == "__main__":
    simulation = Simulation()
    simulation.update()
    simulation.root.mainloop()
