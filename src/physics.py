# -*- coding: utf-8 -*-
import numpy as np
import src.controls as controls


class Plant:
    def __init__(self):
        None

    def CorePwr(self, sim: object):
        ############
        # CORE
        sim.burnup = sim.usedenergy / sim.totenergy
        sim.poison = np.amax([0, sim.burnup * (0.1 - 0.1 * sim.pwr / sim.maxpwr)])
        sim.k = (
            (0.96 + sim.vect / 100.0)  # control rod effect
            * (1.05 - 0.05 * sim.coreTemp / 900.0)  # thermal coeff effect
            * (1 - 0.5 * sim.burnup)  # burnup effect
            * (1 - sim.poison)  # poisoning effect
        )
        sim.k = np.clip(sim.k, 0.5, 1.5)
        #
        sim.pwr += (
            (sim.k - 1) * (sim.pwr) * sim.dt
        )  # integration exponential decay differential equation
        sim.pwr = np.clip(
            sim.pwr,
            10 + (0.05 * sim.maxpwr * sim.burnup),
            10 * sim.maxpwr,
        )

        sim.usedenergy += sim.pwr * sim.dt  # integration of the used nuclear energy

        #######

    def PrimaryLoopPwr(self, sim: object):
        # PRIMARY COOLING
        sim.primarywfr = sim.prim_slider.get()  # primary cooling kg/s

        sim.primarycooling = (
            sim.calory * sim.primarywfr * (sim.primaryTemp - sim.coreTemp)
        )  # primary loop cooling power MW

    def SecondaryLoopPwr(self, sim: object):
        ############
        # SECONDARY COOLING
        sim.secondarywfr = sim.sec_slider.get()  # secondary cooling kg/s
        sim.secondarycooling = (
            sim.secondarywfr * (sim.secondaryTemp - sim.primaryTemp) * sim.calory
        )  # secondary loop cooling power MW

    def SteamGenerator(self, sim: object):
        _t = [273.0, 373.0, 573.0, 673.0, 1200]  # secondary loop temperature
        _f = [0.0, 0.001, 0.5, 0.8, 1.0]  # steam generation coefficient
        sim.steamfr = sim.secondarywfr * np.interp(
            sim.secondaryTemp, _t, _f
        )  # steam flow rate [kg/s]
        sim.exhaust_temp = sim.secondaryTemp

    def HeatWellPwr(self, sim: object):
        ########
        # WASTE HEAT
        sim.refrigeration = -sim.steamfr * sim.vapheat
        sim.wasted_energy += sim.refrigeration * sim.dt

    def TurbineGeneratorPwr(self, sim: object):
        # Calcolo potenza elettrica (efficienza di conversione energia del vapore = 1)
        sim.epwr = -sim.steamfr * (sim.exhaust_temp - sim.reservoirTemp) * sim.calory
        sim.el_energy += sim.epwr * sim.dt
        sim.d_eta_el = 100 * sim.epwr / (sim.epwr + sim.refrigeration + 1e-12)
        sim.eta_el = np.abs(100 * sim.el_energy / sim.usedenergy)

    def temperature_update(self, sim: object):
        sim.coreTemp += (sim.pwr * sim.dt + sim.primarycooling * sim.dt) / (
            sim.coreThCap * sim.coremass
        )
        sim.primaryTemp += (
            -sim.primarycooling * sim.dt + sim.secondarycooling * sim.dt
        ) / (sim.calory * sim.coolantmass)
        sim.secondaryTemp += (
            (-sim.secondarycooling + sim.epwr + sim.refrigeration) * sim.dt
        ) / (sim.calory * sim.coolantmass)

    def pressure_update(self, sim: object):
        sim.primaryPress = np.amin([1e6, np.exp((sim.primaryTemp / sim.T0))])
        sim.secondaryPress = np.amin([1e6, np.exp((sim.secondaryTemp / sim.T0))])

    def Safeguards(self, sim: object):
        ##### SAFEGUARDS
        sim.coreTemp = np.clip(sim.coreTemp, 0, sim.coremeltingpoint)
        ## RESET
        if sim.coreTemp >= sim.coremeltingpoint:
            print("Core damaged: Melting. Simulation is reset.")
            controls.Reset_(sim)

        ## SCRAM
        if (
            sim.primaryTemp > 0.5 * sim.coremeltingpoint
            or sim.coreTemp > 0.5 * sim.coremeltingpoint
        ):
            controls.Scram_(sim)

        ## CONSERVATION LAW
        nuclear_energy = sim.pwr * sim.dt  # source, positive
        #

        temperature_energy_f = sim.coreThCap * sim.coremass * (
            sim.coreTemp
        ) + sim.calory * sim.coolantmass * (
            sim.primaryTemp + sim.secondaryTemp
        )  # positive
        dE_temp = temperature_energy_f - sim.temperature_energy_i
        sim.temperature_energy_i = temperature_energy_f  # positive
        #

        refrigeration_energy = sim.refrigeration * sim.dt  # negative
        electr_energy = sim.epwr * sim.dt  # negative

        # spot balance should be null
        balance = nuclear_energy + refrigeration_energy + electr_energy - dE_temp

        # total balance
        total_balance = (
            sim.usedenergy  # produced energy in the core
            - (
                temperature_energy_f - sim.temperature_energy_0
            )  # stored energy in the coolant
            + sim.el_energy  # electrical energy produced
            + sim.wasted_energy  # dissipated energy by the cooling tower
        )

        if (np.abs(balance) > 1e-6) or (np.abs(total_balance) > 1e-6):
            raise ValueError("Energy conservation law violated. Simulation is reset.")

    def Reaction(self, sim: object):
        self.CorePwr(sim)
        self.PrimaryLoopPwr(sim)
        self.SecondaryLoopPwr(sim)
        self.SteamGenerator(sim)
        self.HeatWellPwr(sim)
        self.TurbineGeneratorPwr(sim)
        self.temperature_update(sim)
        self.pressure_update(sim)
        self.Safeguards(sim)
        controls.Autopower(sim)  # automatic power control to maxpwr
        controls.Autorod(sim)  # automatic rod control update
        controls.Autoprimary(sim)
        controls.Autosecondary(sim)
