"""Compose candidate README from exact preserved source; no account modifications."""
import argparse,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
old=a.baseline.read_text(encoding='utf-8')
hero_old=old[:old.index('<h1 align=')].strip()
assert 'assets/universe/hero.gif' in hero_old
def hero():
 return '''<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: light)" srcset="assets/green-gold/hero-light-static.svg">
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/green-gold/hero-dark-static.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/green-gold/hero-light.gif">
    <img src="assets/green-gold/hero-dark.gif" width="100%" alt="Prince Kumar, Electrical Engineering undergraduate, Sandip University, Class of 2028. Original pixel-matrix portrait and name.">
  </picture>
</p>'''
def themed(name,alt):
 return f'''<p align="center"><picture><source media="(prefers-color-scheme: light)" srcset="assets/green-gold/{name}-light.svg"><img src="assets/green-gold/{name}-dark.svg" width="100%" alt="{alt}"></picture></p>'''
def chapter(slug,title):
 return f'<p align="center"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: light)" srcset="assets/green-gold/chapter-{slug}-light-static.svg"><source media="(prefers-reduced-motion: reduce)" srcset="assets/green-gold/chapter-{slug}-dark-static.svg"><source media="(prefers-color-scheme: light)" srcset="assets/green-gold/chapter-{slug}-light.svg"><img src="assets/green-gold/chapter-{slug}-dark.svg" width="100%" alt="{title}"></picture></p>'
d=hero()+'\n\n'+old[old.index('<h1 align='):]
# Preserve all original native text, links and tables. Introduce new focus, featured evidence gallery,
# decorative accent, and move original conceptual visual hero into the optional legacy archive.
tag='**Powering ideas. Building the future.** My aim is to connect engineering fundamentals with practical, testable software models.'
d=d.replace(tag,tag+'\n\n'+themed('focus','Four electrical engineering focus areas: automation, energy, electric mobility and computation.')+'\n\n<p align="center"><a href="#featured-engineering-systems">Flagship systems</a> · <a href="#engineering-lab">Engineering Lab</a> · <a href="#professional-archive">Professional Archive</a> · <a href="#my-journey">My Journey</a></p>',1)
cards=[
 ('SYNCHRONEX','Native PLC load allocation','https://github.com/iamprince3/SYNCHRONEX','https://raw.githubusercontent.com/iamprince3/SYNCHRONEX/main/Screenshots/Native_HMI/01_VISU_Main_Live.jpg'),
 ('Advanced Native PLC Control Concepts','Three isolated automation systems','https://github.com/iamprince3/Advanced-Native-PLC-Control-Concepts','https://raw.githubusercontent.com/iamprince3/Advanced-Native-PLC-Control-Concepts/main/CDU_Thermal_Control/Screenshots/03_HMI_Main_Online.png'),
 ('EON','Academic power-system workstation','https://github.com/iamprince3/EON','assets/universe/eon-card.webp'),
 ('AQUORA','Virtual process-control workstation','https://github.com/iamprince3/AQUORA','assets/universe/aquora-card.webp'),
 ('Multi-Drive Conveyor','Native HMI, simulated jam diagnosis','https://github.com/iamprince3/Multi-Drive-Conveyor-Synchronization','assets/universe/conveyor-card.webp'),
 ('PRINCE GIGA EV','Native Blender concept','https://github.com/iamprince3/PRINCE-GIGA-EV','https://raw.githubusercontent.com/iamprince3/PRINCE-GIGA-EV/main/Renders/01_Campus_Cutaway.jpg')
]
g=['### Project evidence cards','Select an actual software capture or native render to open its project. The images are existing public project evidence, not concept mock-ups or physical deployment claims.','<table>']
for i in range(0,6,2):
 g.append('<tr>')
 for title,caption,url,path in cards[i:i+2]:
  g.append(f'<td width="50%"><a href="{url}"><img src="{path}" width="100%" alt="{title}: {caption}"><br><strong>{title}</strong></a><br>{caption}</td>')
 g.append('</tr>')
g.append('</table>')
key='<details>\n<summary><strong>Actual project exhibits — native captures and renders</strong></summary>'
assert key in d
d=d.replace(key,'\n\n'.join(g[:2])+'\n\n'+'\n'.join(g[2:])+'\n\n'+key,1)
# Preserve the original six-system validation table verbatim, move it after the new visible gallery.
table_start=d.index('| System | Engineering focus | Evidence to inspect |')
table_end=d.index('### Project evidence cards',table_start)
table=d[table_start:table_end].strip()
d=d[:table_start]+d[table_end:]
detail='<details>\n<summary><strong>Detailed system validation — six flagship projects</strong></summary>\n\n'+table+'\n\n</details>\n\n'
d=d.replace(key,detail+key,1)
for slug,heading in [('projects','Featured Engineering Systems'),('lab','Engineering Lab'),('archive','Professional Archive'),('journey','My Journey'),('activity','Contribution Activity')]:
 marker='## '+heading
 d=d.replace(marker,chapter(slug,heading+' — chapter marker')+'\n\n'+marker,1)
d=d.replace('## Contribution Activity',''+themed('signal','Decorative circuit motif, not contribution data.')+'\n\n## Contribution Activity',1)
legacy='<summary><strong>Engineering Universe — optional cinematic visual archive</strong></summary>'
d=d.replace(legacy,legacy+'\n\nThe earlier cinematic portrait-and-electric-mobility design is retained below as a historical visual study. It is separate from the new pixel portrait.\n\n'+hero_old,1)
d=d.rstrip()+'\n\n## Contact\n\n<p align="center"><a href="https://iamprnc3.pages.dev/">Engineering Universe</a> · <a href="https://www.linkedin.com/in/prince-kumar782/">LinkedIn</a> · <a href="https://github.com/iamprince3?tab=repositories">Public repositories</a></p>\n\n<sub>Original hand-coded profile graphics · Portrait source: existing authorized photograph · Project evidence from the public repositories linked above. Decorative pixel patterns do not represent GitHub contribution counts.</sub>\n'
a.output.write_text(d,encoding='utf-8')
