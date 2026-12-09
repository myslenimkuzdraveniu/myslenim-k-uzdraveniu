"""Generuje CSS pre béžový režim (html[data-theme="beige"]) zo site.css + inline štýlov."""
import re, glob, tinycss2
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent / 'site'
CSS = ROOT / 'assets' / 'site.css'
START, END = '/* ==BEIGE-AUTO-START== */', '/* ==BEIGE-AUTO-END== */'
MAN = '/* ==BEIGE-MANUAL== */'
P = 'html[data-theme="beige"]'

def grp(d):
    o = {}
    for v, ks in d.items():
        for k in ks.split(): o[k] = v
    return o
TXT = grp({'#5B4A40': '3D1656 2A0F3D 1F2F6B 4A1C68', '#7A6A60': '55426A 4A3560 43305A',
           '#8E6F52': '6B3FA0 5A3380 5A2380 6F4A7A 6F4A8C 7B5A96 8A6A1F B08423 A47A1E A08A63 C9A24A D4B25E EBCF83 F0D896 F3DFA6 D9C48A F3DC9C',
           '#4A3B33': 'FFF FFFFFF',
           '#6E5E54': 'E6DAF2 F1E9F8 D2BFE8 D9CCE8 B9A8CC CDBEDD EADFF5 F3ECFA DCCFEA B6A5CA E4D8F0 D6C2EA'})
GOLDTXT = grp({'#4A3B33': '3D1656 2A0F3D 55426A FFF FFFFFF'})
BG = grp({'#FFFFFF': 'FFF FFFFFF', '#F7F1EA': 'F1E9F8 F8F2FD FBF8FE EFE6F8 F3ECFA F7F2FB',
          '#FDFBF8': 'F8F5FC', '#F1E8DE': 'EADFF5 E4D8F0 E2D2F1 E2D4F0 EEE5F6 E6DAF2 D6C2EA',
          '#EFE5D9': '3D1656', '#E9DDCF': '2A0F3D 1F2F6B', '#E4D6C6': '4A1C68 5A2380 5A3380 6B3FA0 47216A',
          '#DCC6A3': 'C9A24A', '#E2CFB0': 'D4B25E', '#EADBC2': 'EBCF83', '#F0E5D2': 'F0D896 F3DFA6 F3DC9C',
          '#E4D6C0': 'D9C48A', '#FBF6EE': 'FFF8E1 FBF7EC FBF4E2 F6EDD3 F3E9CF EFE6CF F7F1FC', '#F3EADF': 'EDE3F7', '#EADFD2': 'E4D6F2'})
BD = grp({'#E9DED2': 'E2D2F1 EEE5F6 CFC0E0 D6C2EA E6DAF2 BFA6DB B9A3D4 E2D4F0 D9CCE8 E4D8F0 EADFF5 F1E9F8 D2BFE8',
          '#DCCDBD': '47216A 5A3380 6F4A7A 6F4A8C 7B5A96 4A1C68 6B3FA0', '#5B4A40': '3D1656 2A0F3D',
          '#C8AE88': 'C9A24A', '#CDB38E': 'D4B25E', '#E2CDA9': 'EBCF83 F0D896 F3DFA6', '#D8C3A0': 'D9C48A',
          '#E4D6C0': 'E3D0A0 E3D6B5 EFE6CF'})
RGBA = [((61, 22, 86), (239, 229, 217)), ((42, 15, 61), (247, 241, 234)), ((32, 10, 48), (247, 241, 234)),
        ((26, 8, 40), (239, 229, 217)), ((20, 6, 30), (239, 229, 217)), ((20, 5, 30), (239, 229, 217)), ((20, 8, 30), (239, 229, 217)),
        ((40, 30, 55), (239, 229, 217)), ((248, 245, 252), (253, 251, 248)), ((201, 162, 74), (176, 143, 104)),
        ((235, 207, 131), (200, 174, 136)), ((107, 63, 160), (142, 111, 82)), ((255, 246, 214), (251, 246, 238)),
        ((255, 255, 255), (91, 74, 64))]
SHADOW = [((61, 22, 86), (120, 98, 82)), ((42, 15, 61), (120, 98, 82)), ((32, 10, 48), (120, 98, 82)), ((0, 0, 0), (120, 98, 82))]
HEX = re.compile(r'#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b')
RGB = re.compile(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*([,)])')
OVER = {(247, 241, 234), (239, 229, 217)}
RGBA4 = re.compile(r'rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([\d.]+)\s*\)')
GOLDBG = re.compile(r'background[^:]*:[^;]*#(C9A24A|EBCF83|D4B25E|F0D896|F3DFA6|D9C48A|F3DC9C)', re.I)

def sub(val, m, shadow=False):
    v = HEX.sub(lambda x: m.get(x.group(1).upper(), x.group(0)), val)
    tbl = SHADOW if shadow else [r for r in RGBA if not (r[0] == (255, 255, 255) and m is not TXT)]
    def r(x):
        t = tuple(int(x.group(i)) for i in (1, 2, 3))
        for a, b in tbl:
            if a == t:
                return f'rgba({b[0]},{b[1]},{b[2]}{x.group(4)}' if x.group(4) == ',' else f'rgb({b[0]},{b[1]},{b[2]})'
        return x.group(0)
    v = RGB.sub(r, v)
    if not shadow:
        v = RGBA4.sub(lambda x: f'rgba({x.group(1)},{x.group(2)},{x.group(3)},{round(float(x.group(4))*0.66,3)})' if (int(x.group(1)),int(x.group(2)),int(x.group(3))) in OVER else x.group(0), v)
    return v

def role(prop):
    if prop in ('color', 'fill', 'stroke', '-webkit-text-fill-color', 'caret-color', 'text-decoration-color', 'accent-color'): return TXT
    if prop.startswith('background') or prop in ('box-shadow', 'text-shadow', 'filter'): return BG
    if prop.startswith('border') or prop.startswith('outline') or prop.startswith('-webkit-text-stroke'): return BD
    return None

def pref(sel):
    out = []
    for s in sel.split(','):
        s = s.strip()
        if not s: continue
        if s.startswith(':root'): out.append(P + s[5:])
        elif s == 'html' or s.startswith('html'): out.append(P + s[4:])
        else: out.append(P + ' ' + s)
    return ','.join(out)

def rules(nodes):
    res = []
    for n in nodes:
        if n.type == 'qualified-rule':
            sel = tinycss2.serialize(n.prelude).strip()
            if 'data-theme' in sel: continue
            body = tinycss2.serialize(n.content)
            decls = tinycss2.parse_declaration_list(n.content, skip_comments=True, skip_whitespace=True)
            gold = bool(GOLDBG.search(body))
            out = []
            for d in decls:
                if d.type != 'declaration': continue
                prop = d.lower_name; val = tinycss2.serialize(d.value).strip()
                m = role(prop)
                if not m: continue
                if m is TXT and gold: m = GOLDTXT
                out.append(f'{prop}:{sub(val, m, prop in ("box-shadow","text-shadow"))}{"!important" if d.important else ""}')
            if out: res.append(f'{pref(sel)}{{{";".join(out)}}}')
        elif n.type == 'at-rule' and n.lower_at_keyword in ('media', 'supports') and n.content:
            inner = rules(tinycss2.parse_rule_list(n.content, skip_comments=True, skip_whitespace=True))
            if inner: res.append(f'@{n.at_keyword} {tinycss2.serialize(n.prelude).strip()}{{{"".join(inner)}}}')
    return res

css = CSS.read_text()
css = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '', css, flags=re.S)
base = re.sub(r'/\* ==DARK-AUTO-START== \*/.*?/\* ==DARK-AUTO-END== \*/', '', css, flags=re.S)
gen = rules(tinycss2.parse_stylesheet(base, skip_comments=True, skip_whitespace=True))

html = ''.join(Path(f).read_text() for f in glob.glob(str(ROOT / '**/*.html'), recursive=True))
inl = set()
for st in set(re.findall(r'style="([^"]*)"', html)):
    gold = bool(GOLDBG.search(st))
    for prop, val in re.findall(r'(?:^|;)\s*([a-z-]+)\s*:\s*([^;]+)', st):
        m = role(prop)
        if not m: continue
        if m is TXT and gold: m = GOLDTXT
        val = val.strip()
        nv = sub(val, m, prop in ('box-shadow','text-shadow'))
        if nv == val: continue
        needle = f'{prop}:{val}'.replace('"', '\\"')
        extra = '' if (m is not TXT or gold) else ':not([style*="background:#C9A24A"])'
        inl.add(f'{P} [style*="{needle}"]{extra}{{{prop}:{nv}!important}}')
block = START + '\n' + '\n'.join(gen) + '\n' + '\n'.join(sorted(inl)) + '\n' + END + '\n'
if MAN in css: css = css.replace(MAN, block + MAN)
else: css = css.rstrip() + '\n' + block + MAN + '\n'
CSS.write_text(css)
print(len(gen), 'rules,', len(inl), 'inline')
