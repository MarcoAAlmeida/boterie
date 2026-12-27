"""The review page Marco uses: accept or reject every image, write feedback, copy everything back into the chat.

Usage: python -X utf8 studio/scripts/feedback-page.py <out.html> <batch.json | picks folder> [...]
Keep <out.html> under studio/outputs/. Each batch is a section (A, B...), each concept a row (A1, A2...), each image
a code (A1.1, A1.2...). Click an image to see it large; there the arrow keys move, A accepts, R rejects.
A batch with "show_reference": true shows each concept's reference picture first. A concept's optional "title" is its heading;
a batch with "rows_by_model": true gets one row per model entry, labelled with the entry's "label" (a LoRA strength...).
Its optional "skip" lists tries to leave out (1, 2...), for the ones that are plainly broken.
If the reference has a <name>.anim.json beside it (see mature-guides.py), the row starts with the original: its
sprites as stills, in the same layout as the tries, and moving below. Then come all the frames of the full move. Every try moves in
step with the original, and has buttons 1 to 4 to mark the frames whose pose is wrong. Enlarged, a try has the original beside it.
Marks and notes stay in the browser (localStorage, by page name): give a new round a new file name.
"Copy all" gives one line per marked image or noted row, and says how many are still unmarked.
"""
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

HTML = """<!doctype html><html lang="en"><meta charset="utf-8"><title>__TITLE__</title><style>
body{background:#1e1e24;color:#eee;font:15px system-ui,sans-serif;margin:0 20px 80px}
#bar{position:sticky;top:0;background:#1e1e24;padding:12px 0;border-bottom:1px solid #555;z-index:2;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
button{background:#33333d;color:#eee;border:1px solid #666;border-radius:5px;padding:6px 12px;font:inherit;cursor:pointer}
#copy{background:#f2b705;color:#000;font-weight:700}
h2{margin:34px 0 4px}h3{margin:22px 0 8px}.note{color:#bbb;margin:0;max-width:80ch}
.row{display:flex;flex-wrap:wrap;gap:12px}.c{background:#28282f;border:3px solid #3a3a44;border-radius:8px;padding:6px;width:250px}
.c img{width:100%;display:block;border-radius:4px;cursor:zoom-in}.c .b{display:flex;gap:6px;margin:6px 0}.c .b button{flex:1}
.c.w{width:400px}.s{position:relative}.s i{position:absolute;font:700 15px system-ui;background:#000b;color:#fff;padding:1px 7px;border-radius:4px;pointer-events:none}
.f{display:flex;gap:6px;align-items:center;margin-top:6px}.f button{padding:3px 12px}.f .bad{background:#d05050;color:#fff}
#big div.p{display:flex;gap:10px;justify-content:center}#big.two img{max-width:47vw}#big img[src=""]{display:none}
.c.yes{border-color:#3fbf5f}.c.yes .y{background:#2c8a45}.c.no{border-color:#d05050}.c.no .n{background:#a83a3a}.c.no img{opacity:.5}
input,textarea{background:#1a1a20;color:#eee;border:1px solid #666;border-radius:5px;padding:6px;font:inherit;width:100%;box-sizing:border-box}
canvas{width:100%;display:block;border-radius:4px;margin-top:6px;background:#c8c8c8}#speed .on{background:#f2b705;color:#000}
.r{max-width:780px;margin-top:8px}#out{height:180px;display:none;margin-top:10px}body.left .c.yes,body.left .c.no,body.left .ref{display:none}
#big{position:fixed;inset:0;background:#000e;display:none;z-index:5;align-items:center;justify-content:center;flex-direction:column;gap:8px}
#big.on{display:flex}#big img{max-width:96vw;max-height:88vh}</style>
<div id="bar"><button id="copy">Copy all</button><button id="left">Show only unmarked</button><b id="count"></b>
<span id="speed" hidden>Speed: <button data-v="1">Game</button> <button data-v="0.5">Half</button> <button data-v="0.2">Slow</button> <button data-v="0">Pause</button></span>
<span>Click an image to enlarge it. There: arrows move, A accepts, R rejects, Esc closes.</span></div>
<textarea id="out" aria-label="Results"></textarea><h1>__TITLE__</h1><main></main>
<div id="big"><div class="p"><img id="orig" src="" alt="Original"><img id="pic" src="" alt=""></div><div id="cap"></div></div><script>
const S=__DATA__,K='feedback:'+location.pathname,M=JSON.parse(localStorage.getItem(K)||'{}'),main=document.querySelector('main'),all=[];
const m=c=>M[c]=M[c]||{},big=document.getElementById('big');let at=0;
const el=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);e.append(...k);return e};
function results(){const o=[];let left=0;for(const s of S)for(const r of s.rows){for(const i of r.images){const v=M[i.code]||{};
const bad=(v.bad||[]).slice().sort().join(', ');if(!v.v)left++;if(v.v||v.note||bad)o.push(i.code+' ('+r.name+'): '+({yes:'ACCEPT',no:'REJECT'}[v.v]||'unmarked')+(bad?' | wrong pose in frame '+bad:'')+(v.note?' | '+v.note:''))}
const n=(M[r.code]||{}).note;if(n)o.push(r.code+' ('+r.name+') whole row | '+n)}
const g=(M.page||{}).note;if(g)o.push('General | '+g);return '__TITLE__\\n'+o.join('\\n')+'\\n'+left+' images not marked'}
function paint(){localStorage.setItem(K,JSON.stringify(M));let y=0,n=0;for(const i of all){const v=(M[i.code]||{}).v;
i.e.classList.toggle('yes',v==='yes');i.e.classList.toggle('no',v==='no');i.e.querySelectorAll('.f button').forEach((b,n)=>b.classList.toggle('bad',((M[i.code]||{}).bad||[]).includes(n+1)));y+=v==='yes';n+=v==='no'}
document.getElementById('count').textContent=y+' accepted, '+n+' rejected, '+(all.length-y-n)+' left'}
function mark(c,v){m(c).v=m(c).v===v?'':v;paint()}
function note(code,text){const q=el('input',{placeholder:text,value:(M[code]||{}).note||''});q.setAttribute('aria-label',text+' '+code);q.oninput=()=>{m(code).note=q.value;paint()};return q}
function sheet(img,four){const d=el('div',{className:'s'},img);if(four)[[0,0],[50,0],[0,50],[50,50]].forEach(([x,y],n)=>{const i=el('i',{textContent:n+1});i.style.left='calc('+x+'% + 5px)';i.style.top='calc('+y+'% + 5px)';d.append(i)});return d}
function wrong(code){const d=el('div',{className:'f'},'Wrong pose in frame:');for(let n=1;n<5;n++){const b=el('button',{textContent:n});b.onclick=()=>{const v=m(code),a=v.bad||[];v.bad=a.includes(n)?a.filter(x=>x!==n):[...a,n];paint()};d.append(b)}return d}
const P=[];let speed=.5,clock=0,last=0;
function player(src,an,full){const c=el('canvas',{width:an.w,height:an.h}),im=new Image();c.setAttribute('role','img');c.setAttribute('aria-label',full?'The full move':'The four frames moving');
const t=full?an.fullTicks:an.cells.map(x=>x.ticks);im.src=src;im.onload=()=>P.push({c,im,an,full,t,sum:t.reduce((a,b)=>a+b),i:-1});return c}
function draw(p){let t=clock%p.sum,i=0;while(t>=p.t[i])t-=p.t[i++];if(i===p.i)return;p.i=i;const g=p.c.getContext('2d'),a=p.an;
if(p.full){g.drawImage(p.im,i*a.w,0,a.w,a.h,0,0,a.w,a.h);return}
const s=p.im.width/1024,k=a.cells[i],m=6;if(!p.bg){g.drawImage(p.im,2,2,1,1,0,0,1,1);const d=g.getImageData(0,0,1,1).data;p.bg='rgb('+d[0]+','+d[1]+','+d[2]+')'}
g.fillStyle=p.bg;g.fillRect(0,0,a.w,a.h);g.drawImage(p.im,(i%2*512+m)*s,((i>>1)*512+m)*s,(512-2*m)*s,(512-2*m)*s,k.dx+m,k.dy+m,512-2*m,512-2*m)}
function tick(now){clock+=Math.min(100,now-last)*.06*speed;last=now;P.forEach(draw);requestAnimationFrame(tick)}
function setSpeed(v){speed=v;document.querySelectorAll('#speed button').forEach(b=>b.classList.toggle('on',+b.dataset.v===v))}
document.querySelectorAll('#speed button').forEach(b=>b.onclick=()=>setSpeed(+b.dataset.v));
function show(i){at=(i+all.length)%all.length;const a=all[at];document.getElementById('pic').src=a.src;document.getElementById('orig').src=a.own||'';big.classList.toggle('two',!!a.own);const v=(M[a.code]||{}).v;
document.getElementById('cap').textContent=a.code+' '+a.name+(v?': '+({yes:'accepted',no:'rejected'}[v]):'');big.classList.add('on')}
for(const s of S){main.append(el('h2',{textContent:s.code+': '+s.name}),el('p',{className:'note',textContent:s.note}));
for(const r of s.rows){const row=el('div',{className:'row'});if(r.ref&&!r.anim)row.append(el('div',{className:'c ref'},el('b',{textContent:'Reference'}),el('img',{src:r.ref,loading:'lazy',alt:'Reference'})));
const four=!!(r.anim&&r.anim.cells.length);if(r.anim){if(four)document.getElementById('speed').hidden=false;
const big1=(src,alt)=>{const g=el('img',{src,alt,loading:'lazy'});g.onclick=()=>open(src);return g};
row.append(el('div',{className:'c w ref'},el('b',{textContent:'Original'}),sheet(big1(r.anim.own,'Original sprites'),four),...(four?[player(r.anim.own,r.anim)]:[])));
if(r.anim.full)row.append(el('div',{className:'c w ref'},el('b',{textContent:'Original, every frame of the move'}),big1(r.anim.stills,'Every frame'),player(r.anim.full,r.anim,true)))}
for(const i of r.images){const k=all.length,p=el('img',{src:i.src,loading:'lazy',alt:i.code+' '+r.name});p.onclick=()=>show(k);if(!r.anim)p.onload=()=>{if(p.naturalWidth>1.6*p.naturalHeight)e.style.width='760px'};
const y=el('button',{className:'y',textContent:'Accept'}),n=el('button',{className:'n',textContent:'Reject'});y.onclick=()=>mark(i.code,'yes');n.onclick=()=>mark(i.code,'no');
const e=el('div',{className:r.anim?'c w':'c'},el('b',{textContent:i.code+(i.tag?' · '+i.tag:'')}),sheet(p,four),...(four?[player(i.src,r.anim),wrong(i.code)]:[]),el('div',{className:'b'},y,n),note(i.code,'Feedback on this image'));all.push({...i,name:r.name,e,own:r.anim&&r.anim.own});row.append(e)}
main.append(el('h3',{textContent:r.code+': '+r.name}),row,el('div',{className:'r'},note(r.code,'Feedback on the whole row')))}}
main.append(el('h2',{textContent:'Anything else'}),el('div',{className:'r'},note('page','General feedback')));
big.onclick=()=>big.classList.remove('on');
onkeydown=e=>{if(!big.classList.contains('on'))return;const k=e.key.toLowerCase();if(k==='escape')big.classList.remove('on');else if(k==='arrowright')show(at+1);
else if(k==='arrowleft')show(at-1);else if(k==='a'||k==='r'){mark(all[at].code,k==='a'?'yes':'no');show(at)}};
document.getElementById('left').onclick=v=>{const on=document.body.classList.toggle('left');v.target.textContent=on?'Show all':'Show only unmarked'};
document.getElementById('copy').onclick=async v=>{const o=document.getElementById('out');o.value=results();o.style.display='block';o.select();
try{await navigator.clipboard.writeText(o.value)}catch(x){document.execCommand('copy')}v.target.textContent='Copied';setTimeout(()=>v.target.textContent='Copy all',1500)};
setSpeed(.5);requestAnimationFrame(tick);paint();</script></html>"""


def main():
    out = Path(sys.argv[1]).resolve()
    def rel(p):
        p = Path(p).resolve()
        if not p.is_relative_to(out.parent.resolve()):  # the local server only reaches the page's own folder
            copy = out.parent / "refs" / f"{p.parent.name}-{p.name}"
            copy.parent.mkdir(exist_ok=True)
            shutil.copyfile(p, copy)
            p = copy.resolve()
        return os.path.relpath(p, out.parent.resolve()).replace(os.sep, "/")

    data = []

    def anim(ref):
        f = ref and ref.with_suffix(".anim.json")
        if not f or not f.is_file():
            return None
        a = json.loads(f.read_text(encoding="utf-8"))
        return {**a, "own": rel(f.parent / a["own"]), "full": a["full"] and rel(f.parent / a["full"]),
                "stills": a["stills"] and rel(f.parent / a["stills"])}

    for n, arg in enumerate(sys.argv[2:]):
        letter = chr(65 + n)
        if Path(arg).is_dir():
            name, about = Path(arg).name, ""
            rows = [(p.stem, None, [p]) for p in sorted(Path(arg).resolve().glob("*.png"))]
        else:
            b = json.loads(Path(arg).read_text(encoding="utf-8"))
            name, about = b["name"].split("/")[-1], b.get("note", "")
            rows = [(c.get("title", k), ROOT / c["reference"] if b.get("show_reference") else None,
                     [p for i, p in enumerate(sorted((ROOT / "studio/outputs" / b["name"]).glob(f"*/{k}/*.png")), 1) if i not in c.get("skip", [])]) for k, c in b["concepts"].items()]
            if b.get("rows_by_model"):  # one row per model entry, headed by its "label" (LoRA strength...), also on every picture
                rows = [(f"{c.get('title', k)}, {m.get('label', mk)}", ROOT / c["reference"] if b.get("show_reference") else None,
                         sorted((ROOT / "studio/outputs" / b["name"] / mk / k).glob("*.png")), m.get("label", mk))
                        for k, c in b["concepts"].items() for mk, m in b["models"].items()]
        rows = [r for r in rows if r[2]]
        data.append({"code": letter, "name": name, "note": about, "rows": [
            {"code": f"{letter}{i}", "name": t, "ref": rel(ref) if ref else "", "anim": anim(ref), "images": [{"code": f"{letter}{i}.{j}", "src": rel(p), "tag": tag[0] if tag else ""} for j, p in enumerate(ps, 1)]}
            for i, (t, ref, ps, *tag) in enumerate(rows, 1)]})
    out.write_text(HTML.replace("__DATA__", json.dumps(data).replace("</", "<\\/")).replace("__TITLE__", out.stem), encoding="utf-8")
    print(sum(len(r["images"]) for s in data for r in s["rows"]), "images ->", out)


if __name__ == "__main__":
    main()
