"""The pose the bear is modelled and groomed in: joints in metres, z up, facing +y, x to its right. Shared by the modeller and the rig."""
from sdf import *
# ------------------------------------------------------------------ pose: a long glide on the right leg, arms out for balance
SK = 1.32                                                                              # skate scale, for a bear's foot
FOOT = {'R': (np.array([.13, .13, 0.]), Rz(np.radians(-3))), 'L': (np.array([-.50, -.40, .125]), Rz(np.radians(33)) @ Rx(np.radians(-17)) @ Ry(np.radians(9)))}
def top(s): o, M = FOOT[s]; return o + M @ np.array([0, -.012, .330]) * SK                # the mouth of the boot
AR, KR, HR = top('R'), np.array([.225, .330, .715]), np.array([.185, -.02, 1.015]); AL, KL, HL = top('L'), np.array([-.365, -.03, .735]), np.array([-.185, -.05, 1.025])
SR, ER, WR = np.array([.250, .16, 1.700]), np.array([.545, .09, 1.600]), np.array([.775, .28, 1.690]); SL, EL, WL = np.array([-.190, .16, 1.720]), np.array([-.495, .16, 1.690]), np.array([-.700, .35, 1.850])
HC = np.array([.055, .425, 2.040]); HR_ = Rz(np.radians(9)) @ Ry(np.radians(7)) @ Rx(np.radians(-29)); HS = 1.16                    # head: place, turn and tilt, size
def toH(P): return ((P - F(HC)) @ F(HR_)) / HS                                         # world -> head space (y out of the nose)
def fromH(p): return np.asarray(p) * HS @ HR_.T + HC
EYE = np.array([.0500, .1210, .0375]); ER_ = .0142                                      # right eye in head space, radius of the ball
