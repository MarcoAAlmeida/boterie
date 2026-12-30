import sys; sys.path.insert(0,'C:/Users/marco/pub/boterie/studio/scripts')
import numpy as np, ikemen_sff
from PIL import Image, ImageDraw
from PIL import ImageFilter as F
from pathlib import Path
sp=ikemen_sff.read(Path('C:/Users/marco/pub/pulp-fight/game/chars/Ryo/Ryo.sff'))
keys=[k for k in sp if k[0]<5900]
print(len(keys), keys[:5], sorted({k[0] for k in keys})[:60])
def recolour(im,hue):
    a=np.asarray(im.convert('RGBA')).astype(float); rgb=a[...,:3]; mx=rgb.max(-1); mn=rgb.min(-1)
    sat=(mx-mn)/np.maximum(mx,1); on=a[...,3]>40
    pic=lambda x: Image.fromarray((x*255).astype('uint8'))
    loose=np.asarray(pic(on&(sat<.42)&(mx>75)).filter(F.MedianFilter(3)))>0
    sure=np.asarray(pic(on&(sat<.36)&(mx>90)&((rgb[...,0]-rgb[...,1])<.09*mx)).filter(F.MedianFilter(9)))>0
    # small bits of cloth (towel tips, wraps, the gap in the sash knot): only the palest, least red pixels may start one
    sure|=np.asarray(pic(on&(sat<.3)&(mx>120)&((rgb[...,0]-rgb[...,1])<.065*mx)).filter(F.MedianFilter(3)))>0
    for _ in range(60):
        grown=(np.asarray(pic(sure).filter(F.MaxFilter(3)))>0)&loose
        if (grown==(sure&loose)).all(): break
        sure=grown
    # a small patch with skin all round it is light on his skin, not cloth
    skin=on&(sat>=.42)&(mx>110)
    left=pic(sure).copy(); keep=sure.copy()
    while True:
        px=np.argwhere(np.asarray(left)==255)
        if not len(px): break
        ImageDraw.floodfill(left,(int(px[0][1]),int(px[0][0])),128)
        one=np.asarray(left)==128
        left.paste(0,mask=pic(one))
        if one.sum()<on.sum()*.01:
            y0,x0=np.maximum(np.argwhere(one).min(0)-6,0); y1,x1=np.argwhere(one).max(0)+7
            cut=one[y0:y1,x0:x1]; ring=(np.asarray(pic(cut).filter(F.MaxFilter(9)))>0)&~cut
            if (skin[y0:y1,x0:x1]&ring).sum()>.6*ring.sum(): keep&=~one
    sure=keep
    m=pic(sure).filter(F.MedianFilter(3))
    lum=(rgb@[.3,.59,.11])/255
    dark,light=np.array(hue[0]),np.array(hue[1])
    t=np.clip((lum-.2)/.75,0,1)[...,None]
    soft=(np.asarray(m.filter(F.GaussianBlur(.8)))/255.)[...,None]
    out=rgb*(1-soft)+(dark*(1-t)+light*t)*soft
    return Image.fromarray(np.dstack([out,a[...,3]]).clip(0,255).astype('uint8'),'RGBA')
if __name__=='__main__':
    want=[]
    for g in (0,20,200,230,1000,1100,800,5000,5070,5110):
        ks=sorted(k for k in keys if k[0]==g)
        if ks: want.append(ks[len(ks)//2])
    print(want)
    sheet=Image.new('RGB',(1800,900),(95,105,125))
    x=y=0
    for i,k in enumerate(want[:10]):
        im=sp[k][0].convert('RGBA'); im.thumbnail((175,430))
        r=recolour(sp[k][0],((14,20,38),(92,112,150))); r.thumbnail((175,430))
        sheet.paste(im,(i*180,10),im); sheet.paste(r,(i*180,450),r)
    sheet.save(sys.argv[1])
