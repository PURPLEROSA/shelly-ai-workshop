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
# ------------------------------------------------------------------ what the rig has to know about the build of the animal
import os
TRUNK = (((.0, -.055, 1.090), (.330, .315, .290)), ((.01, .045, 1.275), (.345, .325, .295)), ((.03, .110, 1.56), (.290, .250, .255)))          # rump, belly, chest
LEG_, ARM_ = (.215, .160, .104), (.150, .118, .084)                                     # radii: hip, knee, ankle and shoulder, elbow, wrist
J1, J2, NK_ = np.array([.01, -.02, 1.18]), np.array([.025, .06, 1.42]), np.array([.035, .135, 1.70]); SKB_ = (0, -.055, -.045)                 # joints of the back, the neck and the skull (the last in head space)
NU = unit(np.array([.017, .175, .275]))                                                 # along the neck
NECKC = ((.035, .135, 1.73), (.052, .300, 1.96), (.190, .118))
HEADP = (((0, -.02, .0), (.112, .140, .105)), ((0, .05, .0), (0, .26, -.03), .085, .050))                          # a rough head for the skin weights
QN = dict(w=(.21, .34), rigid=(.262, .300), sheet=.200, mask=(.375, .285), reach=.50, near=.42)                     # along the neck, in metres from its root: where the head takes over
EYR = (.55, .22); LID = (.0150, .0045, .0125, .0100); WINK = 1.                                    # the eyes' outward turn and slant; how far the lids travel, and the opening between them
EARC = (.094, -.058, .088, .066)
FAT = ((1.0, (.01, .16, 1.17), (.26, .22, .20)), (.8, (0, -.33, 1.05), (.25, .16, .18)), (.5, (.21, .10, .92), (.14, .16, .16)), (.5, (-.25, -.02, .92), (.14, .16, .16)), (.45, (.03, .26, 1.47), (.22, .14, .13)), (.3, (.40, .10, 1.60), (.12, .10, .10)), (.3, (-.35, .14, 1.66), (.12, .10, .10))); JIG = .30
STANCE, SQUAT, HAND = 1., 0., 0.                                                        # feet further apart, a shallower crouch (m), hands further out (m)
POVP = (.0, -.055, .200); FACEC = (38., 1.52, .13, 90., (-.01, .02, -.082)); EYT = 16.; CLAW = (.030, .024, .020)
if os.environ.get('WHO') == 'panda':
    import sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../panda/src')); from pose_panda import *
