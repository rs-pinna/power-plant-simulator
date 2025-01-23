# -*- coding: utf-8 -*-
import numpy as np
import src.controls as controls
from src.constant import PhysConst
from src.constant import PlantSpecs

phys_const = PhysConst()
plant_specs = PlantSpecs()


class Plant:
    """
    Here is a succinct explanation of what each class method does:

    - init: Initializes the Plant class, but does not perform any specific actions.
    - CorePwr: Computes the core power and its related parameters, including neutron multiplication factor, burnup, and poisoning effect.
    - PrimaryLoopPwr: Calculates the primary cooling loop power based on the difference between primary coolant temperature and core temperature.
    - SecondaryLoopPwr: Calculates the secondary cooling loop power based on the difference between secondary coolant temperature and primary coolant temperature.
    - SteamGenerator: Calculates the steam flow rate and exhaust temperature in the secondary loop.
    - HeatWellPwr: Calculates the waste heat power (refrigeration) in the heat well.
    - TurbineGeneratorPwr: Calculates the electric power output of the turbine-generator.
    - temperature_update: Updates the temperatures of the reactor core, primary loop, and secondary loop.
    - pressure_update: Updates the primary and secondary coolant pressures based on their temperatures.
    - Safeguards: Checks the temperatures and pressures against physical limits and performs actions to prevent unphysical results, such as resetting the simulation or shutting down the reactor.
    - Reaction: Updates the simulation state according to the laws of physics, calling other methods to update power output, temperatures, and pressures.

    Note that this class appears to be part of a nuclear power plant simulation, and the methods are designed to model the behavior of various components of the plant.
    """

    def __init__(self):
        None

    def CorePwr(self, sim: object) -> None:
        ############
        # CORE
        """
        Computes the core power and its related parameters.

        Parameters
        ----------
        sim : object
            The simulation object to be updated.

        Returns
        -------
        None

        Notes
        -----
        The core power is computed from the neutron multiplication factor k.
        The neutron multiplication factor k is computed from the control rod
        position, the thermal coefficient, the burnup and the poisoning effect.
        The core power is then integrated using the exponential decay
        differential equation. The used nuclear energy is also integrated.
        The core power is clipped to be between 10 W and 10 times the maximum
        power.
        """
        sim.burnup = sim.usedenergy / plant_specs.totenergy
        sim.poison = np.amax(
            [0, sim.burnup * (0.1 - 0.1 * sim.pwr / plant_specs.maxpwr)]
        )
        sim.k = (
            (0.96 + sim.vect / 100.0)  # control rod effect
            * (1.05 - 0.05 * sim.coreTemp / 900.0)  # thermal coeff effect
            * (1 - 0.5 * sim.burnup)  # burnup effect
            * (1 - sim.poison)  # poisoning effect
        )
        sim.k = np.clip(sim.k, 0.5, 1.5)
        #
        sim.pwr += (
            (sim.k - 1) * (sim.pwr) * plant_specs.dt
        )  # integration exponential decay differential equation
        sim.pwr = np.clip(
            sim.pwr,
            10 + (0.05 * plant_specs.maxpwr * sim.burnup),
            10 * plant_specs.maxpwr,
        )

        sim.usedenergy += (
            sim.pwr * plant_specs.dt
        )  # integration of the used nuclear energy

        #######

    def PrimaryLoopPwr(self, sim: object) -> None:
        # PRIMARY COOLING
        """
        Calculates the primary cooling loop power.

        This function retrieves the primary cooling water flow rate from the
        simulation's primary slider and calculates the primary loop cooling power
        based on the difference between primary coolant temperature and core temperature.

        Parameters
        ----------
        sim : object
            The simulation object containing the current state and parameters.

        Returns
        -------
        None
        """

        sim.primarywfr = sim.prim_slider.get()  # primary cooling kg/s

        sim.primarycooling = (
            phys_const.calory * sim.primarywfr * (sim.primaryTemp - sim.coreTemp)
        )  # primary loop cooling power MW

    def SecondaryLoopPwr(self, sim: object):
        ############
        # SECONDARY COOLING
        """
        Calculates the secondary cooling loop power.

        This function retrieves the secondary cooling water flow rate from the
        simulation's secondary slider and calculates the secondary loop cooling power
        based on the difference between secondary coolant temperature and primary coolant
        temperature.

        Parameters
        ----------
        sim : object
            The simulation object containing the current state and parameters.

        Returns
        -------
        None
        """
        sim.secondarywfr = sim.sec_slider.get()  # secondary cooling kg/s
        sim.secondarycooling = (
            sim.secondarywfr * (sim.secondaryTemp - sim.primaryTemp) * phys_const.calory
        )  # secondary loop cooling power MW

    def SteamGenerator(self, sim: object) -> None:
        """
        Calculates the steam flow rate and exhaust temperature in the secondary loop.

        This function uses the secondary cooling water flow rate and temperature
        to determine the steam flow rate using a linear interpolation of predefined
        steam generation coefficients. The exhaust temperature is set to the current
        secondary temperature.

        Parameters
        ----------
        sim : object
            The simulation object containing the current state and parameters.

        Returns
        -------
        None
        """

        _t = [273.0, 373.0, 573.0, 673.0, 1200]  # secondary loop temperature
        _f = [0.0, 0.001, 0.5, 0.8, 1.0]  # steam generation coefficient
        sim.steamfr = sim.secondarywfr * np.interp(
            sim.secondaryTemp, _t, _f
        )  # steam flow rate [kg/s]
        sim.exhaust_temp = sim.secondaryTemp

    def HeatWellPwr(self, sim: object):
        ########
        # WASTE HEAT
        """
        Calculates the waste heat power (refrigeration) in the heat well.

        The waste heat power is calculated as the product of the steam flow rate and the
        vaporization heat of water. The result is stored in the simulation object as the
        refrigeration power.

        Parameters
        ----------
        sim : object
            The simulation object containing the current state and parameters.

        Returns
        -------
        None
        """
        sim.refrigeration = -sim.steamfr * phys_const.vapheat
        sim.wasted_energy += sim.refrigeration * plant_specs.dt

    def TurbineGeneratorPwr(self, sim: object) -> None:
        """
        Calculates the electric power output of the turbine-generator.

        The electric power is calculated as the product of the steam flow rate and the
        vaporization heat of water, multiplied by the temperature difference between
        the exhaust temperature and the reservoir temperature. The result is stored in the
        simulation object as the electric power.

        Parameters
        ----------
        sim : object
            The simulation object containing the current state and parameters.

        Returns
        -------
        None
        """
        sim.epwr = (
            -sim.steamfr
            * (sim.exhaust_temp - plant_specs.reservoirTemp)
            * phys_const.calory
        )
        sim.el_energy += sim.epwr * plant_specs.dt
        sim.d_eta_el = 100 * sim.epwr / (sim.epwr + sim.refrigeration + 1e-12)
        sim.eta_el = np.abs(100 * sim.el_energy / sim.usedenergy)

    def temperature_update(self, sim: object):
        """
        Updates the temperatures of the reactor core, primary loop, and secondary loop.

        The temperatures are updated by numerically integrating the heat transfer rates
        calculated in the other methods.

        Parameters
        ----------
        sim : object
            The simulation object containing the current state and parameters.

        Returns
        -------
        None
        """
        sim.coreTemp += (
            sim.pwr * plant_specs.dt + sim.primarycooling * plant_specs.dt
        ) / (phys_const.coreThCap * plant_specs.coremass)
        sim.primaryTemp += (
            -sim.primarycooling * plant_specs.dt + sim.secondarycooling * plant_specs.dt
        ) / (phys_const.calory * plant_specs.coolantmass)
        sim.secondaryTemp += (
            (-sim.secondarycooling + sim.epwr + sim.refrigeration) * plant_specs.dt
        ) / (phys_const.calory * plant_specs.coolantmass)

    def pressure_update(self, sim: object):
        """
        Updates the primary and secondary coolant pressures based on their temperatures.

        The pressure is calculated as the exponential of the temperature divided by the
        reference temperature (T0). The result is clipped to a maximum value of 1e6 Pa.

        Parameters
        ----------
        sim : object
            The simulation object containing the current state and parameters.

        Returns
        -------
        None
        """
        sim.primaryPress = np.amin([1e6, np.exp((sim.primaryTemp / phys_const.T0))])
        sim.secondaryPress = np.amin([1e6, np.exp((sim.secondaryTemp / phys_const.T0))])

    def Safeguards(self, sim: object) -> None:
        ##### SAFEGUARDS
        """
        Safeguards to prevent the simulation from producing unphysical results.

        Checks the temperatures and pressures against a set of physical limits.
        If any of these limits are exceeded, the simulation is reset or the
        reactor is shut down (SCRAM).

        Also checks the conservation of energy at each time step. If the
        energy balance is not respected, the simulation is reset.

        Parameters
        ----------
        sim : object
            The simulation object containing the current state and parameters.

        Returns
        -------
        None
        """
        sim.coreTemp = np.clip(sim.coreTemp, 0, phys_const.coremeltingpoint)
        ## RESET
        if sim.coreTemp >= phys_const.coremeltingpoint:
            print("Core damaged: Melting. Simulation is reset.")
            controls.Reset_(sim)

        ## SCRAM
        if (
            sim.primaryTemp > 0.5 * phys_const.coremeltingpoint
            or sim.coreTemp > 0.5 * phys_const.coremeltingpoint
        ):
            controls.Scram_(sim)

        ## CONSERVATION LAW
        nuclear_energy = sim.pwr * plant_specs.dt  # source, positive
        #

        temperature_energy_f = phys_const.coreThCap * plant_specs.coremass * (
            sim.coreTemp
        ) + phys_const.calory * plant_specs.coolantmass * (
            sim.primaryTemp + sim.secondaryTemp
        )  # positive
        dE_temp = temperature_energy_f - sim.temperature_energy_i
        sim.temperature_energy_i = temperature_energy_f  # positive
        #

        refrigeration_energy = sim.refrigeration * plant_specs.dt  # negative
        electr_energy = sim.epwr * plant_specs.dt  # negative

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

    def Reaction(self, sim: object) -> None:
        """
        Updates the simulation state according to the laws of physics.

        This function should be called at each time step of the simulation.
        It updates the power output of the core, primary and secondary loops,
        steam generator, heat well, turbine generator, and temperatures and
        pressures of all components.

        Parameters
        ----------
        sim : object
            The simulation object containing the current state and parameters.

        Returns
        -------
        None
        """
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
