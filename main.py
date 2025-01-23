# -*- coding: utf-8 -*-
"""
Program to simulate nuclear reactor with a GUI
Roberto S. Pinna 2020
"""

import sys
import cProfile
import pstats

sys.path.append("src")

# %% import
from src.power_plant_sim import Simulation


def run_simulation():
    simulation = Simulation()
    simulation.update()
    simulation.root.mainloop()
    simulation.save_data()


# %% simulator
if __name__ == "__main__":
    profiler = cProfile.Profile()
    profiler.enable()

    run_simulation()

    profiler.disable()
    stats = pstats.Stats(profiler).sort_stats("cumtime")
    stats.print_stats(10)  # Print the top 10 functions by cumulative time
