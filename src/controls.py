import numpy as np
from src.constant import PhysConst
from src.constant import PlantSpecs
from src.constant import InitialState

phys_const = PhysConst()
plant_specs = PlantSpecs()


def Change_k(sim: object, delta: float) -> None:
    """
    Adjusts the target criticality coefficient (k) by a specified delta.

    Args:
        sim: Object containing the simulation parameters, including the current target k value.
        delta: The change to apply to the target k value.

    This function modifies the target k value by adding the delta and ensures
    that it stays within the specified range [0.9, 1.1].
    """

    sim.ktarget += delta
    sim.ktarget = np.clip(sim.ktarget, 0.9, 1.1)


def Control_pwr(sim: object, b: float) -> None:
    """
    Changes the control rod height by b.

    Args:
        sim: Object containing the simulation parameters.
        b: Change in the control rod height.

    Returns:
        None
    """

    sim.vect += b
    sim.vect = np.clip(sim.vect, 0, 100)


def Autorod(sim: object) -> None:
    """
    Automatic control rod adjustment to maintain the target criticality coefficient (ktarget).

    If the current criticality coefficient (k) is higher than the target, the control rod is
    lowered by 0.05 to reduce the power output. If the current k is lower than the target, the
    control rod is raised by 0.05 to increase the power output.

    Args:
        sim: Object containing the simulation parameters, including the current k and ktarget values.

    Returns:
        None
    """
    if sim.k > sim.ktarget:
        Control_pwr(sim, -0.05)
    if sim.k < sim.ktarget:
        Control_pwr(sim, 0.05)


def Autopower(sim: object) -> None:
    """
    Automatic power control to maintain the target power output.

    If automatic power control is enabled, this function adjusts the target criticality
    coefficient (ktarget) to maintain the power output at the target level (maxpwr).

    If the current power output is lower than the target, the target k is increased
    by 0.05 to increase the power output. If the current power output is higher than
    the target, the target k is decreased by 0.05 to reduce the power output.

    Args:
        sim: Object containing the simulation parameters, including the current power
            output and target power output.

    Returns:
        None
    """
    if sim.autopwr:
        error = 1 - sim.pwr / plant_specs.maxpwr
        sim.ktarget = 1 + 0.05 * error


def Autoprimary(sim: object) -> None:
    """
    Automatic primary cooling control to maintain the target core temperature (600C).

    If automatic power control is enabled, this function adjusts the primary cooling
    flow rate to maintain the target core temperature.

    If the current core temperature is lower than the target, the primary cooling
    flow rate is decreased by 0.1 * error to reduce the cooling. If the current core
    temperature is higher than the target, the primary cooling flow rate is increased
    by 0.1 * error to increase the cooling.

    Args:
        sim: Object containing the simulation parameters, including the current
            core temperature and target core temperature.

    Returns:
        None
    """
    if sim.autopwr:
        error = sim.coreTemp - (700 + phys_const.T0)
        sim.primarywfr += 0.1 * error
        sim.primarywfr = np.clip(sim.primarywfr, 1000, plant_specs.maxprimarywfr)
        sim.prim_slider.set(sim.primarywfr)


def Autosecondary(sim: object) -> None:
    """
    Automatic secondary cooling control to maintain the target core temperature (700C).

    If automatic power control is enabled and the primary cooling flow rate is above
    90% of the maximum, this function adjusts the secondary cooling flow rate to
    maintain the target core temperature.

    If the current primary temperature is lower than the target, the secondary cooling
    flow rate is decreased by 0.1 * error to reduce the cooling. If the current core
    temperature is higher than the target, the secondary cooling flow rate is increased
    by 0.1 * error to increase the cooling.

    Args:
        sim: Object containing the simulation parameters, including the current
            core temperature and target core temperature.

    Returns:
        None
    """
    if sim.autopwr:
        error = sim.primaryTemp - (600 + phys_const.T0)
        sim.secondarywfr += 0.01 * error
        sim.secondarywfr = np.clip(sim.secondarywfr, 1000, plant_specs.maxsecondarywfr)
        sim.sec_slider.set(sim.secondarywfr)


def Scram_(sim: object) -> None:
    """
    Initiates an emergency shutdown (SCRAM) of the reactor.

    This function sets the control rod vector to zero to rapidly reduce
    the reactor's power output. It also sets the target criticality coefficient
    (ktarget) to 0.90, disables automatic power control, and adjusts both
    primary and secondary cooling flow rates to their maximum values.

    Args:
        sim: Object containing the simulation parameters, including the control
            rod vector, target criticality coefficient, automatic power control
            status, and cooling flow rates.

    Returns:
        None
    """

    print("SCRAM! SCRAM! SCRAM!")
    sim.vect = 0
    sim.ktarget = 0.90
    sim.autopwr = False
    sim.prim_slider.set(plant_specs.maxprimarywfr)
    sim.sec_slider.set(plant_specs.maxsecondarywfr)


def Reset_(sim: object) -> None:
    """
    Resets the simulation to its initial state.

    This function prints a message indicating the simulation has been reset,
    moves the control rod to its initial position, resets the simulation
    parameters to their initial values, and sets the primary and secondary
    cooling flow rates to their initial values.

    Args:
        sim: Object containing the simulation parameters and GUI components.

    Returns:
        None
    """

    print("RESET!")
    sim.canvas.move(sim.rod1, 0, sim.vect)
    InitialState.__init__(sim)
    sim.prim_slider.set(sim.primarywfr)
    sim.sec_slider.set(sim.secondarywfr)
