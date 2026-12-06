"""Builds a local HTML review page for one or more batches, so picks can be made in a browser.

Usage: python studio/scripts/review-page.py <out.html> <batch.json> [<batch.json> ...]
Each batch becomes a section; each concept a row of numbered thumbnails (#1..#n, the same
numbers used in chat). Click a thumbnail to open the full image. Image paths are relative,
so keep <out.html> under studio/outputs/.
"""
import html
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    out = Path(sys.argv[1]).resolve()
    parts = []
    for bf in sys.argv[2:]:
        b = json.load(open(bf, encoding="utf8"))
        bdir = ROOT / "studio" / "outputs" / b["name"]
        parts.append(f"<h2>{html.escape(b['name'])}</h2><p class=note>{html.escape(b.get('note', ''))}</p>")
        for concept in b["concepts"]:
            imgs = sorted(bdir.glob(f"*/{concept}/*.png"))
            if not imgs:
                continue
            cells = "".join(
                f"<a href='{html.escape(os.path.relpath(p, out.parent).replace(os.sep, '/'))}' target=_blank>"
                f"<img loading=lazy src='{html.escape(os.path.relpath(p, out.parent).replace(os.sep, '/'))}'>"
                f"<span>#{i}</span></a>"
                for i, p in enumerate(imgs, 1)
            )
            parts.append(f"<section><h3>{html.escape(concept)}</h3><div class=row>{cells}</div></section>")
    page = f"""<!doctype html><meta charset=utf-8><title>{html.escape(out.stem)}</title>
<style>
body{{font-family:system-ui,sans-serif;background:#1b1916;color:#eee;margin:1.5rem}}
h2{{color:#f2b705;margin-top:2rem}} .note{{opacity:.7}} h3{{margin:.8rem 0 .3rem;font-weight:600}}
.row{{display:flex;gap:.6rem;flex-wrap:wrap}}
.row a{{position:relative;display:block}}
.row img{{height:300px;border:2px solid #333;background:#ddd}}
.row a:hover img{{border-color:#f2b705}}
.row span{{position:absolute;left:6px;top:6px;background:#000c;padding:2px 8px;font-weight:700}}
</style>
<h1>{html.escape(out.stem)}</h1>
{''.join(parts)}
"""
    out.write_text(page, encoding="utf8")
    print(out)


main()
