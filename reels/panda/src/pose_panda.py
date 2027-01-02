"""How a giant panda is put together, on the rig of ../../polar-bear: a big round head sitting straight on the shoulders, a barrel of a belly, short thick limbs. Loaded by pose.py when WHO=panda. Metres, z up, facing +y, x to its right."""
from sdf import *
_u = lambda v: np.asarray(v, float) / np.linalg.norm(v)
HR, HL = np.array([.205, -.02, 1.010]), np.array([-.205, -.05, 1.020]); KR, KL = np.array([.245, .325, .715]), np.array([-.385, -.02, .735])
SR, ER, WR = np.array([.330, .145, 1.630]), np.array([.605, .080, 1.545]), np.array([.812, .265, 1.610]); _LU, _LF = np.linalg.norm(ER - SR), np.linalg.norm(WR - ER)
SL = np.array([-.300, .145, 1.645]); EL = SL + _LU * _u((-.985, -.03, -.17)); WL = EL + _LF * _u((-.72, .62, .28))
HC = np.array([.022, .290, 1.975]); HR_ = Rz(np.radians(5)) @ Ry(np.radians(4)) @ Rx(np.radians(-8)); HS = 1.84
EYR = (.46, .0); ER_ = .0196; EYE = np.array([.0610, .1150, -.0020])                      # eyes that look forward, a little larger than life
TRUNK = (((.0, -.065, 1.050), (.440, .415, .330)), ((.01, .085, 1.245), (.540, .525, .370)), ((.02, .085, 1.525), (.405, .345, .290)))
LEG_, ARM_ = (.245, .205, .126), (.185, .155, .116)
J1, J2, NK_ = np.array([.01, -.03, 1.17]), np.array([.02, .03, 1.42]), np.array([.022, .110, 1.640]); SKB_ = (0, -.045, -.080); NU = _u(HC - NK_)
NECKC = ((.022, .115, 1.66), (.024, .215, 1.85), (.280, .240)); HEADP = (((0, -.01, .01), (.172, .150, .140)), ((0, .05, -.02), (0, .18, -.04), .085, .060))
QN = dict(w=(.110, .215), rigid=(.175, .225), sheet=.130, mask=(.290, .190), reach=.50, near=.46)
LID = (.0215, .0065, .0165, .0138); WINK = 0.;                            # no full blink: white brow would slide over the black patch
EARC = (.122, -.028, .136, .096)
FAT = ((1., (.01, .32, 1.18), (.38, .32, .27)), (.55, (.30, .05, 1.22), (.18, .26, .22)), (.55, (-.30, .05, 1.22), (.18, .26, .22)), (.9, (0, -.38, 1.03), (.30, .18, .20)), (.5, (.24, .10, .90), (.15, .17, .16)), (.5, (-.28, -.02, .90), (.15, .17, .16)), (.5, (.02, .30, 1.50), (.26, .16, .14)), (.35, (.42, .10, 1.58), (.13, .11, .11)), (.35, (-.42, .13, 1.62), (.13, .11, .11))); JIG = .46
STANCE, SQUAT, HAND = 1.32, .045, .035; POVP = (.0, -.205, .225); FACEC = (25., 2.20, .17, 76., (.0, .02, .125)); EYT = 9.; CLAW = (.30, .24, .19)
