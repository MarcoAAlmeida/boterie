"""Puts a fighter's run on the review page (jaime.stream/studio), and reads Marco's marks back. Runs locally.

Usage: python -X utf8 studio/scripts/studio-run.py create <run> <title> <guides folder with frames.json> <fighter folder> [original's folder] [zoom]
       python -X utf8 studio/scripts/studio-run.py pictures <run> <title> <batch.json> [...]   a run of any other pictures: faces, costumes, covers
       python -X utf8 studio/scripts/studio-run.py send <run> <batch folder/model>     sends pictures that are on this computer
       python -X utf8 studio/scripts/studio-run.py token <run> <file>                  writes the rented machine's upload token to a file
       python -X utf8 studio/scripts/studio-run.py marks <run> [out.json]
zoom: how many of the fighter's pixels one of the original's pixels is (3.7 unless given).
pictures: any batches of bulk.py. A concept is a group ("title", "reference", "reference2"); a model is a variant, shown by its
"label" on every picture. Batches that share a concept name share the group. Run it before the pod: it also checks the names.
Needs STUDIO_SECRET (in .env, the same as jaime's). STUDIO_URL chooses another site, such as http://127.0.0.1:8788.
The token can only add pictures to its run; studio-send.sh uses it on the machine.
"""
import datetime
import hashlib
import hmac
import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
URL = os.environ.get("STUDIO_URL", "https://jaime.stream").rstrip("/")
NAMES = {0: "Stance", 5: "Turning", 6: "Turning, crouched", 10: "Crouching down", 11: "Crouched", 12: "Standing up", 20: "Walking forward", 21: "Walking back",
         40: "Jump start", 47: "Landing", 100: "Running", 105: "Hopping back", 120: "Guard start", 121: "Guard start, crouched", 122: "Guard start, in the air",
         130: "Guard", 131: "Guard, crouched", 132: "Guard, in the air", 140: "Guard end", 170: "Losing", 175: "Draw", 190: "Entrance", 195: "Taunt",
         200: "Punch", 240: "High kick", 1600: "Hadouken", 5000: "Hit, head", 5010: "Hit, body", 5020: "Hit, crouched", 5030: "Knocked down", 5040: "Falling"}


def secret():
    s = os.environ.get("STUDIO_SECRET")
    if not s and (ROOT / ".env").is_file():
        m = re.search(r"(?m)^STUDIO_SECRET=[\"']?([^\"'\r\n]+)", (ROOT / ".env").read_text("utf-8"))
        s = m and m[1]
    return s or sys.exit("STUDIO_SECRET is missing (.env)")


def token(scope, run):
    return hmac.new(secret().encode(), f"{scope}:{run}".encode(), hashlib.sha256).hexdigest()


def call(method, run, path, scope, body=None, kind="application/json"):
    for tries in range(4):
        r = urllib.request.Request(f"{URL}/api/studio/runs/{run}{path}", body, method=method,
                                   headers={"Authorization": f"Bearer {token(scope, run)}", "Content-Type": kind, "User-Agent": "studio-run/1"})
        try:
            with urllib.request.urlopen(r, timeout=60) as a:
                return json.load(a)
        except urllib.error.HTTPError as e:
            if e.code < 500 or tries == 3:
                sys.exit(f"{method} {path}: HTTP {e.code}")
        except OSError as e:
            if tries == 3:
                sys.exit(f"{method} {path}: {e}")


def send(run, files):
    """files: [(path in the run, bytes)]"""
    with ThreadPoolExecutor(8) as pool:
        new = sum(pool.map(lambda f: call("PUT", run, "/files/" + urllib.parse.quote(f[0]), "add", f[1], "image/png")["saved"], files))
    print(new, "sent,", len(files) - new, "already there")


def png(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def create(run, title, guides, fighter, original=None, zoom=3.7):
    zoom = float(zoom)
    sys.path[:0] = [str(ROOT / "studio/scripts"), str(ROOT.parent / "jaime/research/ikemen")]
    from character import Character
    import ikemen_sff
    frames = json.loads((Path(guides) / "frames.json").read_text("utf-8"))
    by = {tuple(f["sprite"]): n for n, f in frames.items()}
    her = Character(fighter)
    sources = [(her.folder.name, her, 1.0)] + ([(Path(original).name, Character(original), 1 / zoom)] if original else [])
    refs, files = {n: {} for n in frames}, []
    for name, c, scale in reversed(sources):  # the original first
        sprites = c.images(set(by)) if c is not her else ikemen_sff.read(c.file("sprite"), set(by), None)
        for k, (im, axis) in sprites.items():
            file = f"refs/{name.lower()}/{by[k]}.png"
            files.append((file, png(im)))
            refs[by[k]][name] = {"file": file, "axis": list(axis), "scale": scale}
    moves, seen = [], set()
    for a, shown in her.actions.items():
        used = [{"drawing": by[f["sprite"]], "ticks": f["ticks"] if f["ticks"] > 0 else 30, "x": round(f["offset"][0] * zoom), "y": round(f["offset"][1] * zoom)}
                for f in shown if f["sprite"] in by]
        if used and (key := json.dumps(used)) not in seen:
            seen.add(key)
            left = len(shown) - len(used)
            moves.append({"id": str(a), "title": f"{NAMES[a]} ({a})" if a in NAMES else f"Move {a}", "frames": used,
                          "note": f"{left} of its frames are effects or repeated drawings that aren't part of this run." if left else ""})
    first = [0, 20, 21, 10, 11, 200, 240, 1600]
    moves.sort(key=lambda m: (first.index(int(m["id"])) if int(m["id"]) in first else 99, int(m["id"])))
    drawings = [{"id": n, "label": ",".join(map(str, f["sprite"])), "axis": f["axis"], "scale": f["scale"], "refs": refs[n]} for n, f in frames.items()]
    shown = {f["drawing"] for m in moves for f in m["frames"]}
    if rest := [d["id"] for d in drawings if d["id"] not in shown]:  # nothing may be left out of the review
        moves.append({"id": "rest", "title": "Drawings in no move", "note": "", "frames": [{"drawing": n, "ticks": 20} for n in rest]})
    send(run, files)
    call("PUT", run, "/manifest", "manage", json.dumps({"title": title, "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                                                         "drawings": drawings, "moves": moves}).encode())
    print(len(drawings), "drawings,", len(moves), "moves,", len(rest), "in no move ->", f"{URL}/studio/{run}")


def named(what, name):
    if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]{0,63}", name):
        sys.exit(f"{what} '{name}': use only letters, digits, '-', '_' and '.', at most 64, not starting with '.'")
    return name


def pictures(run, title, *batches):
    groups, files = {}, {}
    for path in batches:
        b = json.loads(Path(path).read_text("utf-8"))
        for c, concept in b["concepts"].items():
            c, concept = named("concept", c), concept if isinstance(concept, dict) else {}
            g = groups.setdefault(c, {"id": c, "title": concept.get("title", c), "note": "", "refs": [], "variants": []})
            g["note"] = " ".join(filter(None, [g["note"], b.get("note") if b.get("note") not in g["note"] else ""]))
            for key, label in (("reference", "Reference"), ("reference2", "Reference 2")):
                if r := concept.get(key) or (b.get(key) if key == "reference" else None):
                    data, kind = (ROOT / r).read_bytes(), Path(r).suffix.lower().replace("jpeg", "jpg")
                    if kind not in (".png", ".jpg", ".webp"):
                        sys.exit(f"{r}: only png, jpg and webp")
                    file = f"refs/{hashlib.sha256(data).hexdigest()[:16]}{kind}"  # named by its bytes, because a sent picture never changes
                    files[file] = data
                    if file not in [x["file"] for x in g["refs"]]:
                        g["refs"].append({"label": label, "file": file})
            for m, model in b["models"].items():
                if named("model", m) in [v["id"] for v in g["variants"]]:
                    sys.exit(f"model '{m}' is in two batches of the concept '{c}': rename one")
                g["variants"].append({"id": m, "label": model.get("label", m)})
    send(run, list(files.items()))
    call("PUT", run, "/manifest", "manage", json.dumps({"kind": "pictures", "title": title, "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                                                         "drawings": [], "moves": [], "groups": list(groups.values())}).encode())
    print(len(groups), "groups,", sum(len(g["variants"]) for g in groups.values()), "variants ->", f"{URL}/studio/{run}")


def main():
    what, run, *rest = sys.argv[1:]
    if what == "create":
        create(run, *rest)
    elif what == "pictures":
        pictures(run, *rest)
    elif what == "send":
        folder = Path(rest[0])
        send(run, [(f"tries/{f.parent.name.removeprefix('frame-')}/{folder.name}-{f.name}", f.read_bytes()) for f in sorted(folder.glob("*/*.png"))])
    elif what == "token":
        Path(rest[0]).write_text(token("add", run), "utf-8")
    elif what == "marks":
        r = call("GET", run, "", "manage")
        if rest:
            Path(rest[0]).write_text(json.dumps(r["marks"], indent=1, ensure_ascii=False) + "\n", "utf-8")
        v = [m["verdict"] for m in r["marks"]]
        print(len(r["tries"]), "tries,", v.count("accept"), "accepted,", v.count("reject"), "rejected,", sum(bool(m["note"]) for m in r["marks"]), "notes")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
