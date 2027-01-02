"""What each of King's drawings shows, for the prompts of oscar-full.py: GROUP: [(items, words, face)]; items are "3", "0-4" or "0,10,20".
Written from overview pages of King's files; every drawing must match exactly one line. He faces right unless the words say otherwise."""
from importlib import import_module
FACES = {"c": "calm face, mouth closed", "e": "face of effort, teeth clenched", "s": "shouting, mouth open", "p": "face twisted in pain, eyes shut", "h": "his face hidden"}
G, K = "on guard like a boxer, the back hand a closed fist by his chin and the front hand a closed fist too, thumb folded over the fingers, the front heel lifted", "crouched on one knee like a boxer on guard, the back hand a closed fist by his chin and the front hand a closed fist too, thumb folded over the fingers"
B, WHOLE = "seen partly from behind", "the kicking leg whole and solid from hip to shoe, no gap and no streak"
OVER, CURL = "somersault in the air", "somersault in the air, curled up in a ball"
LIE = "lying on his back on the ground, head at the left, feet at the right"
WORDS = {
    0: [("0-6", G, "c")],
    5: [("0", "turning towards us, legs apart, both fists raised", "c"), ("1", "facing us, legs apart, both fists raised beside his face", "c"), ("2", G, "c")],
    6: [("0-1", "squatting low, facing us, knees wide apart, both fists raised", "c"), ("2", K, "c")],
    10: [("0", "bending his knees, fists raised", "c"), ("1", K, "c")], 11: [("0-1", K, "c")],
    20: [("0-7", "walking to the right like a boxer on guard, the back hand a closed fist by his chin and the front hand a closed fist too, thumb folded over the fingers, legs in mid-step", "c")], 21: [("0-7", "stepping backwards to the left like a boxer on guard, the back hand a closed fist by his chin and the front hand a closed fist too, thumb folded over the fingers, legs in mid-step", "c")],
    41: [("0", "jumping straight up, legs close together, both fists above his head", "c"), ("1", "in the air, one knee raised, both fists above his head", "c"), ("2-4", "in the air, knees tucked up, fists raised", "c"),
         ("5-6", "coming down from a jump, one knee raised, both fists above his head", "c")],
    42: [("0", "leaping, body stretched, both arms straight up", "c"), ("1", f"{OVER}: bent forward, head at the upper right, legs trailing to the lower left", "e"), ("2", f"{OVER}: body almost flat, head low at the right, feet at the upper left", "h"),
         ("3-4", f"{OVER}: upside down, legs straight up, head at the bottom", "h"), ("5", f"{OVER}: head at the lower left, legs up to the right", "e"), ("6", f"{OVER}: on his back, legs stretched to the right, feet higher than his head", "e"),
         ("7", "coming out of a somersault, leaning back, both arms up, legs to the lower right", "c"), ("8", "coming down, body stretched, both arms straight up", "c")],
    100: [("0-5", "running fast to the right, leaning forward, arms swinging", "e")], 101: [("0", "stopping from a run, leaning back, arms open", "c")],
    105: [("0-2", "hopping backwards, knees bent, one hand low in front of him", "c")], 110: [("0-2", "hopping forward to the right, fists raised in front of his face", "c")],
    120: [("0-1", "blocking: one knee lifted, both forearms raised in front of his face", "e")], 121: [("0-1", "blocking: crouched on one knee, both forearms raised in front of his face", "e")],
    122: [("0-1", "blocking in the air, knees tucked up, both forearms raised in front of his face", "e")],
    170: [("0", "standing, one hand on his chest, lowering the other fist", "p"), ("1-4", "beaten: standing facing us, both hands on his hips, head bowed low", "h")],
    171: [("0-2", "standing facing us, head bowed, one hand holding his other wrist in front of his chest", "c"), ("3-5", "standing facing us, one arm lifted to the right, head bowed", "c"),
          ("6-9", "standing, one hand on his hip, the other arm swung out to the right, looking down", "c"), ("10-11", "standing, one hand on his hip, the other forearm across his chest, looking away", "c"), ("12-14", "standing, one hand on his hip, the other arm hanging down, head lowered", "c")],
    181: [("0-1", "standing upright, one hand raised beside his ear, the other arm folded", "c"), ("2-10", "standing upright, one hand at his chin, the other arm folded under it, a proud half smile", "c")],
    182: [("0-4", "standing proudly, one hand on his hip, the other hand in front of his mouth", "c"), ("5-7", "standing proudly, one hand on his hip, the other hand opening to the right", "c")],
    190: [("0-4", "standing relaxed, wearing a cream panama hat with a bottle-green band, one hand on its brim, the other arm hanging", "c"), ("5-7", "throwing the cream panama hat with its bottle-green band away to the right, the hat just beyond his hand, his head bare", "c"),
          ("8", "fists raised, his head bare, the cream panama hat with its bottle-green band flying away to the right", "e"), ("9", f"{B}, his head bare, one knee lifted, the cream panama hat with its bottle-green band flying away to the right", "e")],
    191: [("0-1", "standing upright and relaxed, both hands low beside his hips", "c"), ("2", G, "c")],
    192: [("0-4", "standing upright, arms crossed on his chest", "c"), ("5-7", "standing upright, one hand raised to his chin, the arms uncrossing", "c"), ("8-9", "facing us, legs apart, both fists raised in front of his chest", "c")],
    195: [("0", "standing, fists in front of his chest", "c"), ("1-2", "standing upright, one hand held out to the right, palm up, inviting the opponent", "c")],
    200: [("0,3-4", G, "c"), ("1-2", "straight punch to the right at shoulder height", "e")],
    205: [("0", G, "c"), ("1-2", f"{B}, short hook to the right at shoulder height, leaning forward", "e"), ("3-4", "pulling his arm back after the hook", "e")],
    210: [("0", "drawing one fist back to his chin", "e"), ("1-3", "long lunge to the right, one elbow raised, drawing the fist back", "e"), ("4-5", "deep lunge to the right, elbow strike, the forearms in front of his face", "s"), ("6-7", "rising from the lunge, fists in front of his chin", "e")],
    220: [("0,7", G, "c"), ("1-2", f"{B}, long stride to the right, one fist drawn back", "e"), ("3-4", f"{B}, long straight punch to the right at shoulder height", "s"), ("5-6", f"{B}, long stride, pulling his arm back", "e")],
    225: [("0-1", "dipping, knees bent, one fist low", "e"), ("2-3", "uppercut, one arm stretched straight up above his head", "s"), ("4", "lowering his fist after the uppercut", "e"), ("5", G, "c")],
    230: [("0,6", G, "c"), ("1-2", "leaning back, one knee lifted high to the right, the foot starting to kick", "e"), ("3-4", "side kick to the right at waist height, the leg stretched level, leaning back to the left, one arm low behind him", "s"), ("5", "the stretched leg coming down to the right", "e")],
    235: [("0", "starting to turn, one forearm raised above his forehead, knees bent", "e"), ("1", "standing on one bent leg, the other foot tucked behind the knee, one fist raised", "e"), ("2-3", "low side kick to the lower right, the leg stretched, the tan sole showing, body bent to the left", "s"),
          ("4", "bent forward, the kicking foot coming back", "e"), ("5", G, "c")],
    240: [("0", "turning, knees bent, fists low", "e"), ("1-2", "spinning on one leg, seen from behind, the other leg swung back to the left, arms open", "e"), ("3-4", "roundhouse kick to the right at waist height, the leg stretched, leaning to the left, fists at his face", "s"),
          ("5", "landing with bent knees, both fists raised", "e"), ("6", "up on one foot, one knee raised, both fists above his head", "e")],
    245: [("0-1", "long step to the right, seen from behind, one arm stretched to the right", "e"), ("2-4", "knee strike, seen from behind, one knee driven up in front of him", "s"), ("5", "stepping back, seen from behind, one arm stretched to the right", "e")],
    250: [("0-5", "high side kick", "e")],
    255: [("0", "one knee lifted in front of him, fists raised", "e"), ("1-2", "standing on one leg, the other knee lifted to the side, fists raised", "e"), ("3-4", "low side kick to the right at knee height, the leg stretched, the tan sole to the right", "s"), ("5-6", "standing on one leg, the other knee pulled up high to his chest", "e"),
          ("7-8", "high side kick to the right at head height, the leg stretched", "s"), ("9", "side kick to the right at waist height, the leg stretched", "s"), ("10", "the knee bending, the foot coming down to the right", "e"), ("11", G, "c")],
    400: [("0,3-4", K, "c"), ("1-2", "crouched on one knee, straight punch to the right", "e")],
    410: [("0,5", K, "c"), ("1-2", f"crouched on one knee, {B}, one fist drawn back", "e"), ("3-4", f"crouched on one knee, {B}, long straight punch to the right", "e")],
    420: [("0-1", "crouched on one knee, one fist dipping low", "e"), ("2-3", "crouched on one knee, uppercut, one arm stretched straight up above his head", "s"), ("4-5", K, "c")],
    430: [("0,3", "crouched, leaning back, one foot sliding forward on its heel", "e"), ("1-2", "crouched, low kick to the right along the ground, the leg stretched", "e"), ("4", K, "c")],
    440: [("0-1", K, "e"), ("2-4", "very low sweep: sitting on one bent leg, the other leg stretched to the right along the ground, body leaning far to the left", "e")],
    450: [("0,5", K, "c"), ("1", "crouched, one arm raised beside his head", "e"), ("2-3", "low sweep to the right, the leg stretched along the ground, one hand on the ground behind him, the other arm raised", "s"), ("4", "crouched, one hand on the ground behind him, the leg bending back", "e")],
    458: [("0", "crouched, one hand on the ground", "e"), ("1-2", "crouched, bent far forward, one hand flat on the ground", "e"), ("3-5", "sliding along the ground to the right, lying low on his side, one leg stretched to the right, the other knee up, one arm raised", "e"),
          ("6", "sitting on the ground after the slide, knees bent", "e"), ("7", "getting up from the ground, knees bent, one foot forward", "e")],
    600: [("0-1", "in the air, knees tucked up, fists at his chest", "e"), ("2-4", "in the air, knees tucked up, punching down to the lower right", "e")],
    620: [("0-1", "in the air, knees tucked up, one arm drawn back", "e"), ("2", "in the air, knees tucked up, both arms spread", "e"), ("3-4", "in the air, knees tucked up, one arm swung straight up above his head", "s"), ("5", "in the air, knees tucked up, both fists beside his head", "c")],
    630: [("0", "in the air, both legs bent back, both arms up", "e"), ("1-3", "flying knee strike: one knee driven forward to the right, the other leg stretched down, one fist raised", "s")],
    640: [("0", "in the air, knees bent, arms open", "e"), ("1", "in the air, one leg bent back, arms open", "e"), ("2-3", "flying kick to the right at waist height, the leg stretched, the other leg bent back, one arm raised", "s"), ("4", "in the air, the kicking leg coming down to the right, arms open", "e")],
    650: [("0-1", "in the air, knees tucked up, the tan sole of one shoe to the right, both fists raised", "e"), ("2-3", "flying side kick to the lower right, the leg stretched, the other leg tucked, one arm raised", "s"), ("4", "in the air, the kicking leg bending, one arm raised", "e"), ("5", "coming down, one knee raised, fists beside his head", "c")],
    700: [("0", "standing, legs close, fists at his chin", "c"), ("1-2", "dodging: twisting his waist and leaning back, arms low and open", "c")],
    710: [("0", "starting a cartwheel: bent forward, both arms reaching down to the right", "e"), ("1", "cartwheel: hands at the lower right, one leg kicked up to the left", "h"), ("2-3", "cartwheel: handstand, upside down, legs split wide in the air", "h"),
          ("4", "coming out of the cartwheel: bent backwards, hands at the lower left, legs to the right", "h"), ("5", "rising from a back bend, arms open, feet at the lower right", "e")],
    715: [("0", "back flip: bent backwards in a bridge, hands at the lower left, feet at the lower right", "h"), ("1-2", "back flip: handstand, upside down, legs up, knees bent", "h"), ("3", "back flip: feet coming down at the left, hands on the ground at the right", "h"), ("4", "standing up, bent forward, arms hanging to the right", "e")],
    730: [("0-1", "facing us, legs apart, both forearms crossed in front of his face", "h"), ("2-5", "facing us, legs apart, both fists held out at his sides, gathering strength", "e")],
    760: [("0", "on guard, one knee lifted", "c"), ("1", "one knee lifted high, fists in front of his face", "e")], 761: [("0", "crouched on one knee, one hand held out to the right", "e")],
    762: [("0-1", "in the air, knees tucked up, one forearm pushing down in front of him", "e")],
    800: [("0", f"{B}, stepping to the right, one open hand reaching out", "e"), ("1", f"{B}, stepping to the right, pulling the arm back", "e")],
    810: [("0-3", "rushing to the right, seen from behind, one arm stretched out to the right", "e"), ("4-6", "knee strike, seen from behind, one knee driven up, one arm held out to the right", "s"), ("7-10", "stepping, seen from behind, one arm stretched out to the right", "e"),
          ("11", "on guard, seen from behind, fists raised", "c"), ("12-14", "standing tall, one arm stretched straight up above his head, the other hand at his waist", "s")],
    1000: [("0", "leaping, seen from behind, both arms raised", "e"), ("1", "in the air, knees bent, one arm raised, the tan soles showing", "e"), ("2-3", "flying side kick to the upper right, the leg stretched, the other foot tucked under him, one arm raised", "s"), ("4", "in the air, seen from behind, turning, one leg up", "e"),
           ("5", "landing on one leg, the other leg bent back to the left, arms open", "e"), ("6", "landing, knees bent, both arms wide open", "e"), ("7", G, "c")],
    1100: [("0-1", "leaping up, one knee raised, both fists above his head", "e"), ("2", "in the air, leaning far back, both legs kicked to the right", "e"), ("3-5", f"{CURL}, upside down, head at the bottom", "h"), ("6-8", CURL, "h"),
           ("9", "coming down, knees bent, both forearms in front of his face", "e"), ("10-13", "stamping kick in the air, one leg stretched down to the lower right, the other knee at his chest, forearms in front of his face", "s")],
    1200: [("0", "one knee lifted to his chest, fists raised", "e"), ("1", "leaning to the left, one leg hooked high, the knee up", "e"), ("2", "back flip kick: bent backwards, hands at the lower left, the legs arching over to the right", "h"), ("3-4", "handstand, upside down, both legs straight up together", "h"),
           ("5", "coming out of the handstand: feet in the air at the left, arms hanging down at the right", "h"), ("6", "landing, bent forward, arms hanging", "e"), ("7", "knees bent, fists low in front of him", "e")],
    1201: [("0-2", f"fast side kick to the upper right at head height, {WHOLE}", "s"), ("3-5", f"fast side kick to the right at waist height, {WHOLE}", "s"), ("6-8", f"fast side kick to the lower right, {WHOLE}", "s"), ("9-10", "high side kick to the upper right, body leaning to the left, one fist low behind him", "s"),
           ("11", "turning on the spot, seen from behind, arms close to his body", "h"), ("12", "spinning on one leg, seen from behind, the other leg bent back to the left, one arm to the right", "e"), ("13", "turning, one leg stretched back to the left, fists raised", "e"), ("14", "facing us, legs apart, fists raised", "c")],
    1231: [("0-2", f"seen from behind, fast side kick to the upper right, {WHOLE}", "s"), ("3-5", f"seen from behind, fast side kick to the right at waist height, {WHOLE}", "s"), ("6-8", f"seen from behind, fast side kick to the lower right, {WHOLE}", "s"), ("9", "seen from behind, one knee lifted, fists raised", "e"),
           ("10", "turning, seen from behind, knees bent, one arm raised", "e"), ("11", "turning, seen from behind, leaning forward, one arm drawn back to the left", "e")],
    1300: [("0-2", "leaping into a spin, knees bent, arms swinging", "e"), ("3-4", "spinning kick in the air, body almost flat, seen from behind, the leg stretched to the upper right, one arm down at the left", "h"), ("5", "spinning in the air towards us, both arms spread, legs tucked behind him", "e"), ("6", "flying almost flat, one arm forward to the right", "e"),
           ("7-9", "spinning in the air, knees tucked, arms open", "e"), ("10-11", "flying kick, legs split wide, the front leg stretched to the lower right", "s")],
    1500: [("0-1", "flying knee strike: one knee driven up to the right, the other leg stretched down", "s")],
    3110: [("0", "winding up, leaning back, one arm raised", "e"), ("1-2", "standing on one leg, the other leg lifted level to the right with the knee bent, arms open", "s"), ("3-5", "axe of a turning kick: body bent down to the left, head low, one leg kicked up to the upper left", "e"), ("6-7", f"{OVER}: upside down, legs to the left", "h"),
           ("8", "handspring: one hand on the ground, head low, feet in the air at the upper left", "h"), ("9-11", "standing on one leg, bent forward to the right, the other leg stretched back to the left", "e")],
    3200: [("0-1", f"{B}, standing on one leg, the other leg lifted to the right with the knee bent", "e")], 3300: [("0", "standing on one leg, the other leg bent back to the left, arms drawn back", "e")],
    5000: [("0,10,20,30", "hit in the face, head thrown back, knees bent, arms loose", "p")], 5010: [("10,20,30", "hit in the stomach, bent forward over his arms", "p")], 5020: [("0,10,20,30", "crouched on one knee, hit, head thrown back", "p")],
    5030: [("0", "falling backwards in the air, body slanted, head at the upper left, feet at the lower right", "p"), ("20", "falling on his back in the air, head at the lower left, feet at the right", "p"), ("40", "falling head first, head at the lower left, feet at the upper right", "p"), ("50", "falling straight down, upside down, feet straight up", "p")],
    5040: [("0", "landing on his shoulders, both legs in the air", "p"), ("1-4,10,20-21", LIE, "p")], 5052: [("0-2", "falling backwards in the air, body slanted, head at the upper left, feet at the lower right", "p")], 5060: [("0", "upright in the air, head thrown back, arms hanging", "p")],
    5070: [("0", "stumbling, bent forward, knees bent", "p"), ("10", "falling forwards in the air, head at the upper right, feet at the lower left", "p")], 5071: [("20", "falling flat on his chest, head at the right, feet at the left", "p")],
    5075: [("0", "tripped: falling backwards, one leg kicked up to the right", "p"), ("1", "tripped: landing on his back, legs in the air to the right", "p")],
    5120: [("0", "lying on his back, starting to sit up, knees bent", "p"), ("1-2", "getting up, on one knee, one hand on the ground", "e"), ("3", "rising, knees bent, fists coming up", "e")], 5210: [("0-1", CURL, "h")],
    5300: [("0-3", "dizzy: swaying on bent knees, one hand at his forehead", "p")], 5888: [("0", "only his head, chest and arms are shown, both arms stretched to the right", "p")],
    5910: [("0-4", "his guard broken: both arms thrown up above his head, leaning back, knees bent", "p")], 5920: [("0-3", "crouched on one knee, his guard broken: both arms thrown up above his head", "p")], 5930: [("0-2", "in the air, his guard broken: both arms thrown up above his head, legs to the right", "p")],
    5950: [("0", "hit, knees giving way, one hand at his chest", "p"), ("1-3", "sinking to his knees, arms hanging, head back", "p"), ("4", "collapsed on his knees, curled forward", "p"), ("5", "falling on his back, knees up", "p")],
}
# King shows only his hair here, so Óscar's face must not turn to the camera (Marco, 2027-01-01)
BACK = {(42, 2), (42, 3), *((710, i) for i in (1, 2, 3, 4)), *((715, i) for i in range(4)), *((1100, i) for i in (3, 4, 5, 6)), *((1200, i) for i in (2, 3, 4, 5)), (1300, 3), (1300, 4), (5210, 0), (5210, 1), (5030, 20), (5030, 40), (5030, 50), (5040, 1), (5052, 1), (5071, 20)}
AWAY = "his head turned away from us, only the back of his head is seen, all black hair, no face, no eyes, no nose"
SLAP = "his head knocked round to the left by the blow, away from his hands: his face in profile, his nose pointing to the left, eyes shut, mouth twisted in pain"
HIT = {(5000, 20): f"slapped in the face, {SLAP}, leaning back, knees bent, arms loose", (5000, 30): f"slapped in the face, {SLAP}, leaning far back, knees bent, arms loose",
       (210, 1): "long lunge to the right, his torso turned away so that we see his back and right shoulder: his right arm, the near one, bent with the elbow down, its fist guarding his face; his left arm drawn back to the left, the elbow pointing left, its hand hidden behind his back, ready to punch; only one hand is seen, face of effort, teeth clenched",
       (210, 2): "long lunge to the right, his right arm, the near one, across his chest with the fist held out to the right at chin height; his left arm raised, the elbow pointing left beside his head, its hand hidden behind his head; only one hand is seen, face of effort, teeth clenched",
       (5020, 20): f"crouched on one knee, leaning back, slapped in the face, {SLAP}; he looks to the left, never at us, and does not smile", (5020, 30): f"crouched on one knee, leaning back, slapped in the face, {SLAP}; he looks to the left, never at us, and does not smile"}
def items(t):
    return [i for p in t.split(",") for i in range(int(p.split("-")[0]), int(p.split("-")[-1]) + 1)]
def say(k):
    if k in HIT: return HIT[k]
    arms = import_module("oscar-arms")
    for t, w, f in arms.ARMS.get(k[0], []):
        if k[1] in items(t): return f"{w}, {AWAY if f == 'b' else FACES[f]}"
    hit = [f"{w}, {AWAY if k in BACK else FACES[f]}" for t, w, f in WORDS[k[0]] if k[1] in items(t)]; assert len(hit) == 1, (k, hit)
    if k[0] in arms.ADD and k[1] in items(arms.ADD[k[0]][0]): return f"{hit[0]}, {arms.ADD[k[0]][1]}"
    return hit[0]
