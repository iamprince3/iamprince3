"""Validate README assets or a complete candidate snake output; no writes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
from urllib.request import urlopen, Request
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SNAKES = ('github-contribution-grid-snake.svg', 'github-contribution-grid-snake-dark.svg')
RAW = 'raw.githubusercontent.com'

def verify(label, data, image=False, require_motion=False):
    assert data, f'{label}: empty'
    ext = Path(urlsplit(label).path).suffix.lower()
    if ext == '.svg':
        root = ElementTree.fromstring(data)
        assert root.tag == '{http://www.w3.org/2000/svg}svg', f'{label}: not SVG'
        assert len(root) > 0, f'{label}: empty SVG'
        for node in root.iter():
            assert not node.tag.endswith(('}script', '}foreignObject')), f'{label}: unsafe active element'
            assert not any(k.lower().startswith('on') for k in node.attrib), f'{label}: event handler'
            assert not any(k.split('}')[-1] == 'href' and not v.startswith('#') for k,v in node.attrib.items()), f'{label}: external SVG reference'
        if require_motion:
            assert b'animation' in data or b'<animate' in data, f'{label}: motion missing'
    elif image:
        signatures = {'.png':b'\x89PNG\r\n\x1a\n','.gif':b'GIF8','.webp':b'RIFF','.jpeg':b'\xff\xd8','.jpg':b'\xff\xd8'}
        assert ext in signatures and data.startswith(signatures[ext]), f'{label}: invalid image signature'

def fetch(url):
    with urlopen(Request(url,headers={'User-Agent':'iamprince3-profile-validation'}),timeout=15) as response:
        assert urlsplit(response.url).hostname == RAW, f'{url}: unexpected redirect'
        data=response.read(5_000_001)
    assert len(data) <= 5_000_000, f'{url}: image too large'
    verify(url,data,image=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--generated',type=Path)
    parser.add_argument('--remote',action='store_true')
    args=parser.parse_args()
    if args.generated:
        assert {p.name for p in args.generated.iterdir()} == set(SNAKES), 'incomplete or unexpected snake outputs'
        for name in SNAKES:
            p=args.generated/name
            verify(str(p),p.read_bytes(),require_motion=True)
        print('2 generated contribution SVGs validated')
        return
    md=(ROOT/'README.md').read_text(encoding='utf-8')
    refs=set(re.findall(r'(?:src|srcset)="([^"]+)"',md))
    refs.update(re.findall(r'!\[[^\]]*\]\(([^)]+)\)',md))
    assets={ref for ref in refs if not urlsplit(ref).scheme}
    raw={ref for ref in refs if urlsplit(ref).hostname==RAW and urlsplit(ref).scheme=='https'}
    assert refs == assets | raw, 'unapproved remote image host'
    for ref in assets:
        p=(ROOT/unquote(ref)).resolve()
        assert p.is_relative_to(ROOT) and p.is_file(), f'{ref}: missing or escapes repository'
        verify(ref,p.read_bytes(),image=True)
    if args.remote:
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(fetch,sorted(raw)))
    print(f'{len(assets)} local images validated; {len(raw)} remote images '+('validated' if args.remote else 'not fetched'))

if __name__=='__main__':
    main()
