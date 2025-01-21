import numpy as np
import constant as constant


def Change_k(sim: object, delta: float):
    sim.ktarget += delta
    sim.ktarget = np.clip(sim.ktarget, 0.9, 1.1)


def Control_pwr(sim: object, b: float):
    sim.vect += b
    sim.vect = np.clip(sim.vect, 0, 100)


def Autorod(sim: object):
    if sim.k > sim.ktarget:
        Control_pwr(sim, -0.05)
    if sim.k < sim.ktarget:
        Control_pwr(sim, 0.05)


def Autopower(sim: object):
    if sim.autopwr:
        error = 1 - sim.pwr / sim.maxpwr
        sim.ktarget = 1 + 0.05 * error


def Autoprimary(sim: object):
    if sim.autopwr:
        error = sim.coreTemp - (600 + 273) * (sim.maxpwr / sim.pwr)
        sim.primarywfr += 0.1 * error
        sim.primarywfr = np.clip(sim.primarywfr, 100, sim.maxprimarywfr)
        sim.prim_slider.set(sim.primarywfr)


def Autosecondary(sim: object):
    if sim.autopwr and sim.primarywfr > 0.9 * sim.maxprimarywfr:
        error = sim.coreTemp - (700 + 273) * (sim.maxpwr / sim.pwr)
        sim.secondarywfr += 0.1 * error
        sim.secondarywfr = np.clip(sim.secondarywfr, 100, sim.maxsecondarywfr)
        sim.sec_slider.set(sim.secondarywfr)


def Scram_(sim: object):
    print("SCRAM! SCRAM! SCRAM!")
    sim.vect = 0
    sim.ktarget = 0.90
    sim.autopwr = False
    sim.prim_slider.set(sim.maxprimarywfr)
    sim.sec_slider.set(sim.maxsecondarywfr)


def Reset_(sim: object):
    print("RESET!")
    sim.canvas.move(sim.rod1, 0, sim.vect)
    constant.initial_state.__init__(sim)
    sim.prim_slider.set(sim.primarywfr)
    sim.sec_slider.set(sim.secondarywfr)
