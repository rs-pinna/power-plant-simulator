# -*- coding: utf-8 -*-
import numpy as np
from controls import *


def Reaction(self):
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
    self.usedenergy += self.pwr * self.dt
    self.primarywfr = self.prim_slider.get()  # primary cooling kg/s
    self.secondarywfr = self.sec_slider.get()  # secondary cooling kg/s

    self.primarycooling = (
        4186e-6 * self.primarywfr * (self.primaryTemp - self.coreTemp)
    )  # primary loop cooling power MW
    self.secondarycooling = (
        4186e-6 * self.secondarywfr * (self.secondaryTemp - self.primaryTemp)
    )  # primary loop cooling power MW
    self.refrigeration = (
        4186e-6 * self.secondarywfr * (self.reservoirTemp - self.secondaryTemp)
    )

    self.coreTemp = self.coreTemp + (
        self.pwr * self.dt + self.primarycooling * self.dt
    ) / (502e-6 * self.coremass)

    self.primaryTemp = self.primaryTemp + (
        -self.primarycooling * self.dt + self.secondarycooling * self.dt
    ) / (4186e-6 * self.coolantmass)
    self.primaryPress = np.amin([1e6, np.exp((self.primaryTemp / 273) ** 2) - 3])

    self.secondaryTemp = self.secondaryTemp + (
        -self.secondarycooling * self.dt
        - self.dt * self.steamfr * 2.272
        + self.dt * self.refrigeration
    ) / (4186e-6 * self.coolantmass)
    self.secondaryPress = np.amin([1e6, 50 * np.exp((self.steamfr / 1500) ** 2) - 50])

    self.reservoirTemp = (
        self.reservoirTemp
        + (-self.refrigeration * self.dt) / (4186e-6 * self.reservoirMass)
        + 0.001 * (1 - self.reservoirTemp / 274.15)
    )

    if self.coreTemp < 273.15:
        self.coreTemp = 273.15

    if self.primaryTemp < 273.15:
        self.primaryTemp = 273.15

    #### Safety system
    if self.primaryTemp > 873 or self.coreTemp > 1173:
        Scram_(self)
    ####

    if self.secondaryTemp < 273.15:
        self.secondaryTemp = 273.15
    if self.secondaryTemp > 453.15:
        self.steamfr = (
            (self.secondaryTemp - 453.15)
            * (4186e-6 * self.coolantmass)
            / (2.272)
            / self.dt
        )  # kg/s
    else:
        self.steamfr = 0

    # Calcolo potenza elettrica (efficienza di conversione energia del vapore = 1)
    self.epwr = self.steamfr * 2.272
    self.energy += self.epwr * self.dt

    Autorod(self)
    # automatic rod control

