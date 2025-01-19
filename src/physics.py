# -*- coding: utf-8 -*-
import numpy as np
from controls import *


def CorePwr(self):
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
    self.pwr = (
        self.pwr
        * np.exp(  # (self.pwr - 0.05 * self.maxpwr * self.burnup) * np.exp(
            0.98 * (self.k - 1)
        )
    )  # core power MW
    self.k = np.clip(self.k, 0.5, 1.5)
    self.pwr = np.clip(
        self.pwr, 10 + (0.05 * self.maxpwr * self.burnup), 10 * self.maxpwr
    )

    self.usedenergy += self.pwr * self.dt

    #######


def PrimaryLoopPwr(self):
    # PRIMARY COOLING
    self.primarywfr = self.prim_slider.get()  # primary cooling kg/s

    self.primarycooling = (
        self.calory * self.primarywfr * (self.primaryTemp - self.coreTemp)
    )  # primary loop cooling power MW


def SecondaryLoopPwr(self):
    ############
    # SECONDARY COOLING
    self.secondarywfr = self.sec_slider.get()  # secondary cooling kg/s
    self.secondarycooling = (
        self.secondarywfr * (self.secondaryTemp - self.primaryTemp) * self.calory
    )  # secondary loop cooling power MW


def SteamGenerator(self):
    _t = [273.0, 373.0, 573.0, 673.0, 1200]  # secondary loop temperature
    _f = [0.0, 0.001, 0.5, 0.8, 1.0]  # steam generation coefficient
    self.steamfr = self.secondarywfr * np.interp(
        self.secondaryTemp, _t, _f
    )  # steam flow rate [kg/s]
    self.exhaust_temp = self.secondaryTemp


def HeatWellPwr(self):
    ########
    # WASTE HEAT
    self.refrigeration = -self.steamfr * self.vapheat
    self.wasted_energy += self.refrigeration * self.dt

def TurbineGeneratorPwr(self):
    # Calcolo potenza elettrica (efficienza di conversione energia del vapore = 1)
    self.epwr = -self.steamfr * (self.exhaust_temp - self.reservoirTemp) * self.calory
    self.el_energy += self.epwr * self.dt
    self.d_eta_el = 100 * self.epwr / (self.epwr + self.refrigeration + 1e-12)
    self.eta_el = np.abs(100 * self.el_energy / self.usedenergy)


def temperature_update(self):
    self.coreTemp += (self.pwr * self.dt + self.primarycooling * self.dt) / (
        self.coreThCap * self.coremass
    )
    self.primaryTemp += (
        -self.primarycooling * self.dt + self.secondarycooling * self.dt
    ) / (self.calory * self.coolantmass)
    self.secondaryTemp += (
        (-self.secondarycooling + self.epwr + self.refrigeration) * self.dt
    ) / (self.calory * self.coolantmass)


def pressure_update(self):
    self.primaryPress = np.amin([1e6, np.exp((self.primaryTemp / self.T0))])
    self.secondaryPress = np.amin([1e6, np.exp((self.secondaryTemp / self.T0))])



def Safeguards(self):
    ##### SAFEGUARDS
    self.coreTemp = np.clip(self.coreTemp, 0, self.coremeltingpoint)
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
    self.temperature_energy_i = temperature_energy_f  # positive
    #

    refrigeration_energy = self.refrigeration * self.dt  # negative
    electr_energy = self.epwr * self.dt  # negative

    # spot balance should be null
    balance = nuclear_energy + refrigeration_energy + electr_energy - dE_temp

    # total balance
    total_balance = (
        self.usedenergy  # produced energy in the core
        - (
            temperature_energy_f - self.temperature_energy_0
        )  # stored energy in the coolant
        + self.el_energy  # electrical energy produced
        + self.wasted_energy  # dissipated energy by the cooling tower
    )
    """
    print("#####")
    print("used energy: ", self.usedenergy)
    print("temperature energy: ", temperature_energy_f - self.temperature_energy_0)
    print("wasted energy: ", self.wasted_energy)
    print("el energy: ", self.el_energy)
    print("Balance: ", balance)
    print("Total balance: ", total_balance)
    """
    if (np.abs(balance) > 1e-6) or (np.abs(total_balance) > 1e-6):
        print("Energy conservation law violated. Simulation is reset.")
        quit()


def Reaction(self):
    CorePwr(self)
    PrimaryLoopPwr(self)
    SecondaryLoopPwr(self)
    SteamGenerator(self)
    HeatWellPwr(self)
    TurbineGeneratorPwr(self)
    temperature_update(self)
    pressure_update(self)
    Safeguards(self)
