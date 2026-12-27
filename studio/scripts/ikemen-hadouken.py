"""Gives Dalva three of Ryu's moves in IKEMEN GO. Runs locally, no GPU.

Hadouken: down, forward + punch. Giant ball (Shinku Hadoken, 1 bar): forward, down, down-forward + punch.
Beam (Ryukoku Hadoken, 3 bars): down, down + punch. Ryu's own motions work too: the Hadouken's twice + punch
for the giant ball, + two punches for the beam.

Usage: python studio/scripts/ikemen-hadouken.py <clean Dalva folder> <ryu folder> <Dalva folder to write>
The clean folder is Dalva without the moves (what ikemen-build.py makes) and is only read. The code is a
copy of Dalva's Venom Strike under new numbers, with Ryu's timing, speeds, ball, burst and sounds:
1600 throw, 1605 ball, 1606 hit pause, 1607 burst, 1615 ball sent back; sounds 1600,0 voice, 1 throw, 2 hit.
The supers start as her own do (pause, cancels, damage rules) and then follow Ryu's code: 3400 throw, 3405 ball,
3406 burst; 3450 beam pose, 3451 tired, 3455 beam, 3456 beam fading.
The throw, the beam pose and being out of breath are her own drawings, cut from the sheets in PICKS.
"""
import json
import re
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ikemen_sff  # noqa: E402
from importlib import import_module  # noqa: E402

BALL = "80,-67"
BEAM_DAMAGE = 29  # Ryu's is 40; 13 hits of 29 match her own three-bar super (378)
GROUPS = {1000: 1600, 1005: 1605, 1006: 1607, 3000: 3400, 3005: 3405, 3006: 3406, 7106: 3407,
          3055: 3455, 3047: 3457, 170: 3451}  # Ryu's drawings -> their numbers in Dalva
SOUNDS = {(1600, 0): (4, 0), (1600, 1): (6, 0), (1600, 2): (2, 7),
          (3400, 0): (4, 7), (3400, 1): (4, 8), (3400, 2): (2, 12),
          (3450, 0): (15, 18), (3450, 1): (13, 6), (3450, 2): (6, 1), (3450, 3): (2, 11), (3450, 4): (5000, 5)}
LF = Path(__file__).resolve().parents[2] / "studio/outputs/last-fare"
# the picked try of each sheet (characters/nina/ikemen/picks-3.txt) and the frames taken from it; the throw has the
# finished hands (hadouken-hands.py)
SET = LF / "last-fare-ikemen-set-3/half"
PICKS = {"135-throw-wind-up": (SET / "135-throw-wind-up", 2, [(1600, 0)]),
         "139-charge": (SET / "139-charge", 3, [(1600, 1), (1600, 2), (1600, 4), (1600, 5)]),
         "136-throw-push": (LF / "hadouken-hands/sheet-done.png", 0, [(1600, 6), (1600, 7), (1600, 8)]),
         "137-throw-return-charge": (SET / "137-throw-return-charge", 1, [(1600, 10), (1600, 11), (1600, 12)]),
         "138-out-of-breath": (SET / "138-out-of-breath", 1, [(3451, 0), (3451, 1), (3451, 2), (3451, 4)])}
SAME = {(1600, 9): (1600, 8), (3400, 0): (1600, 4), (3400, 1): (1600, 4), (3451, 3): (3451, 2), (3451, 5): (3451, 4)}
# King's list of motions names "down, down" as 90012602 but has no code for it. This is it, in the style of his others:
# down, then no direction, then down again within 20 ticks; punch may follow up to 12 ticks later
P = "Helper(90000005), command"
FLIP = "NumExplod(92828282) || NumExplod(92468246)"  # some attacks turn up and down around
IDLE = " && ".join(f'{P} != "hold{d}"' for d in ("down", "up", "fwd", "back"))


def press(name, needs, n, ticks):
    return (f"[State -1, {name}]\ntype = Explod\n{needs}triggerAll = NumHelper(90000005) && !IsHelper && !AILevel\n"
            f'trigger1 = !NumExplod(92828282) && !NumExplod(92468246)\ntrigger1 = {P} = "down"\ntrigger2 = {FLIP}\ntrigger2 = {P} = "up"\n'
            f"anim = 1\nID = {n}\nremoveTime = {ticks}\npauseMoveTime = {ticks}\nsuperMoveTime = {ticks}\nignoreHitPause = 1\n\n")


DOWN_DOWN = (";====================================<DOWN, DOWN>==========================================\n"
             + press("D, D: 2nd Down", "triggerAll = NumExplod(90012601) && NumExplod(90012603)\n", 90012602, 12)
             + press("D, D: 1st Down", "", 90012601, 20)
             + "[State -1, D, D: Neutral]\ntype = Explod\ntriggerAll = NumHelper(90000005) && !IsHelper && !AILevel\n"
               f"trigger1 = NumExplod(90012601) && !NumExplod(90012603)\ntrigger1 = {IDLE}\nanim = 1\nID = 90012603\nremoveTime = 15\n"
               "pauseMoveTime = 15\nsuperMoveTime = 15\nignoreHitPause = 1\n\n")
MOVELIST = """<#f0f000>THROWS</>

Hold Rush	[_B/_F]_+^2P
Hook Buster	[_B/_F]_+^2K

<#f0f000>UNIQUE ATTACKS</>

Sliding Kick	_DF_+^C

<#f0f000>SPECIAL MOVES</>

Hadouken	_D_DF_F^P
Venom Strike	_D_DF_F^K
Double Strike (EX only)	_D_DF_F^2K
Surprise Rose_EX	_F_D_DF^K
Trap Shot_EX	_B_D_DB^K
Tornado Kick_EX	_F_DF_D_DB_B^K
Mirage Kick_EX	_D_DB_B^P

<#f0f000>SUPER MOVES (two buttons: MAX)</>

Illusion Dance	_D_DF_F_DF_D_DB_B^K
Silent Flash	_D_DB_B_D_DB_B^K
Phantom Strike	_D_DF_F_D_DF_F^K
Shinku Hadoken (one bar)	_F_D_DF^P

<#f0f000>LEVEL 3 SUPER</>

Secret Mirage	_F_B_DB_D_DF_F^2K
Ryukoku Hadoken	_D_D^P

<#f0f000>SYSTEM</>

Forward Dash	_F_F
_!Run	(hold)_F
Backward Dash	_B_B
Low Jump	_TAP_U
High Jump	_TAP_D,_U
Sidestep	^A_+^X
Roll	[_B/_F]_+^A_+^X
Parry	_TAP_F / _TAP_D
Power Charge	^B_+^Y
Zero Counter	(during guard)_B_DB_D^P/^K
Custom Combo	(air also) ^C_+^Z
"""


PLAY = """[State {n}, {name}]
type = PlaySnd
trigger1 = {when}
value = {snd}
channel = {ch}

"""


def play(n, name, when, snd, ch):
    return PLAY.format(n=n, name=name, when=when, snd=snd, ch=ch)


DUST = """[State {n}, Dust]
type = Explod
trigger1 = AnimElem = 8
anim = 3407
sprPriority = 3
posType = P1
pos = 50,4
scale = {scale}
ownPal = 1
pauseMoveTime = -1
superMoveTime = -1

"""
SHINKU = (play(3400, "Voice: Shinku", "Time = 3", "3400,0", 0) + play(3400, "Voice: Hadoken", "AnimElem = 7", "3400,1", 0)
          + play(3400, "Throw", "AnimElem = 8", "1600,1", 1) + """[State 3400, Giant ball]
type = Helper
trigger1 = AnimElem = 8
helperType = Normal
stateNo = 3405
ID = 3405
name = "Shinku Hadoken"
posType = P1
pos = 80,-66
size.xScale = 0.5
size.yScale = 0.5
ownPal = 1

[State 3400, Width]
type = Width
trigger1 = AnimElem = 8
value = 20,0

""" + DUST.format(n=3400, scale="0.75,0.5") + """[State 3400, End]
type = ChangeState
trigger1 = !AnimTime
value = 0
ctrl = 1


""")
BEAM = (play(3450, "Voice", "Time = 3", "3450,0", 0) + play(3450, "Shout", "AnimElem = 7", "3450,1", 0)
        + play(3450, "Beam", "AnimElem = 8", "3450,2", 1) + """[State 3450, Light between the hands]
type = Explod
trigger1 = Time = 6
anim = 3457
ID = 3457
sprPriority = 3
posType = P1
pos = -16,-72
bindTime = -1
removeTime = -1
removeOnGetHit = 1
scale = 0.25,0.25
ownPal = 1
pauseMoveTime = -1
superMoveTime = -1

[State 3450, The light grows]
type = ModifyExplod
trigger1 = NumExplod(3457)
ID = 3457
scale = 0.25 + 0.0125 * Time, 0.25 + 0.0125 * Time

[State 3450, The light goes]
type = RemoveExplod
trigger1 = AnimElem = 8
ID = 3457

[State 3450, Beam]
type = Helper
trigger1 = AnimElem = 8
helperType = Normal
stateNo = 3455
ID = 3455
name = "Ryukoku Hadoken"
posType = P1
pos = 74,-67
size.xScale = 1
size.yScale = 1
ownPal = 1

[State 3450, Shake]
type = EnvShake
trigger1 = AnimElemTime(8) >= 0 && !(Time % 4)
time = 4
freq = 180
ampl = 2

[State 3450, Width]
type = Width
trigger1 = 1
value = 24,0

""" + DUST.format(n=3450, scale="1.5,1.5") + """[State 3450, The beam is over]
type = ChangeState
trigger1 = AnimElemTime(8) > 1 && !NumHelper(3455)
value = 3451


;Tired
[StateDef 3451]
type = S
physics = S
moveType = I
anim = 3451
ctrl = 0
velSet = 0,0
sprPriority = 1

""" + play(3451, "Out of breath", "AnimElem = 8", "3450,4", 0) + """[State 3451, End]
type = ChangeState
trigger1 = !AnimTime
value = 0
ctrl = 1


""")


def hit_marks(n, pos):
    """What every hit of a super does: spark, counter mark, and her combo, juggle and finish counters"""
    now = "trigger1 = MoveContact = 1 && NumTarget\n"
    out = ""
    for kind, when, no in (("Spark", "", "ifElse(MoveGuarded, 8001, 8014)"), ("Counter FX", "trigger1 = MoveHit = 1 && var(9)\n", "8290")):
        out += (f"[State {n}, {kind}]\ntype = Helper\n{now}{when}helperType = Normal\nstateNo = {no}\n"
                f'ID = {8000 if kind == "Spark" else 8290}\nname = "{kind}"\nposType = P1\npos = {pos}\nownPal = 1\n'
                "size.xScale = 1\nsize.yScale = 1\npauseMoveTime = 65535\nsuperMoveTime = 65535\nignoreHitPause = 1\n\n")
    for name, v in (("Hit count", 13), ("Juggle points", 15), ("Hits of this move", 41)):
        out += f"[State {n}, {name}]\ntype = ParentVarAdd\n{now}var({v}) = 1\nignoreHitPause = 1\n\n"
    return out + f"[State {n}, It has hit]\ntype = VarSet\n{now}var(18) = 1\nignoreHitPause = 1\n\n"


SCALING = """[State {n}, Counter Flag]
type = VarSet
trigger1 = NumEnemy
trigger1 = MoveContact != 1
var(9) = (EnemyNear, MoveType = A)

[State {n}, Dampener]
type = VarSet
trigger1 = 1
fvar(11) = (Root, fvar(10)) * ifElse(var(9), 1.2, 1)

"""
TRANS = """[State {n}, Transparency]
type = Trans
trigger1 = 1
trans = AddAlpha
alpha = {alpha}, 256
ignoreHitPause = 1

"""
MAY_HIT = "trigger1 = !(Root, var(16)) && Root, var(15) < (1 + Root, var(41))\n"
HIT = """hitFlag = {flag}
guardFlag = M
priority = 4, Hit
damage = ceil(fvar(11) * {damage}), {chip}
getPower = 0,0
givePower = 36,36
sparkNo = -1
guard.sparkNo = -1
hitSound = -1
guardSound = S3,0
ground.cornerPush.velOff = 0
guard.velocity = -10.52
guard.hitTime = 17
guard.slideTime = 16
guard.ctrlTime = 17
ground.hitTime = 19
ground.slideTime = 18
fall.recover = 0
yAccel = 0.485
forceStand = 1
sprPriority = 3

"""
BALL_STATE = """[StateDef 3405]
type = A
physics = N
moveType = A
ctrl = 0
velSet = 0,0
sprPriority = 3

[State 3405, Which of the five hits]
type = VarAdd
trigger1 = 1
var(2) = 1
persistent = 0
ignoreHitPause = 1

[State 3405, An enemy ball takes one hit away]
type = HitOverride
trigger1 = 1
attr = SCA,AA,AP,AT
time = -1
stateNo = ifElse(var(2) < 5, 3405, 3406)
ignoreHitPause = 1

[State 3405, HitBy]
type = HitBy
trigger1 = 1
value = SCA,NP,SP,HP
time = -1
ignoreHitPause = 1

[State 3405, Strength]
type = VarSet
trigger1 = !Time && !PrevStateNo
var(10) = Root, var(10)

[State 3405, ChangeAnim]
type = ChangeAnim
trigger1 = Anim != 3405
value = 3405

[State 3405, Projectile Flag On]
type = ParentVarAdd
trigger1 = !Time && !PrevStateNo
var(39) = 1

""" + SCALING.format(n=3405) + """[State 3405, Speed]
type = VelSet
trigger1 = 1
x = ifElse(var(10) = 2, 8, ifElse(var(10) = 1, 6.5, 5))
y = 0

[State 3405, Slow just after a hit]
type = VelSet
trigger1 = Time < 2 && var(2) > 1
x = 1

[State 3405, Grows as it leaves the hands]
type = AngleDraw
trigger1 = Time < 4 && !PrevStateNo
scale = 0.5 + 0.125 * Time, 1

""" + TRANS.format(n=3405, alpha="256 - 32 * (Time % 3)") + """[State 3405, HitSound]
type = PlaySnd
trigger1 = MoveHit = 1 || MoveReversed = 1
value = ifElse(NumTarget, 3400, 3), ifElse(NumTarget, 2, 0)
channel = 2
ignoreHitPause = 1

[State 3405, Freeze]
type = PosFreeze
trigger1 = Time <= ifElse(NumTarget, 4, 0)
value = 1

[State 3405, Miss]
type = HitDef
trigger1 = 1
attr = S,HP
hitFlag =
sparkXY = -10,0

[State 3405, HitDef]
type = HitDef
""" + MAY_HIT + """trigger1 = Time >= ifElse(NumTarget, 4, 0)
attr = S,HP
pauseTime = 0,12
animType = Hard
air.animType = Back
fall.animType = Back
ground.type = High
ground.velocity = ifElse(var(2) < 5, -10.52, -6.25), ifElse(var(2) < 5, 0, -5.25)
air.velocity = -6.25,-5.25
airGuard.velocity = -6,-1
fall = (var(2) >= 5)
air.fall = 1
envShake.time = 12
envShake.ampl = 4
envShake.freq = 180
""" + HIT.format(flag="MAF", damage=38, chip=10) + hit_marks(3405, "0,0") + """[State 3405, Next hit]
type = ChangeState
trigger1 = MoveContact || MoveReversed
value = ifElse(var(2) < 5, 3405, 3406)

[State 3405, End]
type = DestroySelf
trigger1 = FrontEdgeDist < -120 || BackEdgeDist < -120


;Burst
[StateDef 3406]
type = A
physics = N
moveType = I
anim = 3406
ctrl = 0
velSet = 0,0
sprPriority = 3

""" + TRANS.format(n=3406, alpha="256") + """[State 3406, End]
type = DestroySelf
trigger1 = !AnimTime


"""
RED = """[State {n}, Red light]
type = BGPalFX
trigger1 = 1
mul = {mul}
add = {add}
color = {color}
time = 2
ignoreHitPause = 1

"""
BEAM_STATE = """;====================<RYUKOKU HADOKEN: BEAM>=========================
[StateDef 3455]
type = A
physics = N
moveType = A
anim = 3455
ctrl = 0
velSet = 0,0
sprPriority = 3

[State 3455, Nothing stops it]
type = NotHitBy
trigger1 = 1
value = SCA
time = -1
ignoreHitPause = 1

[State 3455, Stays at the hands]
type = BindToRoot
trigger1 = Root, StateNo = 3450
pos = 74,-67
ignoreHitPause = 1

""" + TRANS.format(n=3455, alpha="256") + SCALING.format(n=3455) + RED.format(n=3455, mul="512,0,0", add="-64,-64,-64", color=0) + """[State 3455, HitSound]
type = PlaySnd
trigger1 = MoveHit = 1
value = 3450,3
channel = 2
ignoreHitPause = 1

[State 3455, HitDef]
type = HitDef
""" + MAY_HIT + """trigger1 = !(Time % 4) && AnimElemTime(25) < 0
attr = S,HP
pauseTime = 0,2
animType = Hard
fall.animType = Hard
ground.type = Low
ground.velocity = -20,-1
air.velocity = -20,-1
down.velocity = -20,-1
fall = 1
""" + HIT.format(flag="MAFD", damage=BEAM_DAMAGE, chip=8) + """[State 3455, Last HitDef]
type = HitDef
""" + MAY_HIT + """trigger1 = AnimElem = 25
attr = S,HP
pauseTime = 0,2
animType = DiagUp
fall.animType = DiagUp
ground.type = Low
ground.velocity = -20,-12
air.velocity = -20,-12
down.velocity = -20,-12
fall = 1
""" + HIT.format(flag="MAFD", damage=BEAM_DAMAGE, chip=8) + hit_marks(3455, "ceil(P2Dist x), 0") + """[State 3455, End]
type = ChangeState
trigger1 = !AnimTime
trigger2 = Root, StateNo != 3450
value = 3456


;Fades
[StateDef 3456]
type = A
physics = N
moveType = I
anim = 3456
ctrl = 0
velSet = 0,0
sprPriority = 3

""" + TRANS.format(n=3456, alpha="256") + RED.format(n=3456, mul="512 - ceil(18 * Time), ceil(18 * Time), ceil(18 * Time)",
                                                     add="-64 + 5 * Time, -64 + 5 * Time, -64 + 5 * Time", color="ceil(18 * Time)") + """[State 3456, End]
type = DestroySelf
trigger1 = !AnimTime


"""


def text(path):
    return path.read_bytes().decode("latin-1").replace("\r\n", "\n")


def save(path, s):
    path.write_bytes(s.replace("\n", "\r\n").encode("latin-1"))


def swap(s, old, new, count=1):
    """Replace, and stop if the text is not there exactly as often as expected"""
    if s.count(old) != count:
        sys.exit(f"expected {count} of {old!r}, found {s.count(old)}")
    return s.replace(old, new)


def state(s, n):
    m = re.search(rf"^\[StateDef {n}\].*?(?=^\[StateDef |^;=====|\Z)", s, re.M | re.S)
    return m[0].rstrip() + "\n\n\n"


def drop(s, name):
    out, n = re.subn(rf"^\[State \d+, {re.escape(name)}\]\n.*?(?=^\[State |\Z)", "", s, flags=re.M | re.S)
    if n != 1:
        sys.exit(f"block {name!r}: {n}")
    return out


def numbered(s, *pairs):
    for a, b in pairs:
        s = re.sub(rf"\b{a}\b", str(b), s)
    return s


def throw_state(special):
    s = numbered(state(special, 1000), (1000, 1600), (1005, 1605))
    s = drop(s, "ChangeAnim")  # one speed of throw for the three buttons, as Ryu
    for kick, punch in ((90000250, 90000220), (90000255, 90000225), (90000240, 90000210), (90000245, 90000215)):
        s = swap(s, str(kick), str(punch))
    s = re.sub(r"^;ifElse.*\n", "", s, flags=re.M)
    s = swap(s, "AnimElemTime(4) = 1", "AnimElem = 5", 2)
    s = swap(s, "pos = 62,-66", f"pos = {BALL}")
    s = swap(s, "value = 30,0", "value = 20,0")
    s = swap(s, "trigger1 = !Time\nvalue = 1600,0", "trigger1 = AnimElem = 3\nvalue = 1600,0")
    s = swap(s, "trigger1 = AnimElem = 2\nvalue = 1600,1", "trigger1 = AnimElem = 5\nvalue = 1600,1")
    return s.replace("Venom Strike", "Hadouken")


def ball_states(helpers):
    new = ((1005, 1605), (1006, 1606), (1007, 1607), (1015, 1615), (1000, 1600), (1030, 1600))
    out = []
    for n in (1005, 1006, 1007, 1015):
        s = state(helpers, n)
        if n in (1005, 1015):
            s = drop(s, "EX HitDef")
            s = swap(s, "7.25, ifElse(var(10) % 10 = 1, 5.95, 4.65)", "5.00, ifElse(var(10) % 10 = 1, 4.17, 3.33)")
            s = s.replace(";original vels: 6.25, 5, 3.75\n", "")
            s = swap(s, "alpha = 256, 256", "alpha = 256 - 32 * (Time % 3), 256")
        if n == 1005:
            s = drop(s, "Double Strike HitCount")
            s = swap(s, "[State 1005, Transparency]", "[State 1005, Grows as it leaves the hands]\ntype = AngleDraw\n"
                     "trigger1 = Time < 4 && !PrevStateNo\nscale = 0.5 + 0.125 * Time, 1\n\n[State 1005, Transparency]")
        if n == 1006:
            s = swap(s, "ifElse(MoveGuarded, 3, 2), ifElse(MoveGuarded, 0, 6)", "ifElse(MoveGuarded, 3, 1600), ifElse(MoveGuarded, 0, 2)")
            s = swap(s, "StateNo = [1000,1030]", "StateNo = 1600")
        if n == 1007:
            s = swap(s, "anim = ifElse(Anim = 3205, 3207, 1007)", "anim = 1607")
            s = swap(s, "value = 2,6", "value = 1600,2")
        out.append(numbered(s, *new))
    return "".join(out)


def ryu_air(s, n):
    """One of Ryu's animations, with his drawings under their numbers in Dalva"""
    m = re.search(rf"^\[Begin Action {n}\]\n(.*?)(?=^; *$|^\[Begin|\Z)", s, re.M | re.S | re.I)
    return re.sub(r"^(\d+),", lambda k: f"{GROUPS[int(k[1])]},", m[1], flags=re.M).rstrip().replace("Loopstart\n-1,-1, 0,0, 1", "").rstrip() + "\n"


def upto(s, n, name):
    s = state(s, n)
    return s[:s.index(f"[State {n}, {name}]")]


def super_states(supers):
    """The start of her own supers, then what Ryu does"""
    ball = drop(upto(supers, 3200, "Voice"), "ChangeAnim")
    ball = re.sub(r"^;ifElse.*\n", "", ball, flags=re.M)
    for kick, punch in ((90000250, 90000220), (90000255, 90000225), (90000240, 90000210), (90000245, 90000215)):
        ball = swap(ball, str(kick), str(punch))
    ball = swap(ball, "pos = -9, -9", "pos = -15, -73")  # the light at her hands; Phantom Strike has it at the foot
    beam = upto(supers, 3300, "Voice 1")
    beam = swap(beam, "var(17) = 47", "var(17) = 43")
    beam = swap(swap(beam, "\ntime = 47", "\ntime = 43"), "moveTime = 47", "moveTime = 43")
    beam = swap(beam, "pos = 16, -76", "pos = -15, -73")
    safe = "trigger1 = AnimElemTime(2) < 0"
    ball, beam = (swap(x, safe, "trigger1 = AnimElemTime(8) < 0") for x in (ball, beam))
    return numbered(ball, (3200, 3400)) + SHINKU, numbered(beam, (3300, 3450)) + BEAM


def sounds(path):
    b = path.read_bytes()
    n, at = struct.unpack_from("<2I", b, 16)
    out = {}
    for _ in range(n):
        nxt, ln, g, i = struct.unpack_from("<2I2i", b, at)
        out.setdefault((g, i), b[at + 16:at + 16 + ln])
        at = nxt
    return b[:16], out


def write_snd(path, head, snd):
    b, at = bytearray(head + struct.pack("<2I", len(snd), 512)).ljust(512, b"\0"), 512
    for k, ((g, i), d) in enumerate(snd.items()):
        at += 16 + len(d)
        b += struct.pack("<2I2i", at if k < len(snd) - 1 else 0, len(d), g, i) + d
    path.write_bytes(bytes(b))


def easy(rule, name, motions):
    """The same move on an easier motion, with any punch"""
    rule = swap(rule, f"[State -1, {name}]", f"[State -1, {name} (easy)]")
    rule = swap(swap(rule, "90030016", motions[0]), "90030114", motions[1])
    any_punch = "triggerAll = " + " || ".join(f"NumExplod(90000{n})" for n in (200, 205, 210, 215, 220, 225))
    rule, n = re.subn(r"^triggerAll = \(ifElse\(NumExplod\(90000200\).*$", any_punch, rule, flags=re.M)
    if n + rule.count(any_punch) not in (1, 2):
        sys.exit(f"{name}: no button line")
    return rule


def her_drawings(colours):
    """Her own drawings in her palette: {(group, item): (picture, ground point)}"""
    build = import_module("ikemen-build")
    sheets = {s["sheet"]: s for s in json.loads((LF / "ikemen-set-3/sheets.json").read_text())}
    out = {}
    for name, (src, n, keys) in PICKS.items():
        path = sorted(src.glob("*_.png"))[n - 1] if n else src
        for k in keys:
            c = sheets[name]["cells"].index("{}-{}".format(*k))
            gx, gy = sheets[name]["ground"][c]
            im = build.flat(build.cut((str(path), c, False, None, None)), colours)
            box = im.getbbox()
            out[k] = (im.crop(box), (round(gx - c % 2 * 512 - box[0]), round(gy - c // 2 * 512 - box[1])))
    return out | {a: out[b] for a, b in SAME.items()}


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    clean, ryu, out = map(Path, sys.argv[1:])
    air = text(clean / "Anim.air")
    if "[Begin Action 1600]" in air:
        sys.exit(f"{clean} already has the Hadouken; give a Dalva without it")
    if clean.resolve() == out.resolve():
        sys.exit("write to another folder, so the clean one stays clean")

    files = {}
    special = text(clean / "States/Special.st")
    mark = ";========================<DOUBLE STRIKE>"
    files["States/Special.st"] = swap(special, mark, ";========================<HADOUKEN>=============================\n"
                                      + throw_state(special) + mark)
    helpers = text(clean / "States/Helpers.st")
    mark = ";====================<PHANTOM STRIKE PROJECTILE>"
    files["States/Helpers.st"] = swap(helpers, mark, ";====================<HADOUKEN PROJECTILE>=========================\n"
                                      + ball_states(helpers)
                                      + ";====================<SHINKU HADOKEN: GIANT BALL>=========================\n" + BALL_STATE + BEAM_STATE + mark)
    supers = text(clean / "States/Super.st")
    ball, beam = super_states(supers)
    mark = ";========================<SECRET MIRAGE>"
    files["States/Super.st"] = swap(supers, mark, ";========================<SHINKU HADOKEN>=============================\n" + ball
                                    + ";========================<RYUKOKU HADOKEN>=============================\n" + beam + mark)
    sys_st = text(clean / "States/System.st")
    old = "trigger29 = StateNo = 1430 && AnimElemTime(38) < 0 && MoveContact\n"
    sys_st = swap(sys_st, old, old + "trigger30 = StateNo = 1600 && (AnimElemTime(5) = [1,8])\n")
    sys_st = swap(sys_st, "trigger1 = StateNo != 1000 && StateNo != 1030\n", "trigger1 = StateNo != 1000 && StateNo != 1030 && StateNo != 1600\n")
    # her balls on screen (one at a time), and the hits so far of a move with several
    old = "trigger1 = !NumHelper(3258)\nvar(39) = 0"
    sys_st = swap(sys_st, old, "trigger1 = !NumHelper(3258)\ntrigger1 = !NumHelper(1605)\ntrigger1 = !NumHelper(3405) || (Helper(3405), StateNo = 3406)\nvar(39) = 0")
    old = "trigger1 = !NumHelper(3258)\nvar(41) = 0"
    sys_st = swap(sys_st, old, "trigger1 = !NumHelper(3258)\ntrigger1 = !NumHelper(3405)\ntrigger1 = !NumHelper(3455)\nvar(41) = 0")
    # glow, and the finish screen
    sys_st = swap(sys_st, "StateNo = 3100 || StateNo = 3200) && Time = 43", "StateNo = 3100 || StateNo = 3200 || StateNo = 3400) && Time = 43")
    sys_st = swap(sys_st, "trigger1 = StateNo = 3300 && Time = 43", "trigger1 = (StateNo = 3300 || StateNo = 3450) && Time = 43")
    sys_st = swap(sys_st, "trigger2 = StateNo = 3300\ntime = 0", "trigger2 = StateNo = 3300 || StateNo = 3400 || StateNo = 3450\ntime = 0")
    old = "trigger5 = (Helper(1035), StateNo = [1005,1007]) && (Helper(1035), var(18))\n"
    sys_st = swap(sys_st, old, old + "trigger6 = NumHelper(1605)\ntrigger6 = (Helper(1605), StateNo = [1605,1607]) && (Helper(1605), var(18))\n")
    old = "trigger12 = var(23) := 3330\n"
    sys_st = swap(sys_st, old, old + "".join(f"trigger{t} = NumHelper({n})\ntrigger{t} = Helper({n}), var(18)\ntrigger{t} = var(23) := {k}\n"
                                             for t, n, k in ((13, 3405, 3400), (14, 3455, 3450))))
    files["States/System.st"] = sys_st

    cmd = text(clean / "Command.cmd")
    rule = re.search(r"^\[State -1, Venom Strike\]\n.*?\n\n", cmd, re.M | re.S)[0]
    new = swap(rule.replace("Venom Strike", "Hadouken"), "value = 1000", "value = 1600").replace(";a / b / c", ";x / y / z")
    for a, b in zip((230, 235, 240, 245, 250, 255), (200, 205, 210, 215, 220, 225)):
        new = swap(new, f"90000{a}", f"90000{b}")
    cmd = swap(cmd, rule, rule + new)
    # the supers go before her own, the one with two punches first
    rule = re.search(r"^\[State -1, Phantom Strike\]\n.*?\n\n", cmd, re.M | re.S)[0]
    ball = re.sub(r"^;.*\n", "", swap(rule.replace("Phantom Strike", "Shinku Hadoken"), "value = 3200", "value = 3400"), flags=re.M)
    rule = re.search(r"^\[State -1, Secret Mirage\]\n.*?\n\n", cmd, re.M | re.S)[0]
    beam = re.sub(r"^;.*\n", "", swap(rule.replace("Secret Mirage", "Ryukoku Hadoken"), "value = 3300", "value = 3450"), flags=re.M)
    beam = swap(swap(beam, "90032016", "90030016"), "90032114", "90030114")
    for a, b in zip((230, 235, 240, 245, 250, 255), (200, 205, 210, 215, 220, 225)):
        ball, beam = swap(ball, f"90000{a}", f"90000{b}"), swap(beam, f"90000{a}", f"90000{b}")
    first = cmd.index("[State -1, Secret Mirage]")
    cmd = (cmd[:first] + easy(beam, "Ryukoku Hadoken", ("90012602", "90012602")).replace(
        "triggerAll = !AILevel\n", "triggerAll = !AILevel\ntriggerAll = !NumExplod(90010006) && !NumExplod(90010104)\n") + easy(ball, "Shinku Hadoken", ("90010203", "90010301"))
           + beam + ball + cmd[first:])
    cmd = swap(cmd, "[State -1, D, U: Down]\n", DOWN_DOWN + "[State -1, D, U: Down]\n")
    # the computer picks between her own super and the new one
    cmd = swap(cmd, "value = 3300\ntriggerAll = AILevel", "value = ifElse(Random < 500, 3450, 3300)\ntriggerAll = AILevel")
    cmd = swap(cmd, "value = 3200\ntriggerAll = AILevel", "value = ifElse(Random < 500, 3400, 3200)\ntriggerAll = AILevel")
    files["Command.cmd"] = swap(cmd, "var(20) <= 60, 1030, 1000)", "var(20) <= 60, 1030, ifElse(Random < 500, 1600, 1000))")

    rair = text(ryu / "ryuanim.air")
    acts = {1600: ryu_air(rair, 1000), 1605: ryu_air(rair, 1005), 1607: ryu_air(rair, 1006), 3400: ryu_air(rair, 3000),
            3405: ryu_air(rair, 3005), 3406: ryu_air(rair, 3006), 3407: ryu_air(rair, 7106), 3455: ryu_air(rair, 3055),
            3456: ryu_air(rair, 3056), 3457: ryu_air(rair, 3047)}
    acts[3450] = acts[3400][:acts[3400].index("1600,6,")] + "1600,6, 0,0, -1\n"  # the same wind-up, then she holds the pose
    tired = re.search(r"^\[Begin Action 3051\]\n(.*?)^6,1,", rair, re.M | re.S)[1]
    acts[3451] = re.sub(r"^(\d+),", lambda k: f"{GROUPS[int(k[1])]},", tired, flags=re.M)
    sprites = ikemen_sff.read(clean / "Sprite.sff")
    colours = np.array(sorted({c[:3] for _, c in sprites[0, 0][0].getcolors(1 << 24) if c[3]}
                              | {c[:3] for k in ((20, 0), (200, 0), (220, 3), (1300, 2), (1400, 6)) if k in sprites
                                 for _, c in sprites[k][0].getcolors(1 << 24) if c[3]}))
    hers = her_drawings(colours)

    def sized(m):  # her drawings are 3.7 times the size of the game's
        if (int(m[1]), int(m[2])) not in hers:
            return m[0]
        f = [v.strip() for v in m[0].split(",")]
        return ",".join((f + ["", ""])[:7] + ["0.27027", "0.27027"])
    acts = {n: re.sub(r"^(\d+),(\d+),[^\n;]*", sized, a, flags=re.M) for n, a in acts.items()}
    files["Anim.air"] = air.rstrip() + "\n" + "".join(f"\n\n;From Ryu\n[Begin Action {n}]\n{a}" for n, a in sorted(acts.items())) + "\n"
    d = text(clean / "Dalva.def")
    files["Dalva.def"] = swap(d, "movelist = KingMovelist.dat", "movelist = DalvaMovelist.dat")
    files["DalvaMovelist.dat"] = MOVELIST

    taken = [k for k in sprites if k[0] in GROUPS.values()]
    head, snd = sounds(clean / "Sound.snd")
    if taken or any(k in snd for k in SOUNDS):
        sys.exit(f"numbers already used: {taken}")
    art = ikemen_sff.read(ryu / "ryusprite.sff", {(g, i) for g in GROUPS for i in range(40)})
    for (g, i), pic in art.items():
        if GROUPS[g] not in (1600, 3400, 3451):  # his body stays out
            sprites[GROUPS[g], i] = pic
    sprites.update(hers)
    lost = {k for n in (1600, 3400, 3450, 3451) for k in ((int(a), int(b)) for a, b in re.findall(r"^(\d+),(\d+),", acts[n], re.M)) if k not in hers}
    if lost:
        sys.exit(f"no drawing of hers for {sorted(lost)}")
    _, theirs = sounds(ryu / "ryusound.snd")
    snd.update({k: theirs[v] for k, v in SOUNDS.items()})

    shutil.copytree(clean, out, dirs_exist_ok=True)
    for name, s in files.items():
        save(out / name, s)
    import_module("ikemen-build").write_sff(out / "Sprite.sff", sprites)
    write_snd(out / "Sound.snd", head, snd)
    print(f"Hadouken, giant ball and beam added: {len(hers)} frames of hers, Ryu's ball, beam and {len(SOUNDS)} sounds -> {out}")


if __name__ == "__main__":
    main()
