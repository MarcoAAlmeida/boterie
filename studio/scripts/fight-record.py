"""Records one round of Pulp Fight with OBS Studio, picture and sound. The computer plays both sides.

Usage: python studio/scripts/fight-record.py <work folder> <player 1> <player 2> <stage> <out.mp4> [level 1-8, default 6] [--track]
  e.g. python studio/scripts/fight-record.py C:/fights Bootleg Ryo bootleg-alley fight.mp4

Two levels, such as 8,4, give each player their own. --track is for films cut by fight-follow.py: 1920x1080 over the whole screen, and
<out>.json beside the film, with where both fighters are at every tick (60 a second), their moves and life, and the camera. x is from 0 (left edge) to 1 (right).
A magenta square flashes in the top left corner at the first and the last of those ticks, to match the film with the file. Cut the film between the two.

The work folder needs two copies, so that the real ones are never touched:
  obs/   the unpacked OBS-Studio-<version>-Windows-x64.zip (33.1.0 works). It runs in portable mode, with its own settings written here
  game/  a copy of pulp-fight's game folder. The script adds a small mod to it, which says when the round starts and ends
The game opens on the screen and is heard. It must not be minimised, and no picture render may run meanwhile: the game would hang.
OBS copies the window with Windows' own capture. Its game capture gives a black picture on a laptop where the game and OBS use different graphics chips.
Needs websockets and Pillow. OBS is driven through its WebSocket API: https://github.com/obsproject/obs-websocket
"""
import asyncio
import base64
import ctypes as c
import hashlib
import io
import json
import re
import secrets
import shutil
import subprocess
import sys
import time
from ctypes import wintypes as w
from pathlib import Path

import websockets
from PIL import Image

PORT, PASSWORD = 4466, secrets.token_urlsafe(18)
MOD = """local said, over = {}, 0
local going, ticks, track = false, 0, TRACK and io.open("track.csv", "w")
local function mark(s) if not said[s] then said[s] = true local f = io.open("mark.txt", "a") f:write(s .. "\\n") f:close() end end
hook.add("loop", "record", function()
	mark("start")
	if not going then  -- the recorder writes this file once OBS is recording
		local f = io.open("go.txt", "r")
		if f then f:close() going = true end
	end
	if track and going then
		local function at(n) player(n) return string.format("%.4f,%.4f,%d,%d", screenPosX() / screenWidth(), screenPosY() / screenHeight(), stateNo(), life()) end
		track:write(at(1) .. "," .. at(2) .. string.format(",%.2f\\n", cameraPosX()))
		player(1)
		if ticks == 0 or over == 239 then
			local r = rectNew()
			rectSetLocalcoord(r, 1280, 720)
			rectSetWindow(r, 0, 0, 40, 40)
			rectSetColor(r, 255, 0, 255)
			rectSetAlpha(r, 255, 0)
			rectSetLayerno(r, 2)
			rectUpdate(r)
			rectDraw(r)
		end
		ticks = ticks + 1
	end
	if matchOver() then over = over + 1 end
	if over == 240 then mark("end") if track then track:close() track = nil end end
	if over > 420 then os.exit() end
end)
"""
u = c.WinDLL("user32")


def settings(obs, films, wide, high):
    """A profile and an empty scene for the OBS copy: 60 frames a second, mp4"""
    config = obs / "config/obs-studio"

    def put(name, text):
        (config / name).parent.mkdir(parents=True, exist_ok=True)
        (config / name).write_text(text, encoding="utf-8")
    ini = ("[General]\nFirstRun=true\nEnableAutoUpdates=false\nInfoIncrement=99\n"
           "[Basic]\nProfile=Fight\nProfileDir=Fight\nSceneCollection=Fight\nSceneCollectionFile=Fight\nConfigOnNewProfile=false\n")
    put("global.ini", ini)
    put("user.ini", ini)
    put("basic/profiles/Fight/basic.ini", f"[General]\nName=Fight\n[Output]\nMode=Simple\n[SimpleOutput]\nFilePath={films.as_posix()}\nRecFormat2=hybrid_mp4\n"
        f"RecQuality=Small\nRecEncoder=nvenc\nRecAudioEncoder=aac\nABitrate=192\n[Video]\nBaseCX={wide}\nBaseCY={high}\nOutputCX={wide}\nOutputCY={high}\n"
        "FPSType=0\nFPSCommon=60\n[Audio]\nSampleRate=48000\nChannelSetup=Stereo\n")
    put("basic/scenes/Fight.json", json.dumps({"name": "Fight", "current_scene": "Fight", "current_program_scene": "Fight", "scene_order": [{"name": "Fight"}],
                                               "sources": [{"id": "scene", "name": "Fight", "settings": {"items": []}}], "groups": [], "transitions": []}))
    put("plugin_config/obs-websocket/config.json", json.dumps({"alerts_enabled": False, "auth_required": True, "first_load": False, "server_enabled": True,
                                                               "server_password": PASSWORD, "server_port": PORT}))


def windows(pid):
    """[(handle, title, class, visible)] of a program"""
    found = []

    @c.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def each(h, _):
        p, title, kind = w.DWORD(), c.create_unicode_buffer(300), c.create_unicode_buffer(300)
        u.GetWindowThreadProcessId(w.HWND(h), c.byref(p))
        if p.value == pid:
            u.GetWindowTextW(w.HWND(h), title, 300)
            u.GetClassNameW(w.HWND(h), kind, 300)
            found.append((h, title.value, kind.value, bool(u.IsWindowVisible(w.HWND(h)))))
        return True
    u.EnumWindows(each, 0)
    return found


async def connect():
    for _ in range(60):
        try:
            ws = await websockets.connect(f"ws://127.0.0.1:{PORT}", max_size=None)
            break
        except OSError:
            await asyncio.sleep(.5)
    else:
        sys.exit("OBS did not answer")
    key, sha = json.loads(await ws.recv())["d"]["authentication"], lambda s: base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
    await ws.send(json.dumps({"op": 1, "d": {"rpcVersion": 1, "authentication": sha(sha(PASSWORD + key["salt"]) + key["challenge"]), "eventSubscriptions": 0}}))
    await ws.recv()

    async def ask(kind, **data):
        await ws.send(json.dumps({"op": 6, "d": {"requestType": kind, "requestId": "1", "requestData": data}}))
        r = json.loads(await ws.recv())["d"]
        if not r["requestStatus"]["result"]:
            raise RuntimeError(f"{kind}: {r['requestStatus']}")
        return r.get("responseData") or {}
    return ws, ask


async def record(work, one, two, stage, out, levels, track):
    folder, marks = work / "game", work / "game/mark.txt"
    said = lambda: marks.read_text().split() if marks.exists() else []
    marks.unlink(missing_ok=True)
    (folder / "go.txt").unlink(missing_ok=True)
    (folder / "track.csv").unlink(missing_ok=True)  # the game writes over an old one without clearing it
    (folder / "external/mods/zz-record.lua").write_text(MOD.replace("TRACK", str(track).lower()))
    wide, high = (1920, 1080) if track else (1280, 720)
    settings(work / "obs", work, wide, high)
    ini = folder / "save/config.ini"
    text = ini.read_text("utf-8")
    for key, value in (("GameWidth", wide), ("GameHeight", high), ("Borderless", int(track)),
                       ("WindowWidth", 1920 * track), ("WindowHeight", 1082 * track)):  # at exactly 1080 it is exclusive full screen, which OBS films as black
        text = re.sub(rf"(?m)^({key}\s*=).*", rf"\1 {value}", text)
    ini.write_text(text, "utf-8")
    game, ws = None, None
    obs = subprocess.Popen([work / "obs/bin/64bit/obs64.exe", "--portable", "--multi", "--minimize-to-tray", "--disable-updater", "--disable-missing-files-check"],
                           cwd=work / "obs/bin/64bit")
    try:
        ws, ask = await connect()
        for _ in range(40):  # OBS answers before its scene is ready
            try:
                scene = (await ask("GetSceneList"))["currentProgramSceneName"]
                break
            except RuntimeError:
                await asyncio.sleep(.5)
        game = subprocess.Popen([folder / "Ikemen_GO.exe", "-windowed", "-loadmotif", "-p1", f"chars/{one}/{one}.def", "-p2", f"chars/{two}/{two}.def",
                                 "-p1.ai", levels[0], "-p2.ai", levels[-1], "-rounds", "1", "-s", f"stages/{stage}.def"], cwd=folder)
        begin = time.time()

        async def wait(ready, limit, what):
            while not ready():
                if game.poll() is not None or time.time() - begin > limit:
                    raise RuntimeError(what)
                await asyncio.sleep(.03)
        shown = lambda: [x for x in windows(game.pid) if x[3] and x[1]]
        await wait(shown, 60, "the game did not open")
        name = ":".join(x.replace("#", "#22").replace(":", "#3A") for x in (*shown()[0][1:3], "Ikemen_GO.exe"))
        await ask("CreateInput", sceneName=scene, inputName="Picture", inputKind="window_capture",
                  inputSettings={"window": name, "priority": 2, "method": 2, "cursor": False, "client_area": True})
        await ask("CreateInput", sceneName=scene, inputName="Sound", inputKind="wasapi_process_output_capture", inputSettings={"window": name, "priority": 2})
        await wait(lambda: "start" in said(), 90, "the fight took too long to load")
        await ask("StartRecord")
        before = await ask("GetStats")
        await asyncio.sleep(.2)
        (folder / "go.txt").write_text("recording")
        await asyncio.sleep(5)
        shot = (await ask("GetSourceScreenshot", sourceName="Picture", imageFormat="png", imageWidth=160))["imageData"].split(",")[1]
        if max(Image.open(io.BytesIO(base64.b64decode(shot))).convert("L").getextrema()) < 60:
            raise RuntimeError("OBS films a black picture")
        await wait(lambda: "end" in said(), 300, "the round did not end")
        after = await ask("GetStats")
        film = (await ask("StopRecord"))["outputPath"]
        await asyncio.sleep(1.5)
        print("frames skipped:", after["outputSkippedFrames"] - before["outputSkippedFrames"], "of", after["outputTotalFrames"] - before["outputTotalFrames"])
    finally:
        if ws:
            await ws.close()
        if game:
            try:
                game.wait(8)
            except subprocess.TimeoutExpired:
                game.kill()
        for h, title, _, _ in windows(obs.pid):
            if title.startswith("OBS "):
                u.PostMessageW(w.HWND(h), 0x10, 0, 0)  # close, as with the window's X
        try:
            obs.wait(12)
        except subprocess.TimeoutExpired:
            obs.kill()
    shutil.move(film, out)
    if track:
        rows = [[float(v) for v in line.split(",")] for line in (folder / "track.csv").read_text().splitlines()]
        out.with_suffix(".json").write_text(json.dumps({"columns": ["x1", "y1", "state1", "life1", "x2", "y2", "state2", "life2", "camera"], "rows": rows}))
    print(out)


if __name__ == "__main__":
    words = [a for a in sys.argv[1:] if a != "--track"]
    if len(words) < 5:
        sys.exit(__doc__)
    busy = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
    if busy.isdigit() and int(busy) > 50:
        sys.exit(f"The graphics card is {busy}% busy: wait for the render to end")
    asyncio.run(record(Path(words[0]).resolve(), *words[1:4], Path(words[4]).resolve(), (words[5:] or ["6"])[0].split(","), "--track" in sys.argv))
