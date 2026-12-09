"""Builds a local HTML review page for one or more batches, so picks can be made in a browser.

Usage: python studio/scripts/review-page.py <out.html> <batch.json | picks folder> [...]
Each batch becomes a section (letter A, B, ...); each concept a numbered row; each image gets a
unique code like B3.2 (batch B, row 3, variation 2). Click an image to pick it (click again to
unpick); the bar at the top lists the picks with a Copy button, to paste back into chat.
The small "full" link opens the full-size image. Image paths are relative, so keep <out.html>
under studio/outputs/.
--thumbs (anywhere in the arguments): a dense thumbnail gallery, folders in a single row, with a
pick counter; for choosing many images at once (e.g. a LoRA dataset).
"""
import html
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    args = [a for a in sys.argv[1:] if a != "--thumbs"]
    thumbs = "--thumbs" in sys.argv
    h = 170 if thumbs else 300
    out = Path(args[0]).resolve()
    parts = []
    for bi, bf in enumerate(args[1:]):
        letter = chr(ord("A") + bi)
        if Path(bf).is_dir():
            # A folder of picks (e.g. studio/storyboard/last-fare): one image per row, in the
            # order its index.html shows them, else alphabetical.
            d = Path(bf).resolve()
            idx = d / "index.html"
            names = re.findall(r'src="([^"]+\.png)"', idx.read_text(encoding="utf8")) if idx.exists() else []
            files = [d / n for n in names] or sorted(d.glob("*.png"))
            parts.append(f"<h2>{letter}: {html.escape(d.name)}</h2>")
            if thumbs:
                cells = ""
                for i, p in enumerate(files, 1):
                    rel = html.escape(os.path.relpath(p, out.parent).replace(os.sep, "/"))
                    code = f"{letter}{i}"
                    cells += (f"<figure data-code='{code}' data-label='{html.escape(p.stem)}'><img loading=lazy src='{rel}' title='{html.escape(p.stem)}'>"
                              f"<span>{code}</span><a class=full href='{rel}' target=_blank>full</a></figure>")
                parts.append(f"<section><div class=row>{cells}</div></section>")
                continue
            for row, p in enumerate(files, 1):
                rel = html.escape(os.path.relpath(p, out.parent).replace(os.sep, "/"))
                code = f"{letter}{row}"
                parts.append(f"<section><h3>{code}: {html.escape(p.stem)}</h3><div class=row>"
                             f"<figure data-code='{code}' data-label='{html.escape(p.stem)}'><img loading=lazy src='{rel}' style='height:420px'>"
                             f"<span>{code}</span><a class=full href='{rel}' target=_blank>full</a></figure></div></section>")
            continue
        b = json.load(open(bf, encoding="utf8"))
        bdir = ROOT / "studio" / "outputs" / b["name"]
        parts.append(f"<h2>{letter}: {html.escape(b['name'])}</h2><p class=note>{html.escape(b.get('note', ''))}</p>")
        row = 0
        for concept in b["concepts"]:
            imgs = sorted(bdir.glob(f"*/{concept}/*.png"))
            if not imgs:
                continue
            row += 1
            cells = ""
            for i, p in enumerate(imgs, 1):
                rel = html.escape(os.path.relpath(p, out.parent).replace(os.sep, "/"))
                code = f"{letter}{row}.{i}"
                cells += (f"<figure data-code='{code}' data-label='{html.escape(concept)} #{i}'>"
                          f"<img loading=lazy src='{rel}'><span>{code}</span>"
                          f"<a class=full href='{rel}' target=_blank>full</a></figure>")
            parts.append(f"<section><h3>{letter}{row}: {html.escape(concept)}</h3><div class=row>{cells}</div></section>")
    page = f"""<!doctype html><meta charset=utf-8><title>{html.escape(out.stem)}</title>
<style>
body{{font-family:system-ui,sans-serif;background:#1b1916;color:#eee;margin:1.5rem}}
h2{{color:#f2b705;margin-top:2rem}} .note{{opacity:.7}} h3{{margin:.8rem 0 .3rem;font-weight:600}}
.row{{display:flex;gap:.6rem;flex-wrap:wrap}}
figure{{position:relative;margin:0;cursor:pointer}}
figure img{{height:{h}px;border:4px solid #333;background:#ddd;display:block}}
figure:hover img{{border-color:#777}}
figure.on img{{border-color:#f2b705;box-shadow:0 0 12px #f2b705}}
figure span{{position:absolute;left:8px;top:8px;background:#000c;padding:2px 8px;font-weight:700;user-select:all}}
figure.on span{{background:#f2b705;color:#000}}
.full{{position:absolute;right:8px;bottom:8px;background:#000c;color:#eee;padding:2px 6px;font-size:.8rem}}
#bar{{position:sticky;top:0;z-index:5;background:#2b2722;border-bottom:3px solid #f2b705;padding:.6rem;display:flex;gap:.6rem;align-items:center}}
#picks{{flex:1;font-family:monospace;min-height:1.2em}}
#bar button{{font:inherit;padding:.3rem .9rem;background:#f2b705;border:0;cursor:pointer;font-weight:700}}
</style>
<div id=bar><b>Picks (<span id=n>0</span>):</b><span id=picks>(click images to pick)</span>
<button id=copy>Copy</button><button id=clear>Clear</button></div>
<h1>{html.escape(out.stem)}</h1>
{''.join(parts)}
<script>
const KEY = "picks:" + location.pathname;
const sel = new Set(JSON.parse(localStorage.getItem(KEY) || "[]"));
const figs = [...document.querySelectorAll("figure")];
const text = () => figs.filter(f => sel.has(f.dataset.code)).map(f => f.dataset.code + " (" + f.dataset.label + ")").join(", ");
function render() {{
  figs.forEach(f => f.classList.toggle("on", sel.has(f.dataset.code)));
  document.getElementById("n").textContent = sel.size;
  document.getElementById("picks").textContent = text() || "(click images to pick)";
  localStorage.setItem(KEY, JSON.stringify([...sel]));
}}
figs.forEach(f => f.addEventListener("click", e => {{
  if (e.target.classList.contains("full")) return;
  const c = f.dataset.code; sel.has(c) ? sel.delete(c) : sel.add(c); render();
}}));
document.getElementById("copy").onclick = async e => {{
  try {{ await navigator.clipboard.writeText(text()); }}
  catch {{ const t = document.createElement("textarea"); t.value = text(); document.body.append(t); t.select(); document.execCommand("copy"); t.remove(); }}
  e.target.textContent = "Copied"; setTimeout(() => e.target.textContent = "Copy", 1200);
}};
document.getElementById("clear").onclick = () => {{ sel.clear(); render(); }};
render();
</script>
"""
    out.write_text(page, encoding="utf8")
    print(out)


main()
