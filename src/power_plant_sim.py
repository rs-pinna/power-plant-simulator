# -*- coding: utf-8 -*-
"""
Program to simulate nuclear reactor with a GUI
Roberto S. Pinna 2020
"""

from tkinter import Tk, Canvas, Button, Scale, PhotoImage, NW, CENTER
import tk_tools
from src.constant import PhysConst
from src.constant import PlantSpecs
from src.constant import InitialState
from src.physics import Plant
import src.controls as controls
import csv
import os
from datetime import datetime

phys_const = PhysConst()
plant_specs = PlantSpecs()


class Simulation(object):
    """
    This class definition creates a GUI for a nuclear reactor simulation.
    Here's a brief explanation of what each method does:

    - __init__: Initializes the class and sets up the GUI. It initializes various constants,
    - sets up the GUI window, creates buttons, sliders, and gauges for the reactor's power,
    reactivity, core temperature, and other parameters.
    - init_gui__: Initializes the GUI. It sets up the window, canvas, clock, buttons,
    sliders, gauges, and other elements of the GUI.
    - update_gui: Updates the text and values of various GUI elements based on the current state of the reactor.
    - auto_rod: Toggles the automatic power control on and off.
    - update: Updates the state of the reactor and calls update_gui to update the GUI. It is called repeatedly using canvas.after to create a simulation loop.

    The class also has various attributes that store the current state of the reactor,
    such as power, reactivity, core temperature, and other parameters
    """

    def __init__(self):
        """
        Initializes the class and sets up the GUI. It initializes various constants,
        sets up the GUI window, creates buttons, sliders, and gauges for the reactor's power,
        reactivity, core temperature, and other parameters.
        """
        InitialState.__init__(self)  #### SIMULATION INITIALIZATION
        self.Plant = Plant()
        self.datalog = []
        self.csv_filename = self.initialize_csv()

        #### GUI
        self.init_gui__()

    def initialize_csv(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"log/simulation_data_{timestamp}.csv"
        os.makedirs(os.path.dirname(filename), exist_ok=True)

        # Get all numerical attribute names
        #headers = [
        #    key for key, value in vars(self).items() if isinstance(value, (int, float))
        #]
        self.main_variables = vars(InitialState()).keys()

        with open(filename, mode="w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(self.main_variables)
        return filename

    def init_gui__(self):
        """
        Initializes the graphical user interface (GUI) for the reactor simulation.

        This method sets up the main window and canvas for the GUI, and adds various
        interactive elements such as buttons, sliders, gauges, and a clock display.
        It creates controls for adjusting the reactor power, reactivity, and core
        temperature, as well as displays for monitoring these parameters. Additionally,
        it includes functionality for resetting the simulation, initiating an emergency
        shutdown (SCRAM), and toggling automatic power control. The GUI layout is
        organized to provide a comprehensive overview of the reactor's state and controls.
        """
        #### CANVAS
        self.root = Tk()
        self.imgpx = 5
        self.imgpy = 50
        self.root.title = "Reactor"
        self.root.resizable(0, 0)
        self.root.wm_attributes("-topmost", 1)
        self.canvas = Canvas(
            self.root, width=1400, height=800, bd=0, highlightthickness=0, bg="#5F9EA0"
        )
        self.canvas.pack()
        #### CLOCK
        self.clock = tk_tools.SevenSegmentDigits(
            self.root, digits=6, height=40, digit_color="red", background="black"
        )
        self.window0 = self.canvas.create_window(
            20, 570, anchor="nw", window=self.clock
        )
        self.clock.set_value("000000")

        #### BUTTONS
        # increase rod pos button
        button_rodinc = Button(
            self.root,
            text="Rods +1%",
            command=lambda: controls.Change_k(self, 0.01),
            anchor=NW,
        )
        # button_rodinc.configure(width=10, activebackground="blue")
        self.window1 = self.canvas.create_window(
            10, 640, anchor="nw", window=button_rodinc
        )

        # decrease rod pos button
        button_roddec = Button(
            self.root,
            text="Rods -1%",
            command=lambda: controls.Change_k(self, -0.01),
            anchor=NW,
        )
        # button_roddec.configure(width=10, background="gray", activebackground="blue")
        self.window1 = self.canvas.create_window(
            10, 670, anchor="nw", window=button_roddec
        )

        # increase rod pos button fine
        button_rodincf = Button(
            self.root,
            text="Rods +0.1%",
            command=lambda: controls.Change_k(self, 0.001),
            anchor=NW,
        )
        # button_rodinc.configure(width=10, activebackground="blue")
        self.window1 = self.canvas.create_window(
            110, 640, anchor="nw", window=button_rodincf
        )

        # decrease rod pos button fine
        button_roddecf = Button(
            self.root,
            text="Rods -0.1%",
            command=lambda: controls.Change_k(self, -0.001),
            anchor=NW,
        )
        # button_roddecf.configure(width=10, background="gray", activebackground="blue")
        self.window1 = self.canvas.create_window(
            110, 670, anchor="nw", window=button_roddecf
        )

        # auto pilot rod
        button_autorod = Button(
            self.root,
            text="Auto: %s" % self.autopwr,
            command=self.auto_rod,
            anchor=NW,
        )
        # button_autorod.configure(width=10, background="gray", activebackground="blue")
        self.window1 = self.canvas.create_window(
            10, 700, anchor="nw", window=button_autorod
        )

        # scram button
        button_scram = Button(
            self.root, text="SCRAM", command=lambda: controls.Scram_(self), anchor=NW
        )
        # button_scram.configure(width=10, background="gray", activebackground="blue")
        self.window1 = self.canvas.create_window(
            10, 750, anchor="nw", window=button_scram
        )

        # reset button
        button_quit = Button(
            self.root, text="Reset", command=lambda: controls.Reset_(self), anchor=NW
        )
        # button_quit.configure(width=10, background="gray", activebackground="blue")
        self.window1 = self.canvas.create_window(
            110, 750, anchor="nw", window=button_quit
        )

        ##### SLIDERS
        # Primary slider
        self.prim_slider = Scale(self.root, from_=plant_specs.maxprimarywfr, to=0)
        self.prim_slider.set(0)
        self.window2 = self.canvas.create_window(
            210, 600, anchor="nw", window=self.prim_slider
        )

        # Primary slider
        self.sec_slider = Scale(self.root, from_=plant_specs.maxsecondarywfr, to=0)
        self.sec_slider.set(0)
        self.window2 = self.canvas.create_window(
            270, 600, anchor="nw", window=self.sec_slider
        )

        #### GAUGES
        self.backgr_low = self.canvas.create_rectangle(1905, 450, 0, 0, fill="grey")
        self.canvas.move(self.backgr_low, 0, 550)

        self.gauge_pwr = tk_tools.Gauge(
            self.root,
            min_value=0.0,
            max_value=plant_specs.maxpwr * 1.5,
            width=240,
            height=110,
            label="Reactor PWR",
            unit=" MWt",
            divisions=11,
            yellow=60,
            red=80,
            yellow_low=0,
            red_low=10,
            bg="lightgrey",
        )
        self.window3 = self.canvas.create_window(
            350, 560, anchor="nw", window=self.gauge_pwr
        )

        self.gauge_k = tk_tools.Gauge(
            self.root,
            min_value=0.900,
            max_value=1.1,
            width=240,
            height=110,
            label="Reactivity",
            unit="",
            divisions=11,
            yellow=60,
            red=80,
            yellow_low=40,
            red_low=20,
            bg="lightgrey",
        )
        self.window3 = self.canvas.create_window(
            600, 560, anchor="nw", window=self.gauge_k
        )

        self.gauge_coreT = tk_tools.Gauge(
            self.root,
            min_value=0,
            max_value=800,
            width=240,
            height=110,
            label="Core T",
            unit=" C",
            divisions=11,
            yellow=60,
            red=80,
            yellow_low=0,
            red_low=10,
            bg="lightgrey",
        )
        self.window3 = self.canvas.create_window(
            350, 680, anchor="nw", window=self.gauge_coreT
        )

        self.gauge_priT = tk_tools.Gauge(
            self.root,
            min_value=0,
            max_value=800,
            width=240,
            height=110,
            label="Primary T",
            unit=" C",
            divisions=11,
            yellow=60,
            red=80,
            yellow_low=0,
            red_low=10,
            bg="lightgrey",
        )
        self.window3 = self.canvas.create_window(
            600, 680, anchor="nw", window=self.gauge_priT
        )

        self.gauge_secT = tk_tools.Gauge(
            self.root,
            min_value=0,
            max_value=800,
            width=240,
            height=110,
            label="Secondary T",
            unit=" C",
            divisions=11,
            yellow=60,
            red=80,
            yellow_low=0,
            red_low=10,
            bg="lightgrey",
        )
        self.window3 = self.canvas.create_window(
            850, 680, anchor="nw", window=self.gauge_secT
        )

        self.gauge_epwr = tk_tools.Gauge(
            self.root,
            min_value=0,
            max_value=2000,
            width=240,
            height=110,
            label="Output PWR",
            unit=" MWe",
            divisions=11,
            yellow=60,
            red=80,
            yellow_low=0,
            red_low=10,
            bg="lightgrey",
        )
        self.window3 = self.canvas.create_window(
            850, 560, anchor="nw", window=self.gauge_epwr
        )

        #### LEDS

        ##### CIRCUIT SCHEMATIC
        self.root.img = self.img = PhotoImage(
            file=r"img/system2.gif"
        )  # to prevent the image garbage collected.
        self.reacpng = self.canvas.create_image(
            self.imgpx, self.imgpy, image=self.img, anchor="nw"
        )

        # control rod
        self.rod1 = self.canvas.create_rectangle(5, 100, 1, 1, fill="grey")
        self.canvas.move(self.rod1, self.imgpx + 84, self.imgpy + 228)

        ##### TESTO NEL CANVAS
        self.text_owner = self.canvas.create_text(1, 1, anchor="nw")
        self.text_pwr = self.canvas.create_text(
            self.imgpx + 30, self.imgpy - 15, anchor="nw"
        )
        self.text_pripwr = self.canvas.create_text(
            self.imgpx + 260, self.imgpy + 330, anchor="nw"
        )
        self.text_pripress = self.canvas.create_text(
            self.imgpx + 206, self.imgpy + 100, anchor="nw"
        )
        self.text_secpwr = self.canvas.create_text(
            self.imgpx + 800, self.imgpy + 225, anchor="nw"
        )
        self.text_coreTemp = self.canvas.create_text(
            self.imgpx + 60, self.imgpy + 290, anchor="nw"
        )
        self.text_steamfr = self.canvas.create_text(
            self.imgpx + 500, self.imgpy - 15, anchor="nw"
        )
        self.text_wastepwr = self.canvas.create_text(
            self.imgpx + 1210, self.imgpy + 350, anchor="nw"
        )
        self.text_electpwr = self.canvas.create_text(
            self.imgpx + 1210, self.imgpy + 0, anchor="nw"
        )
        self.text_loop = self.canvas.create_text(210, 560, anchor="nw")

    def update_gui(self):
        """
        Updates the graphical user interface (GUI) by changing the values of various
        canvas items to reflect the current state of the reactor.

        Parameters
        ----------
        None

        Returns
        -------
        None
        """
        self.clock.set_value("00000%i" % self.seconds)
        self.canvas.itemconfig(
            self.text_owner,
            fill="white",
            justify=CENTER,
            text="NUCLEAR POWER PLANT PWR - R.S. Pinna 2020",
        )
        self.canvas.itemconfig(
            self.text_pwr,
            fill="white",
            justify=CENTER,
            text="Rod position: %.0f %%\nCore power: %.0f MWt\nKeff: %.3f\nK target: %.3f\nBurnup: %.1f %%"
            % (
                self.vect,
                (self.pwr // 10) * 10,
                self.k,
                self.ktarget,
                100 * self.usedenergy / plant_specs.totenergy,
            ),
        )
        self.canvas.itemconfig(
            self.text_pripwr,
            fill="white",
            justify=CENTER,
            text="Primary cooling\n%i kg/s\n%.0f MWt\n%.f C"
            % (self.primarywfr, self.primarycooling, self.primaryTemp - phys_const.T0),
        )
        self.canvas.itemconfig(
            self.text_pripress,
            fill="white",
            justify=CENTER,
            text="%.0f\nbar" % self.primaryPress,
        )
        self.canvas.itemconfig(
            self.text_secpwr,
            fill="white",
            justify=CENTER,
            text="Secondary cooling\n%i kg/s\n%.0f MWt\n%.0f C"
            % (
                self.secondarywfr,
                self.secondarycooling,
                self.secondaryTemp - phys_const.T0,
            ),
        )
        self.canvas.itemconfig(
            self.text_coreTemp,
            fill="white",
            justify=CENTER,
            text="%.0f C" % (self.coreTemp - phys_const.T0),
        )
        self.canvas.itemconfig(
            self.text_steamfr,
            fill="white",
            justify=CENTER,
            text="Steam generator\n%.0f kg/s\n%.0f bar"
            % (self.steamfr, self.secondaryPress),
        )
        self.canvas.itemconfig(
            self.text_wastepwr,
            fill="white",
            justify=CENTER,
            text="Cooling tower\n%.0f MWt\n%.1f C"
            % (self.refrigeration, plant_specs.reservoirTemp - phys_const.T0),
        )
        self.canvas.itemconfig(
            self.text_electpwr,
            fill="white",
            justify=CENTER,
            text="Electrical power: %.0f MWe\nElectrical output: %.0f MWh\nEfficiency: %.3f %%\nAvg Efficiency: %.3f %%"
            % (self.epwr, self.el_energy / 3600, self.d_eta_el, self.eta_el),
        )
        self.gauge_pwr.set_value((self.pwr // 10) * 10)
        self.gauge_k.set_value(self.k + 0.002)
        self.gauge_coreT.set_value(self.coreTemp - phys_const.T0)
        self.gauge_priT.set_value(self.primaryTemp - phys_const.T0)
        self.gauge_secT.set_value(self.secondaryTemp - phys_const.T0)
        self.gauge_epwr.set_value(-self.epwr)
        self.canvas.itemconfig(
            self.text_loop,
            fill="black",
            justify=CENTER,
            text="COOLANT LINE\nPrimary   Secondary",
        )

    def auto_rod(self):
        """
        Toggle automatic power control on and off.

        When automatic power control is enabled, the reactor power will be
        adjusted to maintain a constant power output. The power output is set
        by the user using the slider labeled "Power setpoint".

        :return: None
        """
        self.autopwr = not self.autopwr
        button_autorod = Button(
            self.root,
            text="Auto: %s" % self.autopwr,
            command=self.auto_rod,
            anchor=NW,
        )
        # button_autorod.configure(width=10, background="gray", activebackground="blue")
        self.window2 = self.canvas.create_window(
            10, 700, anchor="nw", window=button_autorod
        )

    #### main iteration of the reactor
    def update(self):
        """
        Main iteration of the reactor.

        This function is called every `dt` seconds of simulation time, and is
        responsible for updating the state of the reactor.

        Parameters
        ----------
        None

        Returns
        -------
        None
        """

        self.seconds += plant_specs.dt
        self.Plant.Reaction(self)  # calculate the system status
        # Update GUI and log data less frequently to speed up the simulation
        if round(self.seconds, 3) % 1 == 0:
            self.update_gui()

        # Get all numerical attribute values
        
        values = [vars(self)[key] for key in self.main_variables]
        # Format values in scientific notation with 3 decimals
        formatted_data = [f"{value:.3e}" for value in values]
        self.datalog.append(formatted_data)

        # Call the update function again after x milliseconds
        self.canvas.after(1, self.update)

    def save_data(self):
        with open(self.csv_filename, mode="a", newline="") as file:
            writer = csv.writer(file)
            writer.writerows(self.datalog)
