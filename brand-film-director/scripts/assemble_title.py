"""Reusable photo-tile typography / transparent logo assembly proof. Silent, no external assets needed."""
import argparse, math, os, pathlib, random, subprocess
import numpy as np
import skia
def rgb(hex_,alpha=255):
    n=int(hex_.lstrip('#'),16);return skia.ColorSetARGB(int(alpha),(n>>16)&255,(n>>8)&255,n&255)
def ease(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def rect(x,y,w,h):return skia.Rect.MakeXYWH(float(x),float(y),float(w),float(h))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--text',default='CREATE');p.add_argument('--mask',type=pathlib.Path,help='Transparent PNG/SVG-rendered PNG with approved mark')
    p.add_argument('--photos',type=pathlib.Path);p.add_argument('--font');p.add_argument('--output',type=pathlib.Path,required=True)
    p.add_argument('--width',type=int,default=540);p.add_argument('--height',type=int,default=960);p.add_argument('--fps',type=int,default=30)
    p.add_argument('--duration',type=float,default=4);p.add_argument('--accent',default='#E6B17D')
    a=p.parse_args();W,H=a.width,a.height
    if W%2 or H%2 or min(W,H)<128 or a.duration<2.5 or a.fps<1: p.error('Use even dimensions, >=128px, duration >=2.5s and positive fps')
    if a.output.exists():p.error('Output exists; choose a new file name')
    photos=[]
    if a.photos:
        for f in sorted(a.photos.iterdir()):
            if f.suffix.lower() in ('.jpg','.jpeg','.png','.webp'):
                im=skia.Image.open(str(f))
                if im and min(im.width(),im.height())>=80:photos.append(im)
        if not photos:p.error('No usable images')
    sw,sh=900,350
    mask=skia.Surface(sw,sh);mc=mask.getCanvas();mc.clear(0)
    if a.mask:
        im=skia.Image.open(str(a.mask));q=min(sw*.88/im.width(),sh*.85/im.height())
        mc.drawImageRect(im,rect((sw-im.width()*q)/2,(sh-im.height()*q)/2,im.width()*q,im.height()*q))
    else:
        typ=skia.Typeface.MakeFromFile(a.font) if a.font else skia.Typeface.MakeFromName('Arial',skia.FontStyle.Bold())
        font=skia.Font(typ,220);font.setEmbolden(True);bounds=skia.Rect();length=font.measureText(a.text,bounds=bounds)
        if length<=0:p.error('Missing text glyph')
        scale=min(sw*.89/length,sh*.8/max(1,bounds.height()))
        mc.save();mc.translate(sw/2,sh/2);mc.scale(scale,scale)
        mc.drawString(a.text,-length/2,-(bounds.top()+bounds.bottom())/2,font,skia.Paint(Color=skia.ColorWHITE,AntiAlias=True));mc.restore()
    arr=mask.makeImageSnapshot().toarray()[:,:,3]
    yy,xx=np.where(arr>100)
    if not len(xx):p.error('Transparent mask empty')
    left,right,top,bottom=xx.min(),xx.max(),yy.min(),yy.max();span=max(1,right-left+1)
    step=max(9,int(span/58)); pts=[(x,y) for y in range(top,bottom+1,step) for x in range(left,right+1,step) if arr[y,x]>125]
    rng=random.Random(36);rng.shuffle(pts)
    if not pts:p.error('Mark has no sampled points')
    factor=min(W*.86/span,H*.36/max(1,bottom-top+1))
    tile=step*factor
    seeds=[(rng.uniform(-.75,1.75)*W,rng.uniform(.10,.90)*H,rng.uniform(-.9,.9),rng.uniform(.65,1.25)) for _ in pts]
    c=skia.Surface(W,H);cv=c.getCanvas()
    palette=['#455D62','#96A6A0','#C5A279','#D9C6AA','#647C79','#B57C5A']
    paint=skia.Paint(AntiAlias=True);accent=rgb(a.accent)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    enc=subprocess.Popen([os.environ.get('FFMPEG','ffmpeg'),'-v','error','-n','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(a.fps),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(a.output)],stdin=subprocess.PIPE)
    for i in range(round(a.duration*a.fps)):
        t=i/a.fps/a.duration
        cv.clear(rgb('#101D26'))
        # subtle radial gradient, no distracting overlay
        bg=skia.Paint(AntiAlias=True);bg.setShader(skia.GradientShader.MakeRadial((W*.5,H*.5),max(W,H)*.7,[rgb('#263B44'),rgb('#101D26')]))
        cv.drawRect(rect(0,0,W,H),bg)
        for j,((x,y),(sx,sy,bend,depth)) in enumerate(zip(pts,seeds)):
            q=ease((t-.10-(j%13)*.010)/.64);tx=W/2+(x-(left+right)/2)*factor;ty=H/2+(y-(top+bottom)/2)*factor
            px=sx+(tx-sx)*q;py=sy+(ty-sy)*q+math.sin(q*math.pi)*bend*H*.22
            size=tile*(1.95*depth*(1-q)+.94*q);alpha=int(255*(.55+.45*q))
            cv.save();cv.translate(px,py);cv.rotate(bend*32*(1-q))
            if photos:
                im=photos[j%len(photos)];w,h=im.width(),im.height();d=min(w,h);src=rect((w-d)/2,(h-d)/2,d,d);paint.setAlpha(alpha)
                cv.drawImageRect(im,src,rect(-size/2,-size/2,size,size),skia.SamplingOptions(skia.FilterMode.kLinear),paint)
            else:
                paint.setColor(rgb(palette[j%len(palette)],alpha));cv.drawRoundRect(rect(-size/2,-size/2,size,size),max(1,size*.13),max(1,size*.13),paint)
            cv.restore()
        # A restrained hairline indicates the settled title, then holds.
        q=ease((t-.74)/.12);paint.setColor(rgb(a.accent,round(170*q)));cv.drawRect(rect(W*.5-W*.20*q,H*.5+(bottom-top)*factor/2+H*.04,W*.4*q,max(1,H*.0017)),paint)
        enc.stdin.write(c.makeImageSnapshot().toarray().tobytes())
    enc.stdin.close()
    if enc.wait():raise RuntimeError('ffmpeg encode failed')
    print(f'{a.output}: {W}x{H} {a.fps}fps {a.duration}s silent proof')
if __name__=='__main__':main()
