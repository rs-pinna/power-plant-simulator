import numpy as np
import src.constant as constant


def Increase_pwr(self):
    self.ktarget += 0.01
    self.autorod = False
    self.auto_rod()
    self.ktarget = np.clip(self.ktarget, 0.9, 1.1)


def Decrease_pwr(self):
    self.ktarget -= 0.01
    self.autorod = False
    self.auto_rod()
    self.ktarget = np.clip(self.ktarget, 0.9, 1.1)


def Increase_pwr_fine(self):
    self.ktarget += 0.001
    self.autorod = False
    self.auto_rod()
    # self.vect+=1
    self.ktarget = np.clip(self.ktarget, 0.9, 1.1)


def Decrease_pwr_fine(self):
    self.ktarget -= 0.001
    self.autorod = False
    self.auto_rod()
    self.ktarget = np.clip(self.ktarget, 0.9, 1.1)


def Control_pwr(self, b):
    self.vect += b
    self.vect = np.clip(self.vect, 0, 100)


def Autorod(self):
    if self.k > self.ktarget and self.autorod:
        Control_pwr(self, -0.1)
    if self.k < self.ktarget and self.autorod:
        Control_pwr(self, 0.1)


def Scram_(self):
    # self.canvas.move(self.rod1, 0, self.vect)
    self.vect = 0
    self.ktarget = 0.90
    self.autorod = False
    # self.auto_rod()
    self.prim_slider.set(self.maxprimarywfr)
    self.sec_slider.set(self.maxsecondarywfr)


def Reset_(self):
    self.canvas.move(self.rod1, 0, self.vect)
    constant.initial_state.__init__(self)
    self.update_data()
