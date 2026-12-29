"""Original, offline pixel-motion banner for the GitHub profile.
Usage: python build_pixel_motion.py --portrait PHOTO --output PATH
The input photo stays private; only a color-graded pixel mosaic is exported.
Requires Pillow, with an existing monospace font. No network, template, or external animation service.
"""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import argparse, hashlib, json, math, random

W,H=960,360
GRID=52
FONT={
'P':('11110','10001','10001','11110','10000','10000','10000'),
'R':('11110','10001','10001','11110','10100','10010','10001'),
'I':('11111','00100','00100','00100','00100','00100','11111'),
'N':('10001','11001','10101','10011','10001','10001','10001'),
'C':('01111','10000','10000','10000','10000','10000','01111'),
'E':('11111','10000','10000','11110','10000','10000','11111'),
'K':('10001','10010','10100','11000','10100','10010','10001'),
'U':('10001','10001','10001','10001','10001','10001','01110'),
'M':('10001','11011','10101','10101','10001','10001','10001'),
'A':('01110','10001','10001','11111','10001','10001','10001')}
THEMES={
'dark':dict(bg='#07140e',panel='#0b2217',edge='#315641',grid='#163526',weak='#1a3e2b',green='#86ce9e',gold='#e8bd67',muted='#96b9a2',text='#f1f5e9',shine='#fbe1a3'),
'light':dict(bg='#f4f5e8',panel='#e9efde',edge='#a0bba2',grid='#dae9d7',weak='#c6dcc6',green='#245c3b',gold='#9a661a',muted='#4c6a55',text='#142a1d',shine='#b9832c')}

def rgb(x):
 return tuple(int(x[i:i+2],16) for i in (1,3,5))
def mix(a,b,t):
 return tuple(round(x+(y-x)*max(0,min(1,t))) for x,y in zip(a,b))
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def font(size,bold=False):
 name='DejaVuSansMono-Bold.ttf' if bold else 'DejaVuSansMono.ttf'
 return ImageFont.truetype(name,size)
F13,F14,F15,F16,F18,F19=font(13),font(14),font(15),font(16,True),font(18,True),font(19,True)

def color_photo(path):
 image=Image.open(path).convert('RGB')
 if image.width>=970 and image.height>=965: image=image.crop((155,150,970,965))
 image=ImageOps.fit(image,(GRID,GRID),method=Image.Resampling.LANCZOS)
 # A controlled emerald/gold treatment, while preserving the actual photograph's contours.
 ramp=[(0,(7,19,13)),(52,(20,64,40)),(106,(69,143,85)),(173,(220,176,91)),(255,(255,240,193))]
 out=[]
 for r,g,b in (image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata()):
  value=round(255*((.2126*r+.7152*g+.0722*b)/255)**.76)
  for (lo,a),(hi,z) in zip(ramp,ramp[1:]):
   if lo<=value<=hi: c=mix(a,z,(value-lo)/(hi-lo));break
  out.append(mix((r,g,b),c,.55))
 return out

def create_cells(colors):
 rng=random.Random(782); p=[]
 for y in range(GRID):
  for x in range(GRID):
   if (x<2 or x>=GRID-2) and (y<2 or y>=GRID-2): continue
   # coherent front moves left-to-right with diagonal variation, instead of random flicker
   start=.22+1.64*(x/(GRID-1))+.42*(y/(GRID-1))+.15*rng.random()
   leave=4.73+.85*((GRID-1-x)/(GRID-1))+.15*y/(GRID-1)
   p.append((37+x*5,53+y*5,3,colors[y*GRID+x],start,leave))
 letters=[]
 for word,y,base,kind in [('PRINCE',90,.65,'gold'),('KUMAR',185,1.38,'green')]:
  for k,ch in enumerate(word):
   for j,row in enumerate(FONT[ch]):
    for i,on in enumerate(row):
     if on=='1':
      x=343+(k*6+i)*14; yy=y+j*12
      start=base+(k*6+i)/36*.86+j*.027
      leave=4.82+(36-k*6-i)/36*.67+j*.012
      letters.append((x,yy,11,kind,start,leave))
 return p,letters

def frame(T,pixels,letters,t,static=False):
 im=Image.new('RGB',(W,H),T['bg']);d=ImageDraw.Draw(im)
 d.rounded_rectangle((1,1,W-2,H-2),radius=16,fill=T['bg'],outline=T['edge'],width=2)
 d.rounded_rectangle((10,10,W-11,42),radius=8,fill=T['panel'])
 for n,col in enumerate((T['gold'],T['green'],T['weak'])):d.rounded_rectangle((23+n*14,21,30+n*14,28),2,fill=col)
 d.text((76,16),'PRINCE KUMAR / ENGINEERING PORTFOLIO',font=F14,fill=T['green'])
 d.text((935,16),'2024–2028',font=F14,fill=T['gold'],anchor='ra')
 d.rounded_rectangle((26,46,307,322),radius=10,fill=T['panel'],outline=T['edge'])
 base=rgb(T['grid']);glow=rgb(T['shine'])
 def drawcell(x,y,size,c,start,leave,is_name=False):
  if static:alpha=1;highlight=0
  else:
   enter=ease((t-start)/.24);exit=ease((leave-t)/.32);alpha=min(enter,exit)
   highlight=(math.sin(math.pi*enter)*.55 if t<start+.24 else 0)*exit
  color=mix(base,mix(c,glow,highlight),alpha)
  d.rounded_rectangle((x,y,x+size,y+size), radius=1 if is_name else 0, fill=color)
 for x,y,s,c,st,le in pixels:drawcell(x,y,s,c,st,le)
 # very subtle structural grid behind the block name
 for x in range(331,932,14):
  for y in range(82,278,12):d.rectangle((x,y,x+2,y+2),fill=T['grid'])
 d.text((343,55),'ELECTRICAL ENGINEERING UNDERGRADUATE',font=F16,fill=T['green'])
 for x,y,s,k,st,le in letters:drawcell(x,y,s,rgb(T[k]),st,le,True)
 line='PLC  /  POWER SYSTEMS  /  EV  /  EMBEDDED'
 n=len(line) if static else min(len(line),max(0,int((t-2.35)*43)))
 if t>=4.65 and not static:n=max(0,int(len(line)*(1-ease((t-4.65)/.7))))
 d.text((343,286),line[:n],font=F16,fill=T['text'])
 if not static and n<len(line) and 2.3<t<5.4:d.rectangle((343+int(d.textlength(line[:n],font=F16)),285,347+int(d.textlength(line[:n],font=F16)),302),fill=T['gold'])
 d.text((343,314),'SANDIP UNIVERSITY  •  B.TECH ELECTRICAL',font=F14,fill=T['muted'])
 d.line((26,335,934,335),fill=T['edge']);d.text((27,341),'AUTOMATION  /  ENERGY  /  EMBEDDED SYSTEMS',font=F13,fill=T['muted']);d.text((932,341),'PORTFOLIO',font=F13,fill=T['gold'],anchor='ra')
 return im

def main():
 p=argparse.ArgumentParser();p.add_argument('--portrait',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
 pixels,letters=create_cells(color_photo(a.portrait)); manifest={'source':'Authorized supplied portrait; only sampled pixels published','animation':'deterministic diagonal block assembly, progressive name reveal, typed specialty line, hold and dissolve','cadence_ms':50,'assets':{}}
 for theme,T in THEMES.items():
  static=frame(T,pixels,letters,3.5,True);png=a.output/f'hero-{theme}-static.png';static.save(png,optimize=True)
  # Build a fixed palette from representative frames to avoid GIF palette flicker.
  sample=Image.new('RGB',(W,H*4));
  for i,t in enumerate([.5,1.4,2.3,3.4]):sample.paste(frame(T,pixels,letters,t),(0,H*i))
  palette=sample.quantize(colors=160,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
  times=[i*.05 for i in range(71)]+[4.64]+[4.69+i*.05 for i in range(24)]
  frames=[frame(T,pixels,letters,t).quantize(palette=palette,dither=Image.Dither.NONE) for t in times]
  durations=[50]*len(frames);durations[70]=1190
  gif=a.output/f'hero-{theme}.gif';frames[0].save(gif,save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=1,optimize=True)
  with Image.open(gif) as im:
   n=im.n_frames;dt=0;unique=set()
   for i in range(n):
    im.seek(i);dt+=im.info.get('duration',0);unique.add(hashlib.sha256(im.convert('RGB').tobytes()).hexdigest())
   assert n>=75 and len(unique)>=75 and 5500<=dt<=6500 and im.size==(W,H)
  for f in [gif,png]: manifest['assets'][f.name]={'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
  manifest['assets'][gif.name].update(frames=n,unique_frames=len(unique),duration_ms=dt)
  static.resize((390,146),Image.Resampling.LANCZOS).save(a.output/f'preview-{theme}-390.png')
 (a.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
