import numpy as np
import src.constant as constant


def Change_k(self, delta: float):
    self.ktarget += delta
    self.autorod = True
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
    print("SCRAM! SCRAM! SCRAM!")
    self.vect = 0
    self.ktarget = 0.90
    self.autorod = False
    self.prim_slider.set(self.maxprimarywfr)
    self.sec_slider.set(self.maxsecondarywfr)


def Reset_(self):
    print("RESET!")
    self.canvas.move(self.rod1, 0, self.vect)
    constant.initial_state.__init__(self)
    self.update_data()
