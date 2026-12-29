"""Original profile graphics generated from an authorized profile portrait.

Usage: python generate_green_gold_profile.py --portrait portrait.png --output assets/green-gold
Without --portrait, a geometric PK monogram is used. No AI-generated image, network call,
contribution data, browser script, or third-party design source is used.
Requires Pillow only to sample the optional portrait. Output is SVG; no portrait source
file is copied into the output folder.
"""
from __future__ import annotations
import argparse, hashlib, html, json, random, subprocess, tempfile
from xml.etree import ElementTree as ET
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

FONT={
 'A':('01110','10001','10001','11111','10001','10001','10001'),
 'C':('01111','10000','10000','10000','10000','10000','01111'),
 'E':('11111','10000','10000','11110','10000','10000','11111'),
 'I':('11111','00100','00100','00100','00100','00100','11111'),
 'K':('10001','10010','10100','11000','10100','10010','10001'),
 'M':('10001','11011','10101','10101','10001','10001','10001'),
 'N':('10001','11001','10101','10011','10001','10001','10001'),
 'P':('11110','10001','10001','11110','10000','10000','10000'),
 'R':('11110','10001','10001','11110','10100','10010','10001'),
 'U':('10001','10001','10001','10001','10001','10001','01110'),
}
THEMES={
'dark':dict(bg='#081710',panel='#10251b',panel2='#0b1e16',edge='#315a43',
           grid='#16392a',pine='#83c8a1',gold='#e7bd68',gold2='#b68438',text='#f7f4e7',
           muted='#a2b8a8',dark='#081710',portrait='#1c3427',green2='#439f75'),
'light':dict(bg='#f8f6eb',panel='#eff1e4',panel2='#e5eddd',edge='#a0b39c',
           grid='#c8d8c0',pine='#205c43',gold='#8d5a19',gold2='#b17c37',text='#142c21',
           muted='#4e6959',dark='#153b2b',portrait='#d2dfca',green2='#387856'),
}
def esc(x): return html.escape(str(x),quote=True)
def rect(x,y,w,h,fill,rx=0,extra=''):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'
def text(x,y,s,color,size=20,weight=400,anchor='start',family='monospace'):
 return f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{esc(s)}</text>'
def svg(w,h,title,parts):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{esc(title)}</title>'+''.join(parts)+'</svg>\n'
def reveal(markup,start,animated):
 # In engines ignoring SMIL, groups remain fully visible. No scripting/remote calls.
 if not animated:return markup
 start=round(start,3);end=round(min(0.985,start+.018),3)
 return f'<g>{markup}<animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{start};{end};1" dur="3.4s" fill="freeze"/></g>'
def portrait(authorized,crop=None,style='natural'):
 if authorized:
  im=Image.open(authorized).convert('RGB')
  if crop: im=im.crop(tuple(crop))
  # Focused square crop; circular source crop edges are masked, not synthesized.
  im=ImageOps.fit(im,(39,39),method=Image.Resampling.LANCZOS,centering=(0.5,0.46))
  im=im.quantize(colors=56).convert('RGB')
  if style=='emerald-gold':
   # Deterministic color grading from the actual photo luminance; no feature synthesis.
   from PIL import ImageEnhance
   gray=ImageOps.grayscale(im).point(lambda x: round(255*(x/255)**0.74))
   ramp=[(0,(9,27,17)),(55,(27,79,47)),(110,(87,161,100)),(175,(214,174,86)),(255,(255,239,191))]
   def grade(v):
    for (lo,a),(hi,b) in zip(ramp,ramp[1:]):
     if lo<=v<=hi:
      t=(v-lo)/(hi-lo);return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
    return ramp[-1][1]
   duotone=Image.new('RGB',im.size);duotone.putdata([grade(v) for v in gray.getdata()]);im=Image.blend(im,duotone,.61)
  return im
 # Geometric placeholder is not a fabricated photograph.
 return None
def matrix(txt,x,y,scale,fill,animated,base=0.26):
 groups=[]; count=0
 for k,ch in enumerate(txt):
  for j,row in enumerate(FONT[ch]):
   for i,s in enumerate(row):
    if s=='1':
     groups.append(reveal(rect(x+(k*6+i)*scale,y+j*scale,scale-1.65,scale-1.65,fill,1.3),base+(i+k*6)/40*.34+(j/7)*.035,animated));count+=1
 return ''.join(groups)
def baseplate(T,W,H):
 p=[rect(1,1,W-2,H-2,T['bg'],16,extra=f'stroke="{T["edge"]}" stroke-width="2"'),
    rect(2,2,W-4,45,T['panel'],14)]
 p+=[f'<path d="M2 47 H{W-2}" stroke="{T["edge"]}" stroke-width="1.5"/>']
 for i,c in enumerate((T['gold2'],T['pine'],T['green2'])):p.append(rect(23+i*17,20,10,10,c,2))
 return p
def hero(T,im,animated,shape='circle'):
 W,H=960,368; p=baseplate(T,W,H)
 p.append(text(84,30,'ENGINEERING  /  UNIVERSE',T['pine'],15,700))
 p.append(text(936,30,'PK · 2028',T['gold'],15,700,'end'))
 # ambient grid, corner marks deliberately non-data and non-interactive
 for i in range(20):p.append(rect(26+i*47,63,1,260,T['grid'],0))
 p.append(rect(32,75,286,258,T['panel2'],9,extra=f'stroke="{T["edge"]}" stroke-width="1.6"'))
 p.append(text(48,99,'PROFILE / PORTRAIT',T['pine'],13,700))
 x0,y0,delta=53,114,5.6
 rng=random.Random(782)
 if im:
  pix=im.load()
  for yy in range(39):
   for xx in range(39):
    # Circle mask follows source's own avatar silhouette. No imagined features.
    nx=(xx-19)/19.7;ny=(yy-19)/19.7
    if shape=='circle' and nx*nx+ny*ny>1:continue
    if shape=='square' and ((xx<2 and yy<2) or (xx<2 and yy>36) or (xx>36 and yy<2) or (xx>36 and yy>36)):continue
    r,g,b=pix[xx,yy]; col=f'#{r:02x}{g:02x}{b:02x}'
    delay=.05+(.16*(yy/38))+rng.random()*.24
    p.append(reveal(rect(round(x0+xx*delta,2),round(y0+yy*delta,2),delta-.64,delta-.64,col,.48),delay,animated))
 else:
  for yy in range(16):
   for xx in range(20):
    if (xx+yy)%3==0:p.append(rect(82+xx*8.9,122+yy*9.8,7.4,7.4,T['grid'],1))
  p.append(matrix('PK',91,168,15,T['gold'],animated,.1))
 # Name occupies a large two-row matrix, legibility is backed by native H1.
 p.append(text(349,84,'<  ELECTRICAL ENGINEERING  >',T['pine'],17,700))
 p.append(matrix('PRINCE',350,100,13.4,T['gold'],animated,.20))
 p.append(matrix('KUMAR',350,203,13.4,T['pine'],animated,.48))
 p.append(reveal(text(350,321,'PLC · POWER SYSTEMS · EV · EMBEDDED',T['text'],18,700),.79,animated))
 p.append(reveal(text(350,344,'Sandip University  /  B.Tech  /  Class of 2028',T['muted'],16),.86,animated))
 return svg(W,H,'Prince Kumar — pixel portrait based on authorized profile photo; Electrical Engineering Undergraduate, Class of 2028',p)
def info(T):
 W,H=960,190;p=baseplate(T,W,H);p.append(text(84,30,'FIELD NOTES  /  ENGINEERING FOCUS',T['pine'],15,700))
 data=[('01','AUTOMATION','CODESYS · IEC 61131-3'),('02','ENERGY','Power systems · renewables'),('03','E-MOBILITY','Battery · EV concepts'),('04','COMPUTATION','MATLAB · Python · Wokwi')]
 for i,(num,title,subtitle) in enumerate(data):
  x=22+i*232;p.append(rect(x,63,220,108,T['panel2'],8,extra=f'stroke="{T["edge"]}" stroke-width="1.3"'))
  p.append(text(x+12,87,num,T['gold'],16,700));p.append(text(x+12,118,title,T['text'],18,700));p.append(text(x+12,147,subtitle,T['muted'],12.5))
 return svg(W,H,'Electrical Engineering focus: industrial automation, energy, electric mobility and engineering computation',p)
def strip(T):
 W,H=960,66;p=[rect(1,1,W-2,H-2,T['bg'],10,extra=f'stroke="{T["edge"]}" stroke-width="1.4"')]
 # Deterministic abstract circuit pattern, intentionally not contribution or activity.
 for i in range(31):
  for j in range(3):
   cl=[T['grid'],T['green2'],T['gold2'],T['pine']][(i*7+j*3+i//4)%4]
   p.append(rect(21+i*15,13+j*14,11,11,cl,1.8))
 p.append(text(940,27,'ENGINEER  /  TEST  /  DOCUMENT',T['text'],17,700,'end'))
 p.append(text(940,48,'Decorative schematic motif — not activity data',T['muted'],12.5,400,'end'))
 return svg(W,H,'Decorative engineering circuit motif; not a contribution count',p)
def chapter(T,label,index,animated):
 W,H=960,64;p=[rect(1,1,W-2,H-2,T['bg'],9,extra=f'stroke="{T["edge"]}" stroke-width="1.4"'),rect(9,9,46,46,T['panel2'],6)]
 p.append(text(32,39,f'{index:02d}',T['gold'],19,700,'middle'))
 # Visually coherent terminal-strip chapters; square count is decorative.
 p.append(text(70,29,'/  '+label,T['pine'],19,700))
 p.append(text(70,47,'ENGINEERING UNIVERSE',T['muted'],12))
 for i in range(18):
  for j in range(3):
   c=[T['grid'],T['green2'],T['gold2'],T['pine']][(i*7+j*3+index*5)%4]
   p.append(reveal(rect(648+i*16,13+j*13,10,10,c,1.4),.02+i*.041+j*.013,animated))
 return svg(W,H,label+' — decorative chapter marker, not activity data',p)

def make_gif(svg_path,gif_path):
 # Freeze each original SMIL reveal at an exact sample time, then render the SVG state.
 # This creates an actual animated raster fallback, avoiding browser SMIL restrictions.
 ns='{http://www.w3.org/2000/svg}'
 frames=[]
 with tempfile.TemporaryDirectory() as tmp:
  t=Path(tmp)
  for index in range(19):
   ratio=index/18
   tree=ET.parse(svg_path);root=tree.getroot()
   for group in root.findall('.//'+ns+'g'):
    anim=group.find(ns+'animate')
    if anim is None:continue
    ks=list(map(float,anim.get('keyTimes').split(';')))
    alpha=max(0,min(1,(ratio-ks[1])/(ks[2]-ks[1])))
    group.set('opacity',f'{alpha:.4f}');group.remove(anim)
   fr=t/'frame.svg'; tree.write(fr,encoding='utf-8',xml_declaration=True)
   png=t/'frame.png'
   subprocess.run(['inkscape',str(fr),'--export-type=png','--export-filename='+str(png)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   with Image.open(png) as im:frames.append(im.convert('RGB').quantize(colors=128))
  frames[0].save(gif_path,save_all=True,append_images=frames[1:],duration=[190]*18+[2400],disposal=2,optimize=True)
 with Image.open(gif_path) as encoded: return len(frames),encoded.n_frames

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--portrait',type=Path);ap.add_argument('--portrait-crop',type=int,nargs=4);ap.add_argument('--gif',action='store_true',help='Optional original GIF assembly with Inkscape');ap.add_argument('--portrait-style',choices=['natural','emerald-gold'],default='natural');ap.add_argument('--portrait-shape',choices=['circle','square'],default='circle');ap.add_argument('--output',type=Path,default=Path('assets/green-gold'));a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True)
 im=portrait(a.portrait,a.portrait_crop,a.portrait_style)
 manifest={'portrait_source':'authorized supplied photo (original not included)' if a.portrait else 'geometric initials','portrait_crop':a.portrait_crop,'portrait_style':a.portrait_style,'portrait_shape':a.portrait_shape,'files':{}}
 for theme,T in THEMES.items():
  for name,markup in [(f'hero-{theme}.svg',hero(T,im,True,a.portrait_shape)),(f'hero-{theme}-static.svg',hero(T,im,False,a.portrait_shape)),(f'focus-{theme}.svg',info(T)),(f'signal-{theme}.svg',strip(T))]:
   p=a.output/name;p.write_text(markup,encoding='utf-8');manifest['files'][name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
  for idx,(slug,title) in enumerate([('projects','FLAGSHIP SYSTEMS'),('lab','ENGINEERING LAB'),('archive','PROFESSIONAL ARCHIVE'),('journey','MY JOURNEY'),('activity','CONTRIBUTION ACTIVITY')],1):
   for suffix,motion in [('',True),('-static',False)]:
    p=a.output/f'chapter-{slug}-{theme}{suffix}.svg';p.write_text(chapter(T,title,idx,motion),encoding='utf-8')
    manifest['files'][p.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
  if a.gif:
   g=a.output/f'hero-{theme}.gif';sampled,n=make_gif(a.output/f'hero-{theme}.svg',g)
   manifest['files'][g.name]={'sha256':hashlib.sha256(g.read_bytes()).hexdigest(),'bytes':g.stat().st_size,'sampled_svg_frames':sampled,'encoded_frames':n}
 (a.output/'design-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
