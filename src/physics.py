# -*- coding: utf-8 -*-
import numpy as np
from controls import *


def Reaction(self):

    ############
    # CORE
    self.burnup = self.usedenergy / self.totenergy
    self.poison = np.amax([0, self.burnup * (0.1 - 0.1 * self.pwr / self.maxpwr)])
    self.k = (
        (0.96 + self.vect / 100.0)  # control rod effect
        * (1.05 - 0.05 * self.coreTemp / 900.0)  # thermal coeff effect
        * (1 - 0.5 * self.burnup)  # burnup effect
        * (1 - self.poison)  # poisoning effect
    )
    self.k = np.amax([0, self.k])
    self.pwr = (
        0.004
        + (self.pwr - 0.05 * self.maxpwr * self.burnup) * np.exp(0.98 * (self.k - 1))
        + 0.05 * self.maxpwr * self.burnup
    )  # core power MW
    self.coreTemp += (self.pwr * self.dt + self.primarycooling * self.dt) / (
        self.coreThCap * self.coremass
    )
    self.usedenergy += self.pwr * self.dt

    #######
    # PRIMARY COOLING
    self.primarywfr = self.prim_slider.get()  # primary cooling kg/s

    self.primarycooling = (
        self.calory * self.primarywfr * (self.primaryTemp - self.coreTemp)
    )  # primary loop cooling power MW

    self.primaryTemp += (
        -self.primarycooling * self.dt + self.secondarycooling * self.dt
    ) / (self.calory * self.coolantmass)
    self.primaryPress = np.amin([1e6, np.exp((self.primaryTemp / self.T0) ** 2) - 3])

    ############
    # SECONDARY COOLING
    self.secondarywfr = self.sec_slider.get()  # secondary cooling kg/s
    self.secondarycooling = (
        self.secondarywfr * (self.secondaryTemp - self.primaryTemp) * self.calory
    )  # secondary loop cooling power MW

    self.secondaryTemp += (
        (-self.secondarycooling - self.steamfr * self.vapheat + self.refrigeration)
        * self.dt
    ) / (self.calory * self.coolantmass)
    # self.secondaryPress = np.amin([1e6, 50 * np.exp((self.steamfr / 1500) ** 2) - 50])

    ########
    # WASTE HEAT
    self.refrigeration = (
        self.secondarywfr * (self.reservoirTemp - self.secondaryTemp) * self.calory
    )  # waste heat [MW]
    self.reservoirTemp += (-self.refrigeration * self.dt) / (
        self.calory * self.reservoirMass
    ) + 0.001 * (1 - self.reservoirTemp / self.T0)

    # steam generation
    # self.steamfr = 0
    """
    self.steamfr = np.amax(
        [
            0.0,
            (self.secondaryTemp - 373.15)
            * (self.calory * self.coolantmass)
            / (self.vapheat)
            / self.dt,
        ]
    )
    """

    if self.secondaryTemp > 453.15:
        self.steamfr = (
            (self.secondaryTemp - 453.15)
            * (self.calory * self.coolantmass)
            / (self.vapheat)
            / self.dt
        )  # kg/s
    else:
        self.steamfr = 0

    # Calcolo potenza elettrica (efficienza di conversione energia del vapore = 1)
    self.epwr = self.steamfr * self.vapheat
    self.energy += self.epwr * self.dt

    ##### SAFEGUARDS
    self.coreTemp = np.clip(self.coreTemp, self.T0, self.coremeltingpoint)
    if self.coreTemp >= self.coremeltingpoint:
        print("Core damaged: Melting. Simulation is reset.")
        Reset_(self)

    if (
        self.primaryTemp > 0.5 * self.coremeltingpoint
        or self.coreTemp > 0.5 * self.coremeltingpoint
    ):
        Scram_(self)
    ####

    #### automatic rod control update
    Autorod(self)
