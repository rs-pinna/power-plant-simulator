# -*- coding: utf-8 -*-

from tkinter import Tk, Canvas
import power_plant_sim as pwr

"""
root = Tk()
root.title = "Reactor"
root.resizable(0,0)
root.wm_attributes("-topmost", 1)


bg='#5F9EA0'
canvas = Canvas(root, width=1400, height=800, bd=0, highlightthickness=0, bg=bg)
canvas.pack()
"""

if __name__ == "__main__":
    reactor = pwr.reactor()
    reactor.update()
    reactor.root.mainloop()