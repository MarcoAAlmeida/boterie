"""Posts a film on Marco's TikTok as private, or sends it to the inbox as a draft, with our own app in Sandbox mode. Runs locally.

Usage: python -X utf8 studio/scripts/tiktok.py login          opens the browser for Marco to approve the app
       python -X utf8 studio/scripts/tiktok.py post <file> <text file> [cover second]   posts it as "Only you", with the description and hashtags in the
                                                              text file (UTF-8), the AI label, and that moment as its cover
       python -X utf8 studio/scripts/tiktok.py draft <file>   sends only the film to the inbox: TikTok takes no text, label or cover for a draft
       python -X utf8 studio/scripts/tiktok.py status <id>    what became of a draft
Nothing is made public here. post: an app that TikTok hasn't audited can only post as "Only you", and only while the whole account is
private. Marco then makes the account public again, and the post "Everyone". draft: Marco finishes it from the notification in TikTok.
The app needs Login Kit (Desktop, redirect http://127.0.0.1:8902/callback/) and the Content Posting API, with the
Direct Post on, the permissions user.info.basic, video.upload and video.publish, and Marco's account as a target user of the Sandbox.
TikTok's limits: 5 unfinished drafts in 24 hours; the sign-in ends after 180 days without use.
Needs TIKTOK_CLIENT_KEY and TIKTOK_CLIENT_SECRET (in .env). login adds TIKTOK_REFRESH_TOKEN there, and every later run replaces
it, because TikTok changes it each time: so never run two at once. Never print any of them.
"""
import functools
import hashlib
import json
import os
import secrets
import sys
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import requests

import env

API = os.environ.get("TIKTOK_API", "https://open.tiktokapis.com")  # another address only for tests
PORT = 8902
REDIRECT = f"http://127.0.0.1:{PORT}/callback/"
SCOPES = "user.info.basic,video.upload,video.publish"
TYPES = {".mp4": "video/mp4", ".webm": "video/webm", ".mov": "video/quicktime"}
CHUNK, WHOLE = 10_000_000, 64_000_000  # a file up to WHOLE goes in one piece


def keys():
    return {"client_key": env.need("TIKTOK_CLIENT_KEY"), "client_secret": env.need("TIKTOK_CLIENT_SECRET")}


def token(**form):
    r = requests.post(f"{API}/v2/oauth/token/", data={**keys(), **form}, timeout=30)
    t = r.json()
    if "access_token" not in t:
        sys.exit(f"sign-in refused: {t.get('error')}: {t.get('error_description')}")
    env.put("TIKTOK_REFRESH_TOKEN", t["refresh_token"])  # the old one is dead by now
    return t


def login():
    app, state, verifier, got = keys(), secrets.token_urlsafe(24), secrets.token_urlsafe(48), {}

    class Back(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urllib.parse.urlsplit(self.path)
            q = dict(urllib.parse.parse_qsl(url.query))
            ours = url.path == "/callback/" and q.get("state") == state
            if ours:
                got.update(q)
            self.send_response(200 if ours else 404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Done. You can close this tab." if ours else b"Not found")

        def log_message(self, *_):
            pass  # the address has the code in it

    server = HTTPServer(("127.0.0.1", PORT), Back)
    server.timeout = 5
    webbrowser.open("https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode({
        "client_key": app["client_key"], "response_type": "code", "scope": SCOPES, "redirect_uri": REDIRECT, "state": state,
        "code_challenge": hashlib.sha256(verifier.encode()).hexdigest(), "code_challenge_method": "S256"}))  # hex, not base64: TikTok's own way
    print("waiting up to 10 minutes for the approval in the browser", flush=True)
    end = time.time() + 600
    while not got and time.time() < end:
        server.handle_request()
    server.server_close()
    if "code" not in got:
        sys.exit(f"not approved: {got.get('error', 'no answer')} {got.get('error_description', '')}")
    t = token(grant_type="authorization_code", code=got["code"], redirect_uri=REDIRECT, code_verifier=verifier)
    print("signed in, with", t.get("scope"))
    if missing := set(SCOPES.split(",")) - set(t.get("scope", "").split(",")):
        sys.exit(f"but without {', '.join(missing)}: check the app's scopes, then login again")


@functools.cache
def access():
    """An access token lasts 2 hours: more than one run needs."""
    return token(grant_type="refresh_token", refresh_token=env.get("TIKTOK_REFRESH_TOKEN") or sys.exit("not signed in: run login"))["access_token"]


def call(path, body):
    r = requests.post(f"{API}{path}", json=body, headers={"Authorization": f"Bearer {access()}"}, timeout=60)
    try:
        d = r.json()
    except ValueError:
        sys.exit(f"TikTok answered HTTP {r.status_code} without JSON")
    e = d.get("error", {})
    if e.get("code") != "ok":
        sys.exit(f"TikTok refused: HTTP {r.status_code}, {e.get('code')}: {e.get('message')} (log {e.get('log_id')})")
    return d["data"]


def pieces(size):
    """(chunk size, [(first, last), ...]); what is left over goes in the last piece."""
    if size <= WHOLE:
        return size, [(0, size - 1)]
    n = size // CHUNK
    return CHUNK, [(i * CHUNK, size - 1 if i == n - 1 else (i + 1) * CHUNK - 1) for i in range(n)]


def status(publish_id):
    return call("/v2/post/publish/status/fetch/", {"publish_id": publish_id})


def send(file, path, body, done):
    file = Path(file)
    kind = TYPES.get(file.suffix.lower()) or sys.exit("TikTok takes mp4, webm or mov")
    size = file.stat().st_size or sys.exit("the file is empty")
    chunk, parts = pieces(size)
    d = call(path, {**body, "source_info": {
        "source": "FILE_UPLOAD", "video_size": size, "chunk_size": chunk, "total_chunk_count": len(parts)}})
    print("upload", d["publish_id"], flush=True)
    with file.open("rb") as f:
        for first, last in parts:
            r = requests.put(d["upload_url"], data=f.read(last - first + 1), timeout=900,
                             headers={"Content-Type": kind, "Content-Range": f"bytes {first}-{last}/{size}"})
            if r.status_code not in (201, 206):
                sys.exit(f"the upload stopped at byte {first}: HTTP {r.status_code} {r.text[:300]}")
    print(f"sent {size / 1e6:.1f} MB", flush=True)
    for _ in range(40):
        s = status(d["publish_id"])
        if s["status"] == "FAILED":
            sys.exit(f"TikTok failed it: {s.get('fail_reason')}")
        if s["status"] in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE"):
            return print(done)
        time.sleep(float(os.environ.get("TIKTOK_WAIT", 5)))
    print("still processing: ask again with status", d["publish_id"])


def draft(file):
    send(file, "/v2/post/publish/inbox/video/init/", {}, "IN THE INBOX: open TikTok's notification to finish it")


def post(file, text, cover="0"):
    title = Path(text).read_text("utf-8-sig").strip() or sys.exit("the text file is empty")
    if len(title.encode("utf-16-le")) // 2 > 2200:
        sys.exit("the text is over TikTok's 2200 characters")
    me = call("/v2/post/publish/creator_info/query/", {})
    if "SELF_ONLY" not in me["privacy_level_options"]:
        sys.exit(f"TikTok doesn't offer \"Only you\" now, only {me['privacy_level_options']}")
    print("posting as", me.get("creator_username"), flush=True)
    send(file, "/v2/post/publish/video/init/", {"post_info": {
        "title": title, "privacy_level": "SELF_ONLY", "is_aigc": True, "video_cover_timestamp_ms": int(float(cover) * 1000),
        "disable_comment": False, "disable_duet": False, "disable_stitch": False,
        "brand_content_toggle": False, "brand_organic_toggle": False}}, "POSTED as \"Only you\"")


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["login"]:
            login()
        case ["post", file, text, *cover] if len(cover) < 2:
            post(file, text, *cover)
        case ["draft", file]:
            draft(file)
        case ["status", publish_id]:
            print(json.dumps(status(publish_id), indent=1))
        case _:
            sys.exit(__doc__)
