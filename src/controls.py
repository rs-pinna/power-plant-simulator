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
        sim.ktarget = 1 + 0.01 * error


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
