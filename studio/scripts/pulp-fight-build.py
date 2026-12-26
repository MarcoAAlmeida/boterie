"""Builds Pulp Fight, Marco's own IKEMEN GO game: IKEMEN 1.0.0 with a few chosen characters. Runs locally, no GPU.

Usage: python -X utf8 studio/scripts/pulp-fight-build.py <Ikemen_GO-v1.0.0-windows.zip> <old game folder> <new folder>
The zip is from https://github.com/ikemen-engine/Ikemen-GO/releases/tag/v1.0.0 and its SHA-256 is checked. Characters,
stages and music are copied from the old game, which is only read. The new folder must not exist yet.
"""
import hashlib
import re
import shutil
import sys
import zipfile
from pathlib import Path

SHA = "9338eaeb68599ceb13b0867819a091ea3f92eba58077e800b4540b7a1f9c3731"
# folder, .def file, stage; in the order of the selection screen, four in a row
CAST = [("Dalva", "Dalva.def", "kfm"), ("King", "King.def", "KOFXI_South_Beach_Stage"), ("Chun_Li", "Chun_Li.def", "chunlistage"),
        ("cammy", "cammy.def", "MikonosIsland_Zoom"), ("sakura", "sakura.def", "Sakura's_House1.1"), ("DivinePoison", "DivinePoison.def", "STREET_BRAWL"),
        ("yuri", "yuri.def", "aof2yuri"), ("DivineMai", "DivineMai.def", "FFSP_Mai_Stage_Wide"), ("DivineEliza", "DivineEliza.def", "birthday-wide-cps"),
        ("DivineBlair", "DivineBlair.def", "sfex-sky"), ("G6_Robin", "G6_Robin.def", "Thousand_Sunny"),
        ("cvsmature", "cvsmature.def", "orochi1"),
        ("ryu", "normalryu.def", "ryusvc"), ("ken", "NormalKen.def", "Ken-SNK"), ("shingouki", "shingouki.def", "YDA_CVS_Gouki")]
# the full portraits (120 x 140) in the squares, instead of the 25 x 25 ones
GRID = {"rows": "4", "columns": "4", "pos": "476,140", "cell.size": "76,88", "cell.spacing": "8", "cell.bg.scale": ".7917,.9167", "cell.random.scale": ".7917,.9167",
        "portrait.spr": "9000,1", "portrait.scale": ".1583,.1583", "p2.cursor.startcell": "0,3"}
# the engine comes without menu music; these are from the old game's data folder
MUSIC = {"title.bgm": "main-menu.ogg", "select.bgm": "Character-Select.ogg", "vs.bgm": "versus.mp3", "victory.bgm": "winner-screen.mp3"}
CURSORS = [f"p{p}.cursor.{k}.scale" for p in (1, 2, 3, 4) for k in ("active", "done")]

# written another way since 0.99, and the old way stops the game: "was the hit a super?" and "the player with this number"
SPELLING = [(r"(?i)gethitvar\(attr\) = \[const\(AttrStandingHyperAttack\), const\(AttrAerialHyperProjectile\)\]", "gethitvar(attr) = SCA, HA, HT, HP"),
            (r"(?i)playerIDexist\(getplayerID\(gethitvar\(playerno\)\)\)", "playerNoExist(gethitvar(playerno))"),
            (r"(?i)playerID\(getplayerID\(gethitvar\(playerno\)\)\)", "player(gethitvar(playerno))")]


def load(path):
    return path.read_bytes().decode("latin-1")


def save(path, s):
    path.write_bytes(s.encode("latin-1"))


def put(s, key, value):
    s, n = re.subn(rf"(?m)^({re.escape(key)}[ \t]*=)[^;\r\n]*", lambda m: f"{m[1]} {value} ", s)
    if n != 1:
        sys.exit(f"{key}: found {n} times")
    return s


def section(s, name):
    a = s.index(f"[{name}]")
    b = s.find("\n[", a)
    return a, len(s) if b < 0 else b


def value(s, key):
    m = re.search(rf"(?mi)^[ \t]*{key}[ \t]*=[ \t]*([^;\r\n]*)", s)
    return m[1].strip().replace("\\", "/") if m else ""


def bring(old, new, folder, stage):
    """Copies one character and her stage, and updates the spelling the new engine refuses."""
    shutil.copytree(old / "chars" / folder, new / "chars" / folder)
    if stage != "kfm":  # comes with the engine
        d = old / "stages" / f"{stage}.def"
        shutil.copy2(d, new / "stages")
        s = load(d)
        for name in {value(s, "spr"), *re.findall(r"(?mi)^[ \t]*bg(?:m|music)[\w.]*[ \t]*=[ \t]*([^;\r\n]*\.\w+)", s)}:
            name = name.strip().replace("\\", "/")
            src = next((p for p in (old / "stages" / name, old / name, old / "sound" / name) if p.is_file()), None)
            if not src:
                print(f"{stage}: {name} is missing in the old game too")
                continue
            to = new / src.relative_to(old)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, to)
    for p in (new / "chars" / folder).rglob("*"):
        if p.suffix.lower() in (".st", ".cns", ".cmd", ".zss"):
            before = after = load(p)
            for old_way, new_way in SPELLING:
                after = re.sub(old_way, new_way, after)
            if after != before:
                save(p, after)
                print("new spelling in", p.relative_to(new))
    if folder == "cvsmature":  # her file calls her Kazuya
        p = new / "chars/cvsmature/cvsmature.def"
        save(p, load(p).replace('"Kazuya Mishima"', '"Mature"').replace('"Kazuya"', '"Mature"'))


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    pack, old, new = map(Path, sys.argv[1:])
    if new.exists():
        sys.exit(f"{new} already exists")
    if hashlib.sha256(pack.read_bytes()).hexdigest() != SHA:
        sys.exit("this is not the official 1.0.0 file")
    with zipfile.ZipFile(pack) as z:
        z.extractall(new)

    lines = ""
    for folder, definition, stage in CAST:
        bring(old, new, folder, stage)
        if folder == "Dalva":
            lines += ("slot = {\n  Dalva, stages/kfm.def, previous=d, next=w\n"
                      "  Dalva/PubDalva.def, stages/kfm.def, previous=d, next=w, order=0\n}\n")
        else:
            lines += f"{folder}/{definition}, stages/{stage}.def\n"
    # 1.0.0 reads King's colour files, which Dalva's folder still lists; her suits are inside her drawings file
    for d in ("Dalva.def", "PubDalva.def"):
        p = new / "chars/Dalva" / d
        save(p, re.sub(r"(?mi)^[ \t]*pal\d+[ \t]*=[^\n]*\n", "", load(p)))
    # Chun-Li's portrait is 152 wide and the others' 120
    p = new / "chars/Chun_Li/Chun_Li.def"
    s = load(p)
    a, _ = section(s.replace("[info]", "[Info]"), "Info")
    save(p, s[:a + 6] + "\r\nportraitscale = 0.79" + s[a + 6:])

    p = new / "chars/shingouki/shingouki.def"
    save(p, load(p).replace('"Shin Gouki"', '"Akuma"'))

    p = new / "data/select.def"
    s = load(p).replace("\r\n", "\n")
    a, b = s.index("\n[Characters]") + 1, s.index("\n[ExtraStages]")
    s = s[:a] + "[Characters]\n" + lines + "randomselect\n" + s[b:]
    s = put(s, "arcade.maxmatches", f"{len(CAST) - 1},0,0,0,0,0,0,0,0,0")
    save(p, s.replace("\n", "\r\n"))

    p = new / "data/ikemen1/system.def"
    s = load(p)
    a, b = section(s, "Select Info")
    grid = s[a:b]
    for k, v in GRID.items():
        grid = put(grid, k, v)
    for k in CURSORS:
        grid = put(grid, k, ".7917,.9167")
    grid = re.sub(r"(?m)^cell\.\*-\d+\.[^\n]*\n", "", grid)  # the squares lay on a tilted floor
    s = s[:a] + grid + s[b:]
    for k, name in MUSIC.items():
        shutil.copy2(old / "data" / name, new / "sound")
        s = put(s, k, f"sound/{name}")
    save(p, s)
    # the engine adds every other setting at the first start
    (new / "save").mkdir(exist_ok=True)
    save(new / "save/config.ini", "[Config]\r\nWindowTitle = Pulp Fight\r\n\r\n[Sound]\r\nMasterVolume = 80\r\n")
    print(f"{len(CAST)} characters -> {new}")


if __name__ == "__main__":
    main()
