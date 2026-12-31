"""How a picture, film or sound was made: its recipe, for the studio's info window. studio-run.py sends it with every file.

ComfyUI writes the recipe inside its pictures, clips and sounds; recipe() reads it there. Anything else has to say it, once the file is finished:
    import made
    made.note("film.mp4", parts=[("take/s1.mp4", "Shot 1", "5.0 s"), "take/s2.mp4"])     a film: what it is joined from, in order
    made.note("voice.wav", prompt="...", resources=[("Qwen3-TTS", "checkpoint")], refs=["voice.wav"], meta={"Seed": 7})
    made.note("small.mp4", copy_of="film.mp4")                                           the same film, smaller
note() also keeps the script that runs, its text and its commit. film-join.py and local-batch.py call it already.
Notes are in studio/outputs/.made/, named by the file's MD5: a file can be moved or renamed, but one that is changed needs a new note.
"""
import hashlib
import json
import subprocess
import sys
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOTES = ROOT / "studio/outputs/.made"
MOVING, SOUNDS = (".mp4", ".webm"), (".wav", ".mp3", ".ogg", ".flac", ".m4a")
MODELS = {"unet_name": "checkpoint", "ckpt_name": "checkpoint", "lora_name": "lora", "control_net_name": "controlnet", "clip_name": "text encoder", "vae_name": "vae"}
META = {"Seed": ("seed", "noise_seed"), "Steps": ("steps",), "CFG": ("cfg",), "Sampler": ("sampler_name",), "Scheduler": ("scheduler",), "Denoise": ("denoise",)}


def md5(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "md5").hexdigest()


def short(path):
    p = Path(path).resolve()
    return p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else p.name


def script():
    """The script that is running, its text and its commit"""
    p = Path(sys.argv[0]).resolve()
    if p.suffix not in (".py", ".sh") or not p.is_file() or not p.is_relative_to(ROOT):
        return None
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a, "--", str(p)], capture_output=True, text=True).stdout.strip()
    commit = git("log", "-1", "--format=%h")
    return {"path": short(p), "commit": (commit + (", changed since" if git("status", "--porcelain") else "")) if commit else "not yet", "text": p.read_text("utf-8")[:150_000]}


def note(out, parts=(), copy_of=None, resources=(), refs=(), meta=None, **texts):
    """texts: prompt, negative, workflow. resources: (name, type[, strength]). parts: a path, or (path, label[, note])."""
    made = {k: v for k, v in texts.items() if v}
    if copy_of:
        made["copy_of"] = {"md5": md5(copy_of), "label": Path(copy_of).name}
    if parts:
        made["parts"] = [{"label": p[1] or label(p[0]), "md5": md5(p[0]), **({"note": p[2]} if p[2] else {})} for p in ((*([x] if isinstance(x, (str, Path)) else x), None, None)[:3] for x in parts)]
    if resources:
        made["resources"] = [{"name": r[0], "type": r[1], **({"strength": r[2]} if len(r) > 2 else {})} for r in resources]
    if refs:
        made["refs"] = [short(r) for r in refs]
    if meta:
        made["meta"] = [{"label": k, "value": str(v)} for k, v in meta.items()]
    if s := script():
        made["source"] = s
    NOTES.mkdir(parents=True, exist_ok=True)
    (NOTES / f"{md5(out)}.json").write_text(json.dumps(made, ensure_ascii=False, indent=1), "utf-8")


def label(path):
    p = Path(path)
    return f"{p.parent.name}/{p.name}"


def noted(hash):
    f = NOTES / f"{hash}.json"
    return json.loads(f.read_text("utf-8")) if f.is_file() else {}


def embedded(path):
    """ComfyUI's graph inside the file, and what the file says of itself"""
    size, kind = {}, Path(path).suffix.lower()
    try:
        if kind in MOVING + SOUNDS:
            import av
            with av.open(str(path)) as c:
                tags = {k.lower(): v for s in [c, *c.streams] for k, v in s.metadata.items()}
                if c.streams.video:
                    v = c.streams.video[0]
                    size = {"Size": f"{v.width}×{v.height}", "Frames a second": f"{float(v.average_rate or 0):g}"}
                if c.duration:
                    size["Duration"] = f"{c.duration / av.time_base:.1f} s"
        else:
            from PIL import Image
            with Image.open(path) as im:
                tags, size = im.info, {"Size": f"{im.width}×{im.height}"}
        graph = json.loads(tags.get("prompt") or "{}")
        return {k: n for k, n in graph.items() if isinstance(n, dict) and "class_type" in n} if isinstance(graph, dict) else {}, size
    except (OSError, ValueError, TypeError) as e:
        print(f"{path}: {type(e).__name__}, its recipe can't be read")
        return {}, size


def from_graph(g):
    """The parts of ComfyUI's graph that a person wants to see"""
    def upstream(node, seen):
        if node in g and node not in seen:
            seen.append(node)
            for v in g[node]["inputs"].values():
                if isinstance(v, list) and v:
                    upstream(str(v[0]), seen)
        return seen
    ends = [k for k, n in g.items() if n["class_type"].startswith(("Save", "Preview")) or "filename_prefix" in n["inputs"]] or list(g)
    used = [k for e in ends for k in upstream(e, [])]
    nodes = [(k, g[k]["class_type"], g[k]["inputs"]) for k in dict.fromkeys(used)]

    def words(node):
        """The first written text on the way up; nothing where the way is blanked"""
        for k in upstream(str(node), []):
            if g[k]["class_type"] == "ConditioningZeroOut":
                return ""
            for name in ("prompt", "text", "text_g", "lyrics", "tags"):
                if isinstance(t := g[k]["inputs"].get(name), str) and t.strip():
                    return t.strip()
        return ""
    info, texts = {}, {"prompt": "", "negative": ""}
    for _, _, i in nodes:
        for key, inputs in (("prompt", ("positive", "conditioning")), ("negative", ("negative",))):
            for name in inputs:
                if isinstance(i.get(name), list):
                    texts[key] = texts[key] or words(i[name][0])
    if not texts["prompt"]:
        texts["prompt"] = next((t for k, _, _ in nodes if (t := words(k)) and t != texts["negative"]), "")
    info |= {k: v for k, v in texts.items() if v}
    models = []
    for _, cls, i in nodes:
        for name, value in i.items():
            kind = MODELS.get(name.rstrip("0123456789"))
            if kind and isinstance(value, str):
                strength = i.get("strength_model", i.get("strength")) if kind == "lora" else None
                models.append({"name": Path(value.replace("\\", "/")).stem, "type": kind, **({"strength": strength} if isinstance(strength, (int, float)) else {})})
        if cls == "IPAdapterUnifiedLoader" and isinstance(i.get("preset"), str):
            models.append({"name": i["preset"], "type": "ip-adapter"})
    order = list(dict.fromkeys(MODELS.values())) + ["ip-adapter"]
    info["resources"] = [m for n, m in enumerate(sorted(models, key=lambda m: order.index(m["type"]))) if m not in sorted(models, key=lambda m: order.index(m["type"]))[:n]]
    info["refs"] = list(dict.fromkeys(i["image"] for _, c, i in nodes if c.startswith("LoadImage") and isinstance(i.get("image"), str)))
    meta = {}
    for name, keys in META.items():
        found = [i[k] for _, _, i in nodes for k in keys if isinstance(i.get(k), (int, float, str)) and not isinstance(i.get(k), bool)]
        if found and not (name == "Denoise" and set(found) <= {1, 1.0}):
            meta[name] = " / ".join(dict.fromkeys(f"{x:g}" if isinstance(x, float) else str(x) for x in found))
    info["meta"] = [{"label": k, "value": v} for k, v in meta.items()]
    ends = " ".join(g[e]["class_type"] for e in ends)
    info["workflow"] = f"{'image' if info['refs'] else 'text'} to {'video' if 'Video' in ends or 'VHS' in ends else 'sound' if 'Audio' in ends else 'image'}"
    return {k: v for k, v in info.items() if v}


@cache
def batches():
    found = {}
    for p in (ROOT / "studio/batches").glob("*.json"):
        b = json.loads(p.read_text("utf-8"))
        if isinstance(b, dict) and b.get("name"):
            found[b["name"]] = b
    return found


def concept(path):
    """The batch, model and concept of a file in studio/outputs/<batch>/<model>/<concept>/"""
    p = Path(path).resolve()
    if p.is_relative_to(ROOT / "studio/outputs") and len(at := p.relative_to(ROOT / "studio/outputs").parts) > 3:
        b = batches().get("/".join(at[:-3]), {})
        m, c = (b.get("models") or {}).get(at[-3]), (b.get("concepts") or {}).get(at[-2])
        if isinstance(c, dict):
            return b, m or {}, c
    return {}, {}, {}


def recipe(path):
    """Everything known about one file. "refs" are paths in the repo, or plain names; "parts" have an MD5 for studio-run.py to link."""
    graph, size = embedded(path)
    info, said = from_graph(graph) if graph else {}, noted(md5(path))
    if "copy_of" in said:
        first = noted(said["copy_of"]["md5"])
        said = {**first, **{k: v for k, v in said.items() if k != "source" or "source" not in first}}
        said.setdefault("parts", [{"label": said["copy_of"]["label"], "md5": said["copy_of"]["md5"], "note": "the full-quality film"}])
        said.pop("copy_of")
    b, m, c = concept(path)
    given = [c[k] for k in ("reference", "reference2", "reference3") if c.get(k)] or ([b["reference"]] if b.get("reference") else [])
    if not info and not said and c.get("text"):  # drawn without ComfyUI, or its recipe was lost: what the batch asked for
        info = {"prompt": c["text"], "refs": given, "meta": [{"label": k, "value": str(v)} for k, v in (("Steps", b.get("steps")), ("CFG", m.get("cfg")), ("Sampler", b.get("sampler"))) if v is not None]
                + [{"label": "Recipe", "value": "from the batch's plan"}]}
        if m.get("ckpt", "-") != "-":
            info["resources"] = [{"name": Path(m["ckpt"]).stem, "type": "checkpoint"}]
    # a reference has another name on the machine that drew it: "studio-…-face.png", or only "face.png"
    whole = lambda name: next((g for g in given if g == name or name.endswith(Path(g).name)), name)
    known = bool(info or said)
    meta = {x["label"]: x["value"] for x in info.pop("meta", []) + said.pop("meta", [])}
    info |= said
    if "refs" in info:
        info["refs"] = list(dict.fromkeys(map(whole, info["refs"])))
    info["meta"] = [{"label": k, "value": v} for k, v in {**meta, **size}.items()]
    return info, known


if __name__ == "__main__":
    for a in sys.argv[1:]:
        i, known = recipe(a)
        print(json.dumps(i | ({"source": {**i["source"], "text": "…"}} if "source" in i else {}), ensure_ascii=False, indent=1) if known else f"NO RECIPE: {a}")
