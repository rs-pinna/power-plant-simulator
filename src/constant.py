# -*- coding: utf-8 -*-

#### universal constant
class phys_const():
    def __init__(self):
        self.T0 = 273.15        # Kelvin
        self.calory = 4186e-6       # Water thermal capacity [MJ]
        self.steamMinT= 453.15      # min temp to produce steam (180C) [K]
        self.vapheat = 2.272        # water vaporization heat [Mj/kg]


#### operative condition
class plant_specs():
    def __init__(self):
        self.reservoirMass = 1e8
        self.maxsteamfr = 100       # max steam flow rate kg/s
        self.coolantmass = 5e5  #kg
        self.coremass = 1e6   # core mass solid+water [kg]
        self.maxpwr = 4000      # MWt
        self.totenergy=4000*3600*0.5   # total fuel energy MWh
        self.maxprimarywfr = 10e3   # max water flow rate, kg/s
        self.maxsecondarywfr = 10e3   #max water flow rate, kg/s
        self.dt = 0.1       # granularity in seconds

class initial_state():
    def __init__(self):
        # variables
        self.seconds = 0    # clock [s]
        self.vect = 0 # control rod vector [%]
        self.privect = 1 # primary coolant vector [%]
        self.secvect = 1 # secondary coolant vector [%]
        self.pwr = 1    # core thermal power [MWt]
        self.k = 0      # reaction criticality coeff
        self.ktarget = 0.99
        self.coreTemp = 293.15 # kelvin
        self.epwr = 0    # electrical power output [MWe]
        self.usedenergy = 1
        self.primaryTemp = 293.15 # kelvin
        self.primaryPress = 1   # bar
        self.secondaryPress = 1   # bar
        self.secondaryTemp = 293.15 # kelvin
        self.primarywfr = 1   # max water flow rate, kg/s
        self.secondarywfr = 1   #max water flow rate, kg/s
        self.steamfr = 0        # steam flow rate kg/s
        self.reservoirTemp = 293.15
        self.energy = 0
        #self.autorod=False
