"""Packs Pulp Fight for the browser: writes web/content.zip in a clone of fiiight (IKEMEN GO on WebAssembly).

Usage: python -X utf8 studio/scripts/pulp-fight-web.py <Pulp-Fight folder> <fiiight clone> [character folder ...] [--site <folder>]
--site writes content.zip and ikemen.wasm.gz to a folder instead, for jaime-games' media bucket (games/pulp-fight there).
Without character folders it packs everyone. Compile the engine first, in <fiiight clone>/engine:
  GOEXPERIMENT=arenas GOOS=js GOARCH=wasm go build -trimpath -o ../web/ikemen.wasm ./src
Then: node <fiiight clone>/web/dev-server.mjs 8080
Our engine changes are in studio/patches/fiiight-pulp-fight.patch: git am it on github.com/mathmati/fiiight at 9e4b23c1.
"""
import gzip
import importlib.util
import math
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("build", Path(__file__).with_name("pulp-fight-build.py"))
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
import pulp_fight_skin as skin
SKIP = (".spv", ".ico", ".exe", ".git", ".psd", ".zip", ".rar")


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    site = Path(sys.argv.pop(sys.argv.index("--site") + 1)) if "--site" in sys.argv else None
    if site:
        sys.argv.remove("--site")
    game, port = Path(sys.argv[1]), Path(sys.argv[2])
    wanted = [c.lower() for c in sys.argv[3:]]
    cast = [c for c in build.CAST if not wanted or c[0].lower() in wanted]
    if wanted and len(cast) != len(wanted):
        sys.exit("unknown character")

    files = {}  # name in the pack -> file or bytes; later ones win

    def add(root, folder):
        for p in (root / folder).rglob("*"):
            if p.is_file() and p.suffix.lower() not in SKIP:
                files[p.relative_to(root).as_posix()] = p

    for folder in ("data", "external", "font"):
        add(port / "engine", folder)
    for folder in ("data", "font", "sound", "video"):
        add(port / "content", folder)

    lines, songs = "", []
    for folder, definition, stage in cast:
        add(game, f"chars/{folder}")
        d = game / "stages" / f"{stage}.def"
        s = build.load(d)
        song = skin.FIGHT_MUSIC[len(songs) % len(skin.FIGHT_MUSIC)]
        songs.append(song)
        files[f"sound/pulp-{song.name}"] = song
        s = re.sub(r"(?mi)^([ \t]*bg(?:m|music)[ \t]*=)[^;\r\n]*", rf"\1 sound/pulp-{song.name}", s)
        files[f"stages/{d.name}"] = s.encode("latin-1")
        for name in {build.value(s, "spr")}:
            name = name.strip().replace("\\", "/")
            p = next((p for p in (game / "stages" / name, game / name, game / "sound" / name) if p.is_file()), None)
            if p:
                files[p.relative_to(game).as_posix()] = p
            else:
                print(f"{stage}: {name} is missing")
        if folder == "Dalva":
            lines += ("slot = {\n  Dalva, stages/kfm.def, previous=d, next=w\n"
                      "  Dalva/PubDalva.def, stages/kfm.def, previous=d, next=w, order=0\n}\n")
        else:
            lines += f"{folder}/{definition}, stages/{stage}.def\n"

    s = build.load(port / "content/data/select.def").replace("\r\n", "\n")
    a, b = s.index("\n[Characters]") + 1, s.index("\n[ExtraStages]")
    s = s[:a] + "[Characters]\n" + lines + "randomselect\n" + s[b:]
    s = re.sub(r"(?m)^(stages/)", r";\1", s)  # fiiight's own extra stages
    s = build.put(s, "arcade.maxmatches", f"{max(1, len(cast) - 1)},0,0,0,0,0,0,0,0,0")
    files["data/select.def"] = s.encode("latin-1")

    s = build.load(port / "content/data/ikemen1/system.def")
    rows = math.ceil((len(cast) + 1) / 3)
    a, b = build.section(s, "Select Info")
    grid = s[a:b]
    for k, v in {**build.GRID, "rows": str(rows), "pos": f"518,{max(110, 330 - rows * 48)}"}.items():
        grid = build.put(grid, k, v)
    for k in build.CURSORS:
        grid = build.put(grid, k, ".7917,.9167")
    s = s[:a] + re.sub(r"(?m)^cell\.\*-\d+\.[^\n]*\n", "", grid) + s[b:]
    s, extra = skin.dress(s, build.put, site)
    files.update(extra)
    files["data/ikemen1/system.sff"] = skin.slim(files["data/ikemen1/system.sff"].read_bytes())
    files["data/ikemen1/system.def"] = s.encode("latin-1")

    files["save/config.ini"] = b"[Config]\r\nFirstRun = 0\r\nWindowTitle = Pulp Fight\r\n[Sound]\r\nBGMVolume = 0\r\n"  # no welcome message; music off until the player turns it up in OPTIONS
    files.pop("sound/soundfont.sf2", None)  # only for MIDI songs

    out = (site or port / "web") / "content.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, f in sorted(files.items()):
            z.writestr(name, f if isinstance(f, bytes) else f.read_bytes(), zipfile.ZIP_DEFLATED)
    if site:
        (site / "ikemen.wasm.gz").write_bytes(gzip.compress((port / "web/ikemen.wasm").read_bytes(), 9, mtime=0))
        return print(f"{len(cast)} characters, {len(files)} files, {out.stat().st_size / 1e6:.0f} MB -> {out}")
    root = subprocess.run(["go", "env", "GOROOT"], capture_output=True, text=True, check=True).stdout.strip()
    shutil.copy2(Path(root) / "lib/wasm/wasm_exec.js", port / "web/wasm_exec.js")  # must match the Go that compiled the engine
    (port / "web/version.txt").write_text(f"pulp-fight-{time.strftime('%Y%m%d%H%M')}\n")
    print(f"{len(cast)} characters, {len(files)} files, {out.stat().st_size / 1e6:.0f} MB -> {out}")


if __name__ == "__main__":
    main()
