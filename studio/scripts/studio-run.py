"""Puts a fighter's run on the review page (jaime.stream/studio), and reads Marco's marks back. Runs locally.

Usage: python -X utf8 studio/scripts/studio-run.py create <run> <title> <guides folder with frames.json> <fighter folder> [original's folder] [zoom] --tags=a,b --characters=ryo
       python -X utf8 studio/scripts/studio-run.py pictures <run> <title> <batch.json> [...]   a run of any other pictures, films or sounds: faces, covers, voices
       python -X utf8 studio/scripts/studio-run.py send <run> <batch folder/model>     sends pictures, films or sounds that are on this computer
       python -X utf8 studio/scripts/studio-run.py info <run> <file or folder> [...]    says how files were made, for those a machine has sent; send does it itself
       python -X utf8 studio/scripts/studio-run.py find <link or number>               the file a studio link means, on this computer, and Marco's mark on it; or a picture of the bible, by its number there
       python -X utf8 studio/scripts/studio-run.py wishes                              the films he wants on YouTube or TikTok, and the pictures he marked for the bible that aren't in it yet
       python -X utf8 studio/scripts/studio-run.py search <words> [...] [kind=film] [state=accepted]   the files whose name, session, tags, characters or prompt have every word
       python -X utf8 studio/scripts/studio-run.py tag <run> <a,b> [characters] [group ...]   sets the tags of a session, or of some of its groups; "-" for no characters
       python -X utf8 studio/scripts/studio-run.py index <run>                         puts a session from before the search in it, or repairs one
       python -X utf8 studio/scripts/studio-run.py token <run> <file>                  writes the rented machine's upload token to a file
       python -X utf8 studio/scripts/studio-run.py marks <run> [out.json]
       python -X utf8 studio/scripts/studio-run.py archive <run> [zip ...]             puts the accepted pictures in the R2 archive, and tells the studio
guides: frames.json may give a drawing's identical copies ("same": [[group, item], ...]); names.json, if there, names moves: {"<number>": "<name>"};
        only.json, if there, lists the only moves to show, for a test: [0, 1000].
zoom: how many of the fighter's pixels one of the original's pixels is (3.7 unless given).
pictures: any batches of bulk.py. A concept is a group ("title", "reference", "reference2"); a model is a variant, shown by its
"label" on every picture. "names" in a concept says what to call a file: {"<model>-<file>": "<name>"}. Batches that share a concept name share the group. Run it before the pod: it also checks the names.
tags, characters: lists in the batch file, such as "tags": ["pulp-fight", "story"], "characters": ["ryo"]. Every file has them; a concept can have its own, [] for none.
Tags are those of jaime's shared/tags.ts only: the studio refuses others. "NO TAGS" means the job isn't finished: add them and run the command again.
Needs STUDIO_SECRET (in .env, the same as jaime's). STUDIO_URL chooses another site, such as http://127.0.0.1:8788.
info: the recipe comes from made.py. A file is known by its bytes, so its name here doesn't matter. "NO RECIPE" means that nothing says how it was made: fix that.
archive: only the accepted pictures that aren't archived yet, as images/studio/<run>/<hash>.zip. A zip given here is one that is already in
the archive (its SHA-256 is in r2-manifest.json): pictures found in it, byte for byte, aren't stored twice. Commit r2-manifest.json afterwards.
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
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
from pathlib import Path

import made

ROOT = Path(__file__).resolve().parents[2]
SOUNDS = (".wav", ".mp3", ".ogg", ".flac", ".m4a")
SENT = (".png", ".jpg", ".webp", ".mp4", ".webm", *SOUNDS)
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


def call(method, run, path, scope, body=None, kind="application/json", read=json.load):
    for tries in range(4):
        r = urllib.request.Request(f"{URL}/api/studio/runs/{run}{path}", body, method=method,
                                   headers={"Authorization": f"Bearer {token(scope, run)}", "Content-Type": kind, "User-Agent": "studio-run/1"})
        try:
            with urllib.request.urlopen(r, timeout=60) as a:
                return read(a)
        except urllib.error.HTTPError as e:
            if e.code < 500 or tries == 3:
                try:
                    why = json.load(e).get("message", "")
                except ValueError:
                    why = ""
                sys.exit(f"{method} {path}: HTTP {e.code} {why}")
        except OSError as e:
            if tries == 3:
                sys.exit(f"{method} {path}: {e}")


def send(run, files):
    """files: [(path in the run, bytes)]"""
    with ThreadPoolExecutor(8) as pool:
        new = sum(pool.map(lambda f: call("PUT", run, "/files/" + urllib.parse.quote(f[0]), "add", f[1], "application/octet-stream")["saved"], files))
    print(new, "sent,", len(files) - new, "already there")


def hashes(run):
    """{MD5: the file in the studio}"""
    return {h: f for f, h in call("GET", run, "/hashes", "manage").items()}


def info(run, paths):
    """Tells the studio how these files were made. They are there already."""
    paths = [f for p in map(Path, paths) for f in (sorted(p.rglob("*")) if p.is_dir() else [p]) if f.suffix in SENT]
    with ThreadPoolExecutor(8) as pool:
        there, mine = hashes(run), dict(zip(paths, pool.map(made.md5, paths)))
        todo = {there[h]: p for p, h in mine.items() if h in there}
        recipes = {f: made.recipe(p) for f, p in todo.items()}
        # the takes of a joined film: in this run, or else in another one
        parts = [p for i, _ in recipes.values() for p in i.get("parts", [])]
        where, missing = {h: (run, f) for h, f in there.items()}, {p["md5"] for p in parts} - set(there)
        if missing:
            others = [r["run"] for r in every("/runs") if r["run"] != run]
            for r, found in zip(others, pool.map(hashes, others)):
                where |= {h: (r, found[h]) for h in missing & set(found) if h not in where}
        for p in parts:
            if at := where.get(p.pop("md5")):
                p["run"], p["file"] = at
        pictures = {}
        for i, _ in recipes.values():
            refs = []
            for r in i.get("refs", []):
                if (ROOT / r).is_file() and (ROOT / r).stat().st_size < 10 << 20:  # the most the studio takes
                    data, kind = (ROOT / r).read_bytes(), Path(r).suffix.lower().replace("jpeg", "jpg")
                    pictures[f"refs/{hashlib.sha256(data).hexdigest()[:16]}{kind}"] = data
                    refs.append({"label": Path(r).stem, "file": f"refs/{hashlib.sha256(data).hexdigest()[:16]}{kind}"})
                else:
                    refs.append({"label": Path(r).stem})
            if refs:
                i["refs"] = [{k: v for k, v in r.items() if v} for r in refs]
        list(pool.map(lambda f: call("PUT", run, "/files/" + urllib.parse.quote(f[0]), "add", f[1], "application/octet-stream"), pictures.items()))
        list(pool.map(lambda f: call("PUT", run, "/info/" + urllib.parse.quote(f), "manage", json.dumps(recipes[f][0]).encode()), [f for f in recipes if recipes[f][1]]))
    for f, (_, known) in recipes.items():
        if not known:
            print("NO RECIPE:", todo[f])
    lost = sum("file" not in p for p in parts)
    print(sum(k for _, k in recipes.values()), "recipes sent" + (f", {len(paths) - len(todo)} files aren't in this run" if len(paths) > len(todo) else "") + (f", {lost} parts aren't in the studio, so they have no link" if lost else ""))


def every(path):
    """Asks about all the runs"""
    r = urllib.request.Request(f"{URL}/api/studio{path}", headers={"Authorization": f"Bearer {token('manage', '*')}", "User-Agent": "studio-run/1"})
    with urllib.request.urlopen(r, timeout=60) as a:
        return json.load(a)


def here(run, file, hash):
    """The copies of a studio file on this computer, by their bytes"""
    name = file.rsplit("/", 1)[1]
    return [p for p in (ROOT / "studio").rglob("*" + Path(name).suffix) if name.endswith(p.name) and made.md5(p) == hash]


def bible():
    """The pictures sent to Canva; "studio" is the address in the session "bible"; "from" is the original's, for a copy from another session."""
    return json.loads((ROOT / "studio/canva-library.json").read_text("utf-8"))["pictures"]


def find(link):
    if link.isdigit():  # the number in a caption of the bible, in Canva
        p = next((p for p in bible() if p["number"] == int(link)), None) or sys.exit(f"the bible has no number {link}")
        return print(f"{p['number']} · {p['name']} ({p['folder']}), {p['canva']} in Canva\nstudio/{p['source']}{'' if (ROOT / 'studio' / p['source']).exists() else ' (not on this computer)'}\n{URL + '/studio/' + p['studio'] if 'studio' in p else 'no address in the studio'}")
    m = re.search(r"/studio/([a-z0-9-]+)\?show=([^&#\s]+)", link) or sys.exit("not a link to one file: https://jaime.stream/studio/<run>?show=<group>/<file>")
    run, file = m[1], "tries/" + urllib.parse.unquote(m[2])
    r = call("GET", run, "", "manage")
    if file not in r["tries"]:
        sys.exit(f"{file} isn't in {run} any more")
    group = next((g["title"] for g in r["manifest"].get("groups", []) if g["id"] == file.split("/")[1]), file.split("/")[1])
    mark = next((k for k in r["marks"] if k["item"] == file.replace("tries/", "picture/", 1) or k["pick"] == file), {})
    print(f"{r['manifest']['title']} > {group}: {file}\n{mark.get('verdict') or 'not marked'}{', wanted on YouTube' if mark.get('youtube') else ''}{', wanted on TikTok' if mark.get('tiktok') else ''}{', marked for the bible' if mark.get('bible') else ''}{': ' + mark['note'] if mark.get('note') else ''}")
    print("\n".join(p.relative_to(ROOT).as_posix() for p in here(run, file, call("GET", run, "/hashes", "manage")[file])) or "not on this computer")


def wishes():
    there = {p[k] for p in bible() for k in ("studio", "from") if k in p}
    known = 0
    for w in every("/wishes"):
        if w.get("bible") and f"{w['run']}?show={w['file'].removeprefix('tries/')}" in there:
            known += 1
            if not w["youtube"] and not w["tiktok"]:
                continue
        print(" + ".join(n for n, k in (("YouTube", "youtube"), ("TikTok", "tiktok"), ("For the bible", "bible")) if w.get(k)), f"| {w['verdict'] or 'not marked'} | {URL}/studio/{w['run']}?show={w['file'].removeprefix('tries/')}", f"| {w['note']}" if w["note"] else "")
    print(known, "marked pictures are in the bible already, so they aren't listed")


def search(*words):
    given = dict(w.split("=", 1) for w in words if w.startswith(("kind=", "state=")))
    q = " ".join(w for w in words if not w.startswith(("kind=", "state=")))
    r = every("/search?" + urllib.parse.urlencode({"q": q, "limit": 50, **given}))
    for f in r["files"]:
        print(f"{f['state']}{', for the bible' if f['bible'] else ''} | {f['kind']} | {f['name']} | {f['runTitle']} | {', '.join(f['characters'] + f['tags'])} | {URL}/studio/{f['run']}?show={f['file'].removeprefix('tries/')}")
    print(f"{r['total']} found" + (f", the first {len(r['files'])} shown: add a word" if r["total"] > len(r["files"]) else ""))


def listed(text):
    return [w for w in text.split(",") if w and w != "-"]


def put_manifest(run, m):
    """Sends it, and says which groups have no tags"""
    call("PUT", run, "/manifest", "manage", json.dumps(m).encode())
    if bare := [] if m.get("tags") else [g["id"] for g in m.get("groups", []) if not g.get("tags")]:
        print("NO TAGS:", run, "(" + ", ".join(bare) + ")")
    elif not m.get("tags") and not m.get("groups"):
        print("NO TAGS:", run)


def index(run):
    r = call("PUT", run, "", "manage", b"")
    print(r["files"], "files are in the search,", r["recipes"], "old recipes moved")


def tag(run, tags, characters="-", *groups):
    m = call("GET", run, "", "manage")["manifest"]
    known = {g["id"]: g for g in m.get("groups", [])}
    if wrong := [g for g in groups if g not in known]:
        sys.exit(f"{run} has no group {', '.join(wrong)}: it has {', '.join(known) or 'none'}")
    for x in [known[g] for g in groups] or [m]:
        x["tags"], x["characters"] = listed(tags), listed(characters)
    put_manifest(run, m)
    index(run)


def png(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def create(run, title, guides, fighter, original=None, zoom=3.7, tags="", characters=""):
    zoom = float(zoom)
    sys.path[:0] = [str(ROOT / "studio/scripts"), str(ROOT.parent / "jaime/research/ikemen")]
    from character import Character
    import ikemen_sff
    frames = json.loads((Path(guides) / "frames.json").read_text("utf-8"))
    by = {tuple(f["sprite"]): n for n, f in frames.items()}
    shows = by | {tuple(k): n for n, f in frames.items() for k in f.get("same", [])}  # identical copies are shown with the same drawing
    names = json.loads(p.read_text("utf-8")) if (p := Path(guides) / "names.json").is_file() else {}
    names = NAMES | {int(a): name for a, name in names.items()}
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
    only = json.loads(p.read_text("utf-8")) if (p := Path(guides) / "only.json").is_file() else None
    for a, shown in her.actions.items():
        if only and a not in only:
            continue
        used = [{"drawing": shows[f["sprite"]], "ticks": f["ticks"] if f["ticks"] > 0 else 30, "x": round(f["offset"][0] * zoom), "y": round(f["offset"][1] * zoom)}
                for f in shown if f["sprite"] in shows]
        if used and (key := json.dumps(used)) not in seen:
            seen.add(key)
            left = len(shown) - len(used)
            moves.append({"id": str(a), "title": f"{names[a]} ({a})" if a in names else f"Move {a}", "frames": used,
                          "note": f"{left} of its frames are effects or repeated drawings that aren't part of this run." if left else ""})
    first = [0, 20, 21, 10, 11, 200, 240, 1600]
    moves.sort(key=lambda m: (first.index(int(m["id"])) if int(m["id"]) in first else 99, int(m["id"])))
    drawings = [{"id": n, "label": ",".join(map(str, f["sprite"])), "axis": f["axis"], "scale": f["scale"], "refs": refs[n]} for n, f in frames.items()]
    shown = {f["drawing"] for m in moves for f in m["frames"]}
    if rest := [d["id"] for d in drawings if d["id"] not in shown]:  # nothing may be left out of the review
        moves.append({"id": "rest", "title": "Drawings in no move", "note": "", "frames": [{"drawing": n, "ticks": 20} for n in rest]})
    send(run, files)
    put_manifest(run, {"title": title, "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                       "tags": listed(tags), "characters": listed(characters), "drawings": drawings, "moves": moves})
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
            g = groups.setdefault(c, {"id": c, "title": concept.get("title", c), "note": "", "refs": [], "variants": [], "names": {}})
            g["names"] |= concept.get("names", {})
            for key in ("tags", "characters"):
                g[key] = list(dict.fromkeys([*g.get(key, []), *concept.get(key, b.get(key, []))]))
            g["note"] = " ".join(filter(None, [g["note"], b["note"] if b.get("note") and b["note"] not in g["note"] else "", concept.get("note")]))
            for key, label in (("reference", "Reference"), ("reference2", "Reference 2")):
                if r := concept.get(key) or (b.get(key) if key == "reference" else None):
                    data, kind = (ROOT / r).read_bytes(), Path(r).suffix.lower().replace("jpeg", "jpg")
                    if kind not in (".png", ".jpg", ".webp", *SOUNDS):
                        sys.exit(f"{r}: only png, jpg, webp and sounds")
                    file = f"refs/{hashlib.sha256(data).hexdigest()[:16]}{kind}"  # named by its bytes, because a sent picture never changes
                    files[file] = data
                    if file not in [x["file"] for x in g["refs"]]:
                        g["refs"].append({"label": label, "file": file})
            for m, model in b["models"].items():
                if named("model", m) in [v["id"] for v in g["variants"]]:
                    sys.exit(f"model '{m}' is in two batches of the concept '{c}': rename one")
                g["variants"].append({"id": m, "label": model.get("label", m)})
    send(run, list(files.items()))
    put_manifest(run, {"kind": "pictures", "title": title, "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                       "drawings": [], "moves": [], "groups": list(groups.values())})
    print(len(groups), "groups,", sum(len(g["variants"]) for g in groups.values()), "variants ->", f"{URL}/studio/{run}")


def archive(run, *zips):
    r2 = import_module("archive-r2")
    known = {o["sha256"]: key for key, o in r2.load()["objects"].items()}
    have = {}  # a picture's hash: the archived object it is in
    for z in zips:
        key = known.get(r2.sha256(z)) or sys.exit(f"{z} isn't in r2-manifest.json: not archived")
        with zipfile.ZipFile(z) as f:
            have |= {hashlib.sha256(f.read(n)).hexdigest(): key for n in f.namelist()}
    todo = call("GET", run, "/clearing", "manage")["unarchived"]
    if not todo:
        return print("every accepted picture is archived already")
    with ThreadPoolExecutor(8) as pool:
        data = dict(zip(todo, pool.map(lambda f: call("GET", run, "/files/" + urllib.parse.quote(f), "manage", read=lambda a: a.read()), todo)))
    where = {f: have.get(hashlib.sha256(d).hexdigest()) for f, d in data.items()}
    parts, size = [[]], 0
    for f in sorted(f for f, key in where.items() if not key):
        if parts[-1] and size + len(data[f]) > 250_000_000:  # wrangler's limit is a little over 300 MB
            parts.append([])
            size = 0
        parts[-1].append(f)
        size += len(data[f])
    with tempfile.TemporaryDirectory() as tmp:
        for part in filter(None, parts):
            z = Path(tmp) / "pictures.zip"
            with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as out:
                for f in part:  # fixed dates: the same pictures always give the same file
                    out.writestr(zipfile.ZipInfo(f, (1980, 1, 1, 0, 0, 0)), data[f])
            key = f"images/studio/{run}/{r2.sha256(z)[:16]}.zip"
            print(r2.archive(key, z))
            where |= dict.fromkeys(part, key)
    call("PUT", run, "/archived", "manage", json.dumps({"files": todo, "keys": sorted(set(where.values()))}).encode())
    print(len(todo), "accepted pictures are in the archive:", ", ".join(sorted(set(where.values()))))


def main():
    if sys.argv[1:] == ["wishes"]:
        return wishes()
    if sys.argv[1:2] == ["search"]:
        return search(*sys.argv[2:])
    what, run, *rest = sys.argv[1:]
    if what == "find":
        find(run)
    elif what == "info":
        info(run, rest)
    elif what == "create":
        flags = dict(a[2:].split("=", 1) for a in rest if a.startswith(("--tags=", "--characters=")))
        create(run, *(a for a in rest if not a.startswith(("--tags=", "--characters="))), **flags)
    elif what == "tag":
        tag(run, *rest)
    elif what == "index":
        index(run)
    elif what == "pictures":
        pictures(run, *rest)
    elif what == "send":
        folder = Path(rest[0])
        send(run, [(f"tries/{f.parent.name.removeprefix('frame-')}/{folder.name}-{f.name}", f.read_bytes()) for f in sorted(folder.glob("*/*")) if f.suffix in SENT])
        info(run, [folder])
    elif what == "token":
        Path(rest[0]).write_text(token("add", run), "utf-8")
    elif what == "archive":
        archive(run, *rest)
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
