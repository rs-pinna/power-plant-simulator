# -*- coding: utf-8 -*-
"""
Program to simulate nuclear reactor with a GUI
Roberto S. Pinna 2020
"""

from tkinter import Tk, Canvas, Button, Scale, PhotoImage, NW, CENTER
import tk_tools
import numpy as np
import src.constant as constant

class reactor(object):
    def __init__(self):
        self.phcost = constant.phys_const()       # inizializzo la classe di costanti fisiche
        self.plantcost = constant.plant_specs()       # inizializzo la classe plant specific
        self.init_state = constant.initial_state()   # inizializzo la classe di stato iniziale
        
        #### variables
        #### STATIC  to-do:eliminare
        self.dt = self.plantcost.dt       # granularity in seconds
        self.coolantmass = self.plantcost.coolantmass  #kg
        self.maxprimarywfr = self.plantcost.maxprimarywfr   # max water flow rate, kg/s
        self.maxsecondarywfr = self.plantcost.maxsecondarywfr   #max water flow rate, kg/s
        self.reservoirMass = self.plantcost.reservoirMass
        self.maxsteamfr = self.plantcost.maxsteamfr       # max steam flow rate kg/s
        self.coremass = self.plantcost.coremass   # core mass solid+water [kg]
        self.totenergy=self.plantcost.totenergy   # total fuel energy MWh
        self.maxpwr = self.plantcost.maxpwr      # MWt
        
        ## DYNAMIC   todo: rifattorizzare
        self.init_variables__()                     #### SIMULATION RESET
        
        #### GUI
        self.init_gui__()

    def init_gui__(self):
        #### CANVAS
        self.root = Tk()  
        self.autorod=True
        self.imgpx = 5
        self.imgpy = 50      
        self.root.title = "Reactor"
        self.root.resizable(0,0)
        self.root.wm_attributes("-topmost", 1)
        self.canvas = Canvas(self.root, width=1400, height=800, bd=0, highlightthickness=0, bg='#5F9EA0')
        self.canvas.pack()        
        #### CLOCK
        self.clock = tk_tools.SevenSegmentDigits(self.root, digits=6, height=40, digit_color='red', background='black')
        self.window0 = self.canvas.create_window(20, 570, anchor='nw', window=self.clock)
        self.clock.set_value('000000')
        
        #### BUTTONS
        # increase rod pos button
        button_rodinc = Button(self.root, text = "Pwr +1%", command=self.increase_pwr, anchor = NW)
        button_rodinc.configure(width = 10, activebackground = "blue")
        self.window1 = self.canvas.create_window(10, 640, anchor='nw', window=button_rodinc)
        
        # decrease rod pos button
        button_roddec = Button(self.root, text = "Pwr -1%", command=self.decrease_pwr, anchor = NW)
        button_roddec.configure(width = 10, background='red', activebackground = "blue")
        self.window1 = self.canvas.create_window(10, 670, anchor='nw', window=button_roddec)
        
        # increase rod pos button fine
        button_rodincf = Button(self.root, text = "Pwr +0.1%", command=self.increase_pwr_fine, anchor = NW)
        button_rodinc.configure(width = 10, activebackground = "blue")
        self.window1 = self.canvas.create_window(110, 640, anchor='nw', window=button_rodincf)
        
        # decrease rod pos button fine
        button_roddecf = Button(self.root, text = "Pwr -0.1%", command=self.decrease_pwr_fine, anchor = NW)
        button_roddec.configure(width = 10, background='red', activebackground = "blue")
        self.window1 = self.canvas.create_window(110, 670, anchor='nw', window=button_roddecf)
        
                
        # auto pilot rod
        button_autorod = Button(self.root, text = "Auto rod: %s" %self.autorod, command=self.auto_rod, anchor = NW)
        button_autorod.configure(width = 10, background='gray', activebackground = "blue")
        self.window1 = self.canvas.create_window(10, 700, anchor='nw', window=button_autorod)
        
        # scram button
        button_scram = Button(self.root, text = "SCRAM", command=self.scram_, anchor = NW)
        button_scram.configure(width = 10, background='gray', activebackground = "blue")
        self.window1 = self.canvas.create_window(10, 750, anchor='nw', window=button_scram)
        
        # reset button
        button_quit = Button(self.root, text = "Reset", command=self.reset_, anchor = NW)
        button_quit.configure(width = 10, background='gray', activebackground = "blue")
        self.window1 = self.canvas.create_window(110, 750, anchor='nw', window=button_quit)
        
        ##### SLIDERS
        #Primary slider
        self.prim_slider = Scale(self.root, from_=self.maxprimarywfr, to=0)
        self.prim_slider.set(0)
        self.window2 = self.canvas.create_window(210, 600, anchor='nw', window=self.prim_slider)
        
        #Primary slider
        self.sec_slider = Scale(self.root, from_=self.maxsecondarywfr, to=0)
        self.sec_slider.set(0)
        self.window2 = self.canvas.create_window(270, 600, anchor='nw', window=self.sec_slider)
        
        #### GAUGES
        self.backgr_low = self.canvas.create_rectangle(1905, 450, 0, 0, fill='grey')
        self.canvas.move(self.backgr_low, 0, 550)
        
        self.gauge_pwr = tk_tools.Gauge(self.root, min_value=0.0, max_value=self.maxpwr*1.5 , width=240, height=110,  
        label='Reactor PWR', unit=' MWt', divisions=11, yellow=60, red=80, yellow_low=0, red_low=10, bg='lightgrey')
        self.window3 = self.canvas.create_window(350, 560, anchor='nw', window=self.gauge_pwr)
        
        self.gauge_k = tk_tools.Gauge(self.root, min_value=0.900, max_value=1.1 , width=240, height=110,  
        label='Reactivity', unit='', divisions=11, yellow=60, red=80, yellow_low=40, red_low=20, bg='lightgrey')
        self.window3 = self.canvas.create_window(350, 680, anchor='nw', window=self.gauge_k)
        
        self.gauge_coreT = tk_tools.Gauge(self.root, min_value=0, max_value=800 , width=240, height=110,  
        label='Core T', unit=' C', divisions=11, yellow=60, red=80, yellow_low=0, red_low=10, bg='lightgrey')
        self.window3 = self.canvas.create_window(600, 560, anchor='nw', window=self.gauge_coreT)
        
        #### LEDS
        
        
        ##### CIRCUIT SCHEMATIC
        self.root.img = self.img = PhotoImage(file=r"img/system2.gif") # to prevent the image garbage collected.
        self.reacpng = self.canvas.create_image(self.imgpx, self.imgpy, image=self.img, anchor='nw')
        
        # control rod
        self.rod1 = self.canvas.create_rectangle(5, 100, 1, 1, fill='grey')
        self.canvas.move(self.rod1, self.imgpx+84, self.imgpy+228)
        
        
        ##### TESTO NEL CANVAS
        self.text_owner = self.canvas.create_text(1, 1, anchor='nw')
        self.text_pwr = self.canvas.create_text(self.imgpx+30, self.imgpy-15, anchor='nw')
        self.text_pripwr = self.canvas.create_text(self.imgpx+260, self.imgpy+330, anchor='nw')
        self.text_pripress = self.canvas.create_text(self.imgpx+206, self.imgpy+100, anchor='nw')
        self.text_secpwr = self.canvas.create_text(self.imgpx+800, self.imgpy+225, anchor='nw')
        self.text_coreTemp = self.canvas.create_text(self.imgpx+60,  self.imgpy+290,  anchor='nw')
        self.text_steamfr = self.canvas.create_text(self.imgpx+500, self.imgpy-15, anchor='nw')
        self.text_wastepwr = self.canvas.create_text(self.imgpx+1210, self.imgpy+350, anchor='nw')
        self.text_electpwr = self.canvas.create_text(self.imgpx+1210, self.imgpy+0, anchor='nw')
        self.text_loop = self.canvas.create_text(210, 560, anchor='nw')    
             
    def init_variables__(self):
        # variables
        self.seconds = 0    # timestamp [s]
        self.vect = 0 # %
        self.privect = 1 # primary coolant vector [%]
        self.secvect = 1 # secondary coolant vector [%]
        self.pwr = 1    # core thermal power [MWt]
        self.k = 0      # reaction criticality coeff
        self.ktarget = 0.99
        self.coreTemp = self.init_state.coreTemp # kelvin
        self.epwr = 0    # electrical power output [MWe]
        self.usedenergy = 1
        self.primaryTemp = self.init_state.primaryTemp # kelvin
        self.primaryPress = 1   # bar
        self.secondaryPress = 1   # bar
        self.secondaryTemp = 293.15 # kelvin
        self.primarywfr = 1   # max water flow rate, kg/s
        self.secondarywfr = 1   #max water flow rate, kg/s
        self.steamfr = 0        # steam flow rate kg/s    
        self.reservoirTemp = 293.15
        self.energy = 0
        #self.autorod=False  
        
    def increase_pwr(self):
        self.ktarget += 0.01
        self.autorod = False
        self.auto_rod()
        #self.vect+=1
        if self.ktarget <= 1.4:
            None#self.canvas.move(self.rod1, 0, -1)
        else:
            self.ktarget=1.4
        
    def decrease_pwr(self):
        self.ktarget -= 0.01
        self.autorod = False
        self.auto_rod()
        #self.vect-=1
        if self.ktarget >= 0.95:
            None#self.canvas.move(self.rod1, 0, 1)
        else:
            self.ktarget = 0.94
            
    def increase_pwr_fine(self):
        self.ktarget += 0.001
        self.autorod = False
        self.auto_rod()
        #self.vect+=1
        if self.ktarget <= 1.2:
            None#self.canvas.move(self.rod1, 0, -1)
        else:
            self.ktarget=1.2
        
    def decrease_pwr_fine(self):
        self.ktarget -= 0.001
        self.autorod = False
        self.auto_rod()
        #self.vect-=1
        if self.ktarget >= 0.9:
            None#self.canvas.move(self.rod1, 0, 1)
        else:
            self.ktarget = 0.9
        
    def control_pwr(self,b):
        self.vect+=b
        if self.vect >= 0:
            None#self.canvas.move(self.rod1, 0, -b)
        else:
            self.vect=0
            
        if self.vect <= 100:
            None#self.canvas.move(self.rod1, 0, -a)
        else:
            self.vect=100
            
        
    def update_data(self):
        self.clock.set_value('00000%i' %self.seconds )
        self.canvas.itemconfig(self.text_owner, fill='white', justify=CENTER, text='NUCLEAR POWER PLANT PWR - R.S. Pinna 2020')
        self.canvas.itemconfig(self.text_pwr, fill='white', justify=CENTER, text='Rod position: %.0f %%\nCore power: %.0f MWt\nKeff: %.3f\nK target: %.3f\nBurnup: %.1f %%' %(self.vect, (self.pwr//10)*10, self.k, self.ktarget, 100*self.usedenergy/self.totenergy ) )
        self.canvas.itemconfig(self.text_pripwr, fill='white', justify=CENTER, text='Primary cooling\n%i kg/s\n%.0f MWt\n%.f C' %(self.primarywfr, self.primarycooling, self.primaryTemp-273.15) )
        self.canvas.itemconfig(self.text_pripress, fill='white', justify=CENTER, text='%.0f\nbar' %self.primaryPress)
        self.canvas.itemconfig(self.text_secpwr, fill='white', justify=CENTER, text='Secondary cooling\n%i kg/s\n%.0f MWt\n%.0f C' %(self.secondarywfr, self.secondarycooling, self.secondaryTemp-273.15 ))
        self.canvas.itemconfig(self.text_coreTemp, fill='white', justify=CENTER, text='%.0f C' %(self.coreTemp-273.15) )
        self.canvas.itemconfig(self.text_steamfr, fill='white', justify=CENTER, text='Steam generator\n%.0f kg/s\n%.0f bar' %(self.steamfr, self.secondaryPress) )
        self.canvas.itemconfig(self.text_wastepwr, fill='white', justify=CENTER, text='Cooling tower\n%.0f MWt\n%.1f C' %(self.refrigeration, self.reservoirTemp-273.15) )
        self.canvas.itemconfig(self.text_electpwr, fill='white', justify=CENTER, text='Electrical power: %.0f MWe\nElectrical output: %.1f MWh\nEfficiency: %.1f %%' %(self.epwr,self.energy/3600,100*self.energy/self.usedenergy) )
        self.gauge_pwr.set_value((self.pwr//10)*10)
        self.gauge_k.set_value(self.k+0.002)
        self.gauge_coreT.set_value(self.coreTemp-273.15)
        self.canvas.itemconfig(self.text_loop, fill='black', justify=CENTER, text='COOLANT LINE\nPrimary   Secondary')
        
    def reaction(self):
        self.burnup = self.usedenergy/self.totenergy
        self.poison = np.amax( [0,self.burnup*(0.1 - 0.1*self.pwr/self.maxpwr)] )
        self.k = (0.96+self.vect/100.)*(1.05-0.05*self.coreTemp/900.)*(1-0.5*self.burnup)*(1 - self.poison)
        self.k = np.amax([0,self.k])
        self.pwr = 0.004 + (self.pwr - 0.05*self.maxpwr*self.burnup) * np.exp( 0.98*( self.k-1 ) ) + 0.05*self.maxpwr*self.burnup # core power MW
        self.usedenergy += self.pwr*self.dt
        self.primarywfr = self.prim_slider.get()    # primary cooling kg/s
        self.secondarywfr = self.sec_slider.get()      # secondary cooling kg/s
        
        self.primarycooling = 4186e-6*self.primarywfr*(self.primaryTemp-self.coreTemp)  # primary loop cooling power MW
        self.secondarycooling = 4186e-6*self.secondarywfr*(self.secondaryTemp-self.primaryTemp)  # primary loop cooling power MW
        self.refrigeration = 4186e-6*self.secondarywfr*(self.reservoirTemp - self.secondaryTemp)
        
        self.coreTemp = self.coreTemp + (self.pwr * self.dt + self.primarycooling * self.dt)/(502e-6*self.coremass)
        
        self.primaryTemp = self.primaryTemp + (-self.primarycooling*self.dt + self.secondarycooling*self.dt )/(4186e-6*self.coolantmass) 
        self.primaryPress = 0#np.amin([ 1e6, np.exp( (self.primaryTemp/273)**2)-3])
        
        self.secondaryTemp = self.secondaryTemp + (-self.secondarycooling*self.dt - self.dt*self.steamfr*2.272 + self.dt*self.refrigeration)/(4186e-6*self.coolantmass) 
        self.secondaryPress = 0#np.amin([ 1e6, 50*np.exp( (self.steamfr/1500)**2)-50] )
        
        self.reservoirTemp = self.reservoirTemp + (-self.refrigeration*self.dt )/(4186e-6*self.reservoirMass) + 0.001*(1-self.reservoirTemp/274.15)
        
        if self.coreTemp < 273.15:
            self.coreTemp = 273.15

            
        if self.primaryTemp < 273.15:
            self.primaryTemp = 273.15
        
        #### Safety system
        if (self.primaryTemp > 873 or self.coreTemp > 1173):
            self.scram_()
        ####
            
        if self.secondaryTemp < 273.15:
            self.secondaryTemp = 273.15
        if self.secondaryTemp > 453.15:
            self.steamfr = (self.secondaryTemp - 453.15)*(4186e-6*self.coolantmass)/(2.272)/self.dt   # kg/s
        else:
            self.steamfr = 0
        
        #Calcolo potenza elettrica (efficienza di conversione energia del vapore = 1)
        self.epwr = self.steamfr*2.272
        self.energy += self.epwr*self.dt

        
        # automatic rod control
        if self.k > self.ktarget and self.autorod :
            self.control_pwr(-1)
        if self.k < self.ktarget and self.autorod:
            self.control_pwr(1)
    
    def auto_rod(self):
        self.autorod = not self.autorod
        button_autorod = Button(self.root, text = "Auto rod: %s" %self.autorod, command=self.auto_rod, anchor = NW)
        button_autorod.configure(width = 10, background='gray', activebackground = "blue")
        self.window2 = self.canvas.create_window(10, 700, anchor='nw', window=button_autorod)
        
    def scram_(self):
        self.canvas.move(self.rod1, 0, self.vect)
        self.ktarget = 0.95
        self.autorod = False
        self.auto_rod()
        self.prim_slider.set(self.maxprimarywfr )
        self.sec_slider.set(self.maxsecondarywfr)
    
        
    def reset_(self):
        self.canvas.move(self.rod1, 0, self.vect)
        self.init_variables__()
        self.update_data()
        
    def update(self):
        self.seconds += self.dt
        self.reaction()
        self.update_data()
        self.canvas.after(int( self.dt*1000 ), self.update)
