"""Draws a batch with MiniMax H3 Image on the laptop, in the ComfyUI already open at 127.0.0.1:8199 (~/pub/comfyui-0.45/start.cmd), and sends each picture to its studio run.
Usage: python -X utf8 studio/scripts/local-batch.py <batch.json> <studio run> [concept ...] [--tries 4] [--after script.py]     --after: runs "script.py cut <concept> <try>" on each picture, in place of sending it; what is already drawn is skipped, so it can be started again
The second try of a shot follows the first, because ComfyUI remembers the words and pictures it has read. Stops when the laptop's memory runs out."""
import ctypes, json, shutil, subprocess, sys, time, urllib.request
from pathlib import Path
from PIL import Image
import made
ROOT = Path(__file__).resolve().parents[2]; C = Path.home() / "pub/comfyui-0.45"; U = "http://127.0.0.1:8199"
tries = int(sys.argv.pop(sys.argv.index("--tries") + 1)) if "--tries" in sys.argv else 0; sys.argv = [x for x in sys.argv if x != "--tries"]
after = sys.argv.pop(sys.argv.index("--after") + 1) if "--after" in sys.argv else ""; sys.argv = [x for x in sys.argv if x != "--after"]
b = json.loads(Path(sys.argv[1]).read_text("utf-8")); run, only = sys.argv[2], sys.argv[3:]; model = next(iter(b["models"])); out = ROOT / "studio/outputs" / b["name"] / model
flow = json.loads((ROOT / b["workflow"]).read_text("utf-8"))
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)                    # keep the laptop awake
class MEM(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ("total", "free", "tp", "ap", "tv", "av", "ae")]
def free_ram():
    m = MEM(); m.n = ctypes.sizeof(MEM); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.free / 2**30
def call(path, data=None):
    with urllib.request.urlopen(urllib.request.Request(U + path, None if data is None else json.dumps(data).encode(), {"Content-Type": "application/json"}), timeout=60) as r: return json.loads(r.read() or b"{}")
def draw(name, c, n):
    dest = out / name / f"{n}.png"
    if dest.exists(): return
    g = json.loads(json.dumps(flow)); refs = [c[k] for k in ("reference", "reference2", "reference3") if k in c]; w = g["5"]["inputs"]
    for i, node in enumerate(("4", "10", "12"), 1):
        if i <= len(refs):
            f = refs[i - 1].replace("/", "-"); shutil.copy(ROOT / refs[i - 1], C / "input" / f); g[node]["inputs"]["image"] = f
        elif node in g: del g[node], w[f"images.image_{i}"]
    if "char_lora_strength" in b["models"][model]: g["11"]["inputs"]["strength_model"] = b["models"][model]["char_lora_strength"]
    w.update(prompt=c["text"], width=b["width"], height=b["height"]); seed = b["seed_base"] + 100 * list(b["concepts"]).index(name) + n
    g["7"]["inputs"].update(seed=seed, steps=b["steps"], cfg=1.0, sampler_name=b["sampler"], scheduler=b["scheduler"]); g["9"]["inputs"]["filename_prefix"] = f"{run}/{name}"
    start, low, since, began = time.time(), 99, None, None; pid = call("/prompt", {"prompt": g})["prompt_id"]
    while True:
        time.sleep(3); f = free_ram(); low = min(low, f); since = (since or time.time()) if f < .4 else None
        try: began = began or (time.time() if any(x[1] == pid for x in call("/queue")["queue_running"]) else None)   # waiting behind another drawing doesn't count
        except OSError: pass
        if began and time.time() - began > 720: call("/interrupt", {"prompt_id": pid}); raise SystemExit(f"STOPPED: {name} {n} took more than 12 minutes, so it was stuck")
        if since and time.time() - since > 10: call("/interrupt", {"prompt_id": pid}); raise SystemExit("STOPPED: the laptop's memory ran out")
        try: h = call("/history/" + pid)
        except OSError: continue                                               # busy
        if pid in h: break
    img = [i for o in h[pid]["outputs"].values() for i in o.get("images", [])]
    print(json.dumps({"shot": name, "try": n, "seed": seed, "refs": len(refs), "seconds": round(time.time() - start), "ram_free_lowest": round(low, 1), "status": h[pid]["status"]["status_str"]}), flush=True)
    if not img: print([m[1].get("exception_message", "")[:300] for m in h[pid]["status"]["messages"] if m[0] == "execution_error"], flush=True); return
    dest.parent.mkdir(parents=True, exist_ok=True); shutil.copy(C / "output" / img[0]["subfolder"] / img[0]["filename"], dest); Image.open(dest).verify()
    made.note(dest, refs=[ROOT / r for r in refs], meta={"Time": f"{time.time() - start:.0f} s", "Made on": "laptop"})
    r = subprocess.run([sys.executable, "-X", "utf8", *([str(ROOT / after), "cut", name, str(n)] if after else [str(ROOT / "studio/scripts/studio-run.py"), "send", run, str(out)])], capture_output=True, text=True, encoding="utf-8"); print("  ", ((r.stdout if not r.returncode else "") or r.stderr).strip()[-400 if after else -120:], flush=True)
q = call("/queue")
if not q["queue_running"] and not q["queue_pending"]: call("/free", {"unload_models": True, "free_memory": True}); time.sleep(8)   # models kept from an earlier job can fill the memory
for name, c in b["concepts"].items():
    if not only or name in only:
        for n in range(1, (tries or b["batches_per_cell"]) + 1): draw(name, json.loads(Path(sys.argv[1]).read_text("utf-8"))["concepts"][name], n)   # read again: the words may have been corrected since the start
print("ALL DONE", flush=True)
