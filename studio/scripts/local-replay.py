"""Draws a rented picture again with ComfyUI on this laptop, from the recipe stored in the picture itself: same files, words, references, size, seed and steps.
Usage: .venv/Scripts/python.exe -X utf8 replay.py <boterie folder> <name> [<name> ...]     names: k6, k1; add cpu-text to run the text reader on the processor
Starts ComfyUI, sends one picture at a time, stops it at the end. Writes out/B-<name>.png, out/server.log and a line in out/results.jsonl."""
import ctypes, json, shutil, subprocess, sys, threading, time, urllib.request
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent; B = Path(sys.argv[1]); L = B/"studio/outputs/last-fare"; PORT = 8199; U = f"http://127.0.0.1:{PORT}"
EXTRA = [a for a in sys.argv[2:] if a.startswith("-") or a.replace(".", "").isdigit()]; CPU_TEXT = "cpu-text" in sys.argv; NAMES = [a for a in sys.argv[2:] if a not in EXTRA and a != "cpu-text"]      # extra options go to ComfyUI, e.g. --vram-headroom 1.2
PICK = {"k6": "k6_00002_.png", "k1": "k1_00001_.png"}
batch = json.loads((B/"studio/batches/ryo-kurosawa-4.json").read_text("utf-8"))["concepts"]
batch["k6"]["reference2"] = "studio/outputs/last-fare/ryo-kurosawa-0/link/k0/k0_00003_.png"      # K/0.png was still this drawing when round 4 was made
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)                    # keep the laptop awake
class MEM(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ("total", "free", "tp", "ap", "tv", "av", "ae")]
def free_ram():
    m = MEM(); m.n = ctypes.sizeof(MEM); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.free / 2**30
def call(path, data=None):
    with urllib.request.urlopen(urllib.request.Request(U + path, json.dumps(data).encode() if data else None, {"Content-Type": "application/json"}), timeout=60) as r: return json.loads(r.read() or b"{}")
(R/"out").mkdir(exist_ok=True); log = open(R/"out/server.log", "wb")
srv = subprocess.Popen([sys.executable, "-X", "utf8", "main.py", "--listen", "127.0.0.1", "--port", str(PORT), "--disable-auto-launch", "--disable-all-custom-nodes", "--disable-partner-nodes", *EXTRA], cwd=R, stdout=log, stderr=subprocess.STDOUT)
low, peak, low_since, done = 99, 0, None, threading.Event()
def watch():
    global low, peak, low_since
    while not done.wait(2):
        f = free_ram(); low = min(low, f)
        try: peak = max(peak, int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout))
        except ValueError: pass
        low_since = (low_since or time.time()) if f < 0.4 else None           # under 0.4 GB for 10 seconds: stop, before Windows chokes
        if low_since and time.time() - low_since > 10: print("STOPPED: memory ran out", flush=True); srv.kill(); return
threading.Thread(target=watch, daemon=True).start()
try:
    for _ in range(120):
        try: call("/system_stats"); break
        except Exception:
            if srv.poll() is not None: raise SystemExit("ComfyUI did not start, see out/server.log")
            time.sleep(1)
    for k in NAMES:
        out = R/f"out/B-{k}.png"
        if out.exists(): print("already there:", out); continue
        g = json.loads(Image.open(L/"ryo-kurosawa-4/round4"/k/PICK[k]).info["prompt"])
        for node, ref in (("4", "reference"), ("10", "reference2"), ("12", "reference3")): shutil.copy(B/batch[k][ref], R/"input"/g[node]["inputs"]["image"])
        if CPU_TEXT: g["2"]["inputs"]["device"] = "cpu"
        g["9"]["inputs"]["filename_prefix"] = "B-" + k; low, peak, start = 99, 0, time.time()
        pid = call("/prompt", {"prompt": g})["prompt_id"]; print("sent", k, flush=True)
        while True:
            time.sleep(3)
            if srv.poll() is not None: raise SystemExit("ComfyUI ended, see out/server.log")
            try: h = call("/history/" + pid)
            except Exception: continue                                        # busy
            if pid in h: break
        h = h[pid]; img = [i for n in h["outputs"].values() for i in n.get("images", [])]
        row = {"job": "B-" + k, "status": h["status"]["status_str"], "seconds": round(time.time() - start, 1), "options": EXTRA + ["cpu-text"] * CPU_TEXT, "peak_mib": peak, "ram_free_lowest": round(low, 1), "seed": g["7"]["inputs"]["seed"]}
        if img: shutil.copy(R/"output"/img[0]["subfolder"]/img[0]["filename"], out)
        with open(R/"out/results.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)
        if not img: print([m[1].get("exception_message", "")[:300] for m in h["status"]["messages"] if m[0] == "execution_error"]); break
finally:
    done.set(); srv.kill()
