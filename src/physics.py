# -*- coding: utf-8 -*-
import numpy as np
from controls import *


def Core(self):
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
    self.k = np.amax([0.5, self.k])
    self.pwr = (self.pwr - 0.05 * self.maxpwr * self.burnup) * np.exp(
        0.98 * (self.k - 1)
    ) + 0.05 * self.maxpwr * self.burnup  # core power MW
    self.pwr = np.amax([1, self.pwr])
    self.coreTemp += (self.pwr * self.dt + self.primarycooling * self.dt) / (
        self.coreThCap * self.coremass
    )
    self.usedenergy += self.pwr * self.dt

    #######


def PrimaryLoop(self):
    # PRIMARY COOLING
    self.primarywfr = self.prim_slider.get()  # primary cooling kg/s

    self.primarycooling = (
        self.calory * self.primarywfr * (self.primaryTemp - self.coreTemp)
    )  # primary loop cooling power MW

    self.primaryTemp += (
        -self.primarycooling * self.dt + self.secondarycooling * self.dt
    ) / (self.calory * self.coolantmass)
    self.primaryPress = np.amin([1e6, np.exp((self.primaryTemp / self.T0) ** 2) - 3])


def SecondaryLoop(self):
    ############
    # SECONDARY COOLING
    self.secondarywfr = self.sec_slider.get()  # secondary cooling kg/s
    self.secondarycooling = (
        self.secondarywfr * (self.secondaryTemp - self.primaryTemp) * self.calory
    )  # secondary loop cooling power MW

    self.secondaryTemp += (
        (-self.secondarycooling - self.epwr + self.refrigeration) * self.dt
    ) / (self.calory * self.coolantmass)
    self.secondaryPress = np.amin([1e6, 50 * np.exp((self.steamfr / 1500) ** 2) - 50])


def SteamGenerator(self):
    _t = [273.0, 373.0, 473.0, 573.0, 2000]  # secondary loop temperature
    _f = [0.0, 0.05, 0.25, 0.5, 1.0]  # steam generation coefficient
    self.vap_rate = np.interp(self.secondaryTemp, _t, _f)
    self.steamfr = np.amax(
        [
            0.0,
            self.vap_rate * (-self.secondarycooling) / (self.vapheat),
        ]
    )  # steam flow rate [kg/s]
    self.steam_pwr = self.steamfr * self.vapheat
    self.exhaust_temp = self.secondaryTemp
    # (self.secondaryTemp - (self.secondaryTemp - self.reservoirTemp) * self.vap_rate)


def HeatWell(self):
    ########
    # WASTE HEAT
    self.refrigeration = -self.steam_pwr


def TurbineGenerator(self):
    # Calcolo potenza elettrica (efficienza di conversione energia del vapore = 1)
    self.epwr = self.steamfr * (self.exhaust_temp - self.reservoirTemp) * self.calory
    self.energy += self.epwr * self.dt
    self.d_eta_el = 100 * self.epwr / (self.epwr + (-self.refrigeration) + 1e-12)
    self.eta_el = 100 * self.energy / self.usedenergy


def Safeguards(self):
    ##### SAFEGUARDS
    self.coreTemp = np.clip(self.coreTemp, self.T0, self.coremeltingpoint)
    ## RESET
    if self.coreTemp >= self.coremeltingpoint:
        print("Core damaged: Melting. Simulation is reset.")
        Reset_(self)

    ## SCRAM
    if (
        self.primaryTemp > 0.5 * self.coremeltingpoint
        or self.coreTemp > 0.5 * self.coremeltingpoint
    ):
        Scram_(self)

    ## CONSERVATION LAW
    nuclear_energy = self.pwr * self.dt  # source, positive
    #
    temperature_energy_f = self.coreThCap * self.coremass * (
        self.coreTemp
    ) + self.calory * self.coolantmass * (
        self.primaryTemp + self.secondaryTemp
    )  # positive
    dE_temp = temperature_energy_f - self.temperature_energy_i
    self.temperature_energy_i = self.coreThCap * self.coremass * (
        self.coreTemp
    ) + self.calory * self.coolantmass * (
        self.primaryTemp + self.secondaryTemp
    )  # positive
    #
    refrigeration_energy = self.refrigeration  # negative
    electr_energy = self.epwr  # negative

    balance = nuclear_energy - dE_temp + refrigeration_energy + electr_energy


def Reaction(self):
    Core(self)
    PrimaryLoop(self)
    SecondaryLoop(self)
    SteamGenerator(self)
    HeatWell(self)
    TurbineGenerator(self)
    Safeguards(self)
