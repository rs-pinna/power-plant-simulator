#!/usr/bin/python
# -*- coding: utf-8 -*-
print "########### ROBERTO SIMONE PINNA - NUCLEAR PWR REACTOR SIMULATOR ###########"

import time, sys
import numpy, random
import matplotlib.pyplot as plt

#### INPUT

simtime = 1*14*24*3600     # simulation time in  seconds (mm*dd*hh*ss)
max_pwr = 3.0e9         # WATT nominal thermal output   max:4e9
danger_pwr = 5e9        # WATT
auxiliary_flow_man = 1.0     # kg/s opening, raise secondary pressure and help cooling  max:100
steam_valve = 50.0      # % opening

#### PARAMETERS

# PHYSICAL CONSTANT
e_charge = 1.602e-19    # COULOMB
avogadro = 6.022e23     # N/MOL
mwh = 3.6e9             # Joule/mwh
UO2_heatC = 235.5       # SPECIFIC HEAT CAPACITY J/(KG K)
H20_heatC = 4.18e3      # SPECIFIC HEAT CAPACITY J/(KG K)
H20_boilC = 2.23e6      # vaporization HEAT J/KG
std_T = 20.0              # Celsius
std_P = 1.0e5             # Pascal

# FUEL
fuel_mass = 1000.0 # kg of UO2
U_frac = 0.333
O_frac = 0.666
molar_mass = 0.27003 # kg/mol
dns = 10.15     # g/cm3
enrich = 0.05   # enrichment U235
fission_energy = 200.7e6 # eV fission energy
n_mult = 2.065             # neutron multiplication factor
fps = 1.0e3      #fission per second
fps_old = fps
poison = 1.0e-9

U235_pop = (fuel_mass/molar_mass)*enrich*avogadro
U238_pop = (fuel_mass/molar_mass)*(1-enrich)*avogadro
U_energy = U235_pop*fission_energy*e_charge/mwh     # MWh
burnup = U_energy/24/fuel_mass
print "%.2E GWd/tons" %burnup
breed_ratio = burnup/100.0
Pu239_pop = U235_pop*breed_ratio
U235_pop1 = U235_pop
Pu239_pop1 = Pu239_pop
fissile_pop = U235_pop + Pu239_pop
total_energy = fissile_pop*fission_energy*e_charge    # J
print "Fuel energy: %.2E MWh" %(total_energy/mwh)

# CONTROLS
control_rod = 0.9
max_pwr1 = max_pwr
eff = 0.1
primary_mass = 1000.0e3          # kg   primary coolant
secondary_mass = 100.0e3     # kg   secondary coolant
primary_T = std_T           # water temp C
max_primary_T = 300.0
primary_P = std_P           # Pa water pressure Pascal
max_primary_P = 200.0e5   # Pa steam pressure Pascal
secondary_T = std_T         # water temp C
max_secondary_T = 110.0
secondary_P = std_P         # water press Pa
max_secondary_P = 35.0e5    # water press Pa
exch_capacity = 17.0e6      # heat exchanger max capacity W/K
steam_flow = 0.0
output_energy = 1.0         # Joule
generated_heat = 1.0        # Joule

# DATASET
sampling = 3600.0		# s
data_power = [0,0,0]
data_T = [0,0,0]
data_P = [0,0,0]
temp_power = [0.5,0,0]
temp_T = [0.5,0,0]
temp_P = [0.5,0,0]
data_power = numpy.vstack((data_power,temp_power))
data_T = numpy.vstack((data_T,temp_T)) 
data_P = numpy.vstack((data_P,temp_P)) 

# PLOTS
plt.ion()
fig = plt.figure(1)
ax = fig.add_subplot(311)
plt.subplot(311)
axes = plt.gca()
axes.set_xlim(0, 60.0)
axes.set_xlabel("Time (min)")
axes.set_ylim(0, max_pwr*1.2e-6)
axes.set_ylabel("Power (MW)")
line1, = ax.plot(data_power[:,0], data_power[:,1], '-') # Returns a tuple of line objects, thus the comma
line2, = ax.plot(data_power[:,0], data_power[:,2], '-') # Returns a tuple of line objects, thus the comma

plt.subplot(312)
ax2 = fig.add_subplot(312)
axes = plt.gca()
axes.set_xlim(0, 60.0)
axes.set_xlabel("Time (min)")
axes.set_ylim(0, 350)
axes.set_ylabel("Pressure (bar)")
line12, = ax2.plot(data_P[:,0], data_P[:,1], '-') # Returns a tuple of line objects, thus the comma
line22, = ax2.plot(data_P[:,0], data_P[:,2], '-') # Returns a tuple of line objects, thus the comma

plt.subplot(313)
ax3 = fig.add_subplot(313)
axes = plt.gca()
axes.set_xlim(0, 60.0)
axes.set_xlabel("Time (min)")
axes.set_ylim(0, 600)
axes.set_ylabel("Temp (C)")
line13, = ax3.plot(data_T[:,0], data_T[:,1], '-') # Returns a tuple of line objects, thus the comma
line23, = ax3.plot(data_T[:,0], data_T[:,2], '-') # Returns a tuple of line objects, thus the comma

fig.show()

##### MAIN
t1 = 0.0

for t in range(1,simtime+1):
    U235_pop1 = U235_pop1 - (1-breed_ratio)*fps_old     # U235 left
    Pu239_pop1 = Pu239_pop1 - breed_ratio*fps_old       # Pu left
    fissile_pop1 = U235_pop1+Pu239_pop1				# Fissile pop left
    fission_energy = random.gauss(200.7e6,5e6)
    n_mult = random.gauss(2.065,0.01)
    fps = numpy.abs((fissile_pop1/fissile_pop)*fps_old*n_mult*eff+(1-fissile_pop1/fissile_pop)*1e17*poison)     #activity
    k = fps/fps_old
    power = fission_energy*e_charge*fps     # Watt
    fps_old = fps
    poison = ((power/max_pwr)**0.2)*(1-fissile_pop1/fissile_pop)*random.gauss(0.30,0.03)
    
    # Automatic control routines
    if k < 0.999 or k > 1.001:		# limits the instability of the reactor
        control_rod = control_rod+(k-1)
    else:
        control_rod = control_rod+numpy.tanh(power-1.3*max_pwr)/100.0#+0.5*numpy.exp(-(t-t1)**1)
        #control_rod = numpy.abs(control_rod*(k+0.1*((power*0.7/max_pwr)**0.5-1)))+numpy.exp(-(t-t1)**0.1)
    if control_rod > 1:
        control_rod = 1
    if control_rod < 0.01:
        control_rod = 0.01

    auxiliary_flow = auxiliary_flow_man + secondary_mass*numpy.exp(-(t-t1)**0.3)
    max_pwr=max_pwr1*(1 - 0.9*numpy.exp(-(t-t1)**0.0001))

    eff = (1-0.9*control_rod)*(1-0.6*poison)
    U235_left = U235_pop1/avogadro*0.235
    U235_used = (U235_pop-U235_pop1)/avogadro*0.235
    Pu239_left = (Pu239_pop1)/avogadro*0.239
    Pu239_used = (Pu239_pop-Pu239_pop1)/avogadro*0.239

    # COOLING
    primary_T = primary_T+power/(fuel_mass*UO2_heatC+primary_mass*H20_heatC)

    heat_exch = exch_capacity*(primary_T-secondary_T)*numpy.exp(-100/(primary_T-secondary_T+1)**2)
    if secondary_T >= 99 and power > 1e6:
        steam_flow = steam_valve*secondary_mass*(numpy.arctan(secondary_T-99)/1.57)*(random.gauss(1,0.01)/3e3)    # kg/s
    else:
        steam_flow = 0.0     # kg/s

    secondary_flow = auxiliary_flow + steam_flow
    heat_loss = -(secondary_flow*H20_heatC)*(numpy.abs(secondary_T)-std_T)-H20_boilC*steam_flow
    secondary_T = secondary_T+(heat_exch+heat_loss)/(secondary_mass*H20_heatC)
    if secondary_T < std_T:
	    secondary_T = std_T
    
    primary_T = primary_T - heat_exch/(fuel_mass*UO2_heatC+primary_mass*H20_heatC)
    primary_P = (0.71*primary_T-13)*1e5

    secondary_P = numpy.abs((0.71*secondary_T-45)*1e5)+auxiliary_flow_man*1e4
    if secondary_P < std_P:
	    secondary_P = std_P	

    generated_heat = generated_heat+power           # J
    output_power = steam_flow*secondary_P*0.333     # Watt
    output_energy = output_energy+output_power      # J
    
    if(not t % sampling):           # ESEGUE OGNI VOLTA CHE T e' DIVISIBILE PER ...
	 temp_power = [t/sampling,power/1e6,output_power/1e6]	
	 data_power = numpy.vstack((data_power,temp_power))
	 temp_P = [t/sampling,primary_P/1e5,secondary_P/1e5]	
	 data_P = numpy.vstack((data_P,temp_P)) 
         temp_T = [t/sampling,primary_T,secondary_T]	
	 data_T = numpy.vstack((data_T,temp_T)) 
	
	 plt.subplot(311)
         axes = plt.gca()
         axes.set_xlim(t/sampling-30, t/sampling+30.0)
         line1.set_xdata(data_power[:,0])
         line2.set_xdata(data_power[:,0])
         line1.set_ydata(data_power[:,1])
         line2.set_ydata(data_power[:,2])
         plt.draw()
         plt.pause(1e-17)
         time.sleep(1e-17)

	 plt.subplot(312)
         axes = plt.gca()
         axes.set_xlim(t/sampling-30, t/sampling+30.0)
         line12.set_xdata(data_P[:,0])
         line22.set_xdata(data_P[:,0])
         line12.set_ydata(data_P[:,1])
         line22.set_ydata(data_P[:,2])
         plt.draw()
         plt.pause(1e-17)
         time.sleep(1e-17)

	 plt.subplot(313)
         axes = plt.gca()
         axes.set_xlim(t/sampling-30, t/sampling+30.0)
         line13.set_xdata(data_T[:,0])
         line23.set_xdata(data_T[:,0])
         line13.set_ydata(data_T[:,1])
         line23.set_ydata(data_T[:,2])
         plt.draw()
         plt.pause(1e-17)
         time.sleep(1e-17)

	 print "%.6fMWth %.1fC %.1fC %.1fbar %.1fbar %.1fkg/s %.1f %.1f" %(power/1e6,primary_T,secondary_T,primary_P/1e5,secondary_P/1e5,steam_flow, control_rod, fissile_pop1/fissile_pop*100)
        
    # SAFETY ROUTINES
    if power > 0.9*max_pwr and output_power > 0.3*max_pwr and output_power < 0.34*max_pwr:
        steam_valve = steam_valve*0.9999

    if power > 0.9*danger_pwr or primary_T > 1.1*max_primary_T or primary_P > 1.1*max_primary_P:
        print "REACTOR NEAR CRITICAL!"
	t1 = t-60

    if power > danger_pwr or primary_T > 1.2*max_primary_T or primary_P > 1.2*max_primary_P:
        print "DANGER: REACTOR LIMITS EXCEEDED. SCRAM! SCRAM! SCRAM!"
	print "%.1fMWth %.1fC %.1fbar %.1fkg/s" %(power/1e6,primary_T,primary_P/1e5,steam_flow)
        control_rod = 0.8
        t1 = t

    if secondary_P > 1.1*max_secondary_P or secondary_T > 1.1*max_secondary_T or steam_flow > 0.15*secondary_mass or secondary_T > primary_T:
        print "COOLANT NEAR CRITICAL!"        	
	control_rod = 0.5	
	if steam_valve <= 99:
            steam_valve = steam_valve*1.01

    if secondary_P > 1.2*max_secondary_P or secondary_T > 1.2*max_secondary_T or steam_flow > 0.3*secondary_mass or secondary_T > primary_T:
        print "DANGER: COOLING LIMITS EXCEEDED. SCRAM! SCRAM! SCRAM!"
	print "%.1fC %.1fC %.1fbar %.1fkg/s" %(primary_T,secondary_T,secondary_P/1e5,steam_flow)
        control_rod = 0.8
	#max_pwr=max_pwr*0.99
        if steam_valve <= 99:
            steam_valve = steam_valve*1.05
        t1 = t

    if primary_T > 3*max_primary_T or primary_P > 3*max_primary_P:
        print "++++++ MELTDOWN ++++++"
        break

# add this if you don't want the window to disappear at the end
plt.show()



"""
	print str(t/sampling) + "h  " + "%.2fMWth  " %(power/1e6) + "%.3fkgU235|" %U235_used + "%.3fkgPu  " %Pu239_used + "%.1frod|%.3fk  " %(control_rod,k) + "%.2fC|" %primary_T + "%.2fbar  " %(primary_P/1e5) + "%.2fC|" %secondary_T + "%.2fbar  " %(secondary_P/1e5) + "%.2fMWe  " %(output_power/1e6) + "%.2EMWh|%.1f%%   " %(output_energy/mwh,output_energy/generated_heat*100) + "%.1f%%poison" % (poison*100) + "   %.2faux|%.2fvalve" % (auxiliary_flow,steam_valve)
"""
