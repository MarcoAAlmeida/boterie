"""Draws the black uniforms test for Ryo vs Ryo (five moves, and a mock-up on the warehouse stage). Local, no GPU."""
import importlib.util
from pathlib import Path
from PIL import Image
s=importlib.util.spec_from_file_location('r','studio/scripts/ryo-uniform-test.py'); r=importlib.util.module_from_spec(s); s.loader.exec_module(r)
looks={'near-black':((8,8,10),(74,73,74)),'black':((4,4,6),(48,48,52))}
O=Path('studio/outputs/last-fare/ryo-uniform-black')
bg0=Image.open('studio/characters/ryo/art/warehouse.png').convert('RGB')
for n,h in looks.items():
    s=Image.new('RGB',(2050,1300),(95,105,125))
    for i,k in enumerate([(0,3),(200,2),(1000,7),(1100,5),(5070,10)]):
        for y,im in ((15,r.sp[k][0].convert('RGBA')),(660,r.recolour(r.sp[k][0],h))):
            im.thumbnail((400,620)); s.paste(im,(i*410+5,y),im)
    d=O/n/'five-moves'; d.mkdir(parents=True,exist_ok=True); s.save(d/'five-moves_00001_.png')
    W=1920; bg=bg0.resize((W,bg0.height*W//bg0.width)); H=bg.height
    sc=.62*H/r.sp[0,3][0].height
    def put(im,x,flip):
        im=im.convert('RGBA').resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
        if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
        bg.paste(im,(x-im.width//2,int(H*.93)-im.height),im)
    put(r.sp[200,2][0],620,False); put(r.recolour(r.sp[0,3][0],h),1240,True)
    d=O/n/'on-stage'; d.mkdir(parents=True,exist_ok=True); bg.save(d/'on-stage_00001_.png')
