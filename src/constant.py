# -*- coding: utf-8 -*-
import sys

sys.path.append("src")


#### universal constant
class PhysConst:
    def __init__(self):
        self.T0 = 273.15  # Kelvin
        self.calory = 4.186e-3  # Water thermal capacity [MJ/kg/K]
        self.vapheat = 2.272  # water vaporization heat [MJ/kg]
        self.coreThCap = 0.502e-3  # core thermal capacity [MJ/kg/K]
        self.coremeltingpoint = 2500  # core melting point [K]


#### operative condition
class PlantSpecs:
    def __init__(self):
        self.coolantmass = 5e5  # kg
        self.coremass = 1e6  # core mass solid+water [kg]
        self.maxpwr = 4000  # MWt
        self.totenergy = 4000 * 3600 * 0.5  # total fuel energy MWh
        self.maxprimarywfr = 10e3  # max water flow rate, kg/s
        self.maxsecondarywfr = 10e3  # max water flow rate, kg/s
        self.dt = 0.01  # granularity in seconds
        self.reservoirTemp = 293.15  # reservoir temperature, K (constant)


class InitialState:
    def __init__(self):
        plant_specs = PlantSpecs()
        phys_const = PhysConst()
        # variables
        self.seconds = 0.0  # clock [s]
        self.autopwr = True
        self.vect = 0.0  # control rod vector [%]
        self.privect = 1.0  # primary coolant vector [%]
        self.secvect = 1.0  # secondary coolant vector [%]
        self.pwr = 1.0  # core thermal power [MWt]
        self.k = 0.0  # reaction criticality coeff
        self.ktarget = 0.99
        self.coreTemp = 293.15  # kelvin
        self.epwr = 0.0  # electrical power output [MWe]
        self.steam_pwr = 0.0  # steam latent power  [MW]
        self.usedenergy = 0.0
        self.primaryTemp = 293.15  # kelvin
        self.primaryPress = 1.0  # bar
        self.secondaryPress = 1.0  # bar
        self.secondaryTemp = 293.15  # kelvin
        self.exhaust_temp = 293.15  # kelvin
        self.primarywfr = 100.0  # max water flow rate, kg/s
        self.primarycooling = 0.0  # MW
        self.secondarywfr = 100.0  # max water flow rate, kg/s
        self.secondarycooling = 0.0  # MW
        self.steamfr = 0.0  # steam flow rate kg/s
        self.refrigeration = 0.0  # MW
        self.el_energy = 0.0
        self.eta_el = 0.0
        self.wasted_energy = 0.0
        self.temperature_energy_0 = phys_const.coreThCap * plant_specs.coremass * (
            self.coreTemp
        ) + phys_const.calory * plant_specs.coolantmass * (
            self.primaryTemp + self.secondaryTemp
        )  # initial coolant energy [MJ] (constant)
        self.temperature_energy_i = self.temperature_energy_0
