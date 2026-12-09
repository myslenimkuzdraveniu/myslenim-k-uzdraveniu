"""Tmavý režim pre béžovú farbu: html[data-theme="dark"][data-style="beige"] – teplé hnedé tóny."""
import re, tinycss2
from pathlib import Path
CSS = Path(__file__).resolve().parent.parent / 'site' / 'assets' / 'site.css'
START, END = '/* ==BDARK-AUTO-START== */', '/* ==BDARK-AUTO-END== */'
D = 'html[data-theme="dark"]'
P = 'html[data-theme="dark"][data-style="beige"]'
def grp(d):
    o = {}
    for v, ks in d.items():
        for k in ks.split(): o[k] = v
    return o
M = grp({'#16110E': '130A1C', '#211915': '1D1228', '#261D18': '221530', '#2A201A': '251733', '#1D1612': '1A1024',
         '#33271F': '2B1A3C', '#46372C': '3A2850', '#2E231C': '2A0F3D 1F2F6B', '#3E3027': '3D1656', '#5A4636': '47216A',
         '#6A5242': '5A3380', '#7D6450': '6F4A7A 6F4A8C 7B5A96 6A4C88', '#4E3C30': '4A1C68 5A2380', '#9C7E64': '6B3FA0',
         '#F3ECE4': 'F3ECFA', '#E3D8CC': 'DCCFEA', '#D3C5B7': 'CDBEDD', '#D9BFA0': 'C9AEEC', '#BFAF9F': 'B6A5CA',
         '#E9DED2': 'E6DAF2', '#F2EAE1': 'F1E9F8', '#D8C7B4': 'D2BFE8', '#DDD0C2': 'D9CCE8', '#C2B2A2': 'B9A8CC',
         '#EEE4D9': 'EADFF5', '#E6DACC': 'E4D8F0', '#D9C8B6': 'D6C2EA', '#E3D4C3': 'E2D2F1', '#B9A68F': 'BFA6DB B9A3D4 CFC0E0'})
RGBA = {(61, 22, 86): (62, 48, 39), (42, 15, 61): (46, 35, 28), (32, 10, 48): (40, 30, 24), (26, 8, 40): (30, 23, 19),
        (20, 6, 30): (30, 23, 19), (20, 5, 30): (30, 23, 19), (20, 8, 30): (30, 23, 19), (19, 10, 28): (22, 17, 14),
        (107, 63, 160): (156, 126, 100), (201, 174, 236): (217, 191, 160), (40, 30, 55): (40, 30, 24), (45, 17, 66): (52, 40, 32)}
HEX = re.compile(r'#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b')
RGB = re.compile(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*([,)])')
COLORISH = re.compile(r'^(color|fill|stroke|background.*|border.*|outline.*|box-shadow|text-shadow|-webkit-text-stroke.*|-webkit-text-fill-color|caret-color|filter|text-decoration-color)$')
LIGHT = set('F3ECFA DCCFEA CDBEDD C9AEEC B6A5CA E6DAF2 F1E9F8 D2BFE8 D9CCE8 B9A8CC EADFF5 E4D8F0 D6C2EA E2D2F1 BFA6DB B9A3D4 CFC0E0'.split())
def sub(v, bg=False):
    v = HEX.sub(lambda x: x.group(0) if (bg and x.group(1).upper() in LIGHT) else M.get(x.group(1).upper(), x.group(0)), v)
    def r(x):
        t = tuple(int(x.group(i)) for i in (1, 2, 3))
        b = RGBA.get(t)
        if not b: return x.group(0)
        return f'rgba({b[0]},{b[1]},{b[2]},' if x.group(4) == ',' else f'rgb({b[0]},{b[1]},{b[2]})'
    return RGB.sub(r, v)
def pref(sel):
    out = []
    for s in sel.split(','):
        s = s.strip()
        if not s: continue
        if 'data-theme="beige"' in s or 'data-style' in s: return None
        if D in s: out.append(s.replace(D, P))
        elif 'data-theme' in s: return None
        elif s.startswith(':root'): out.append(P + s[5:])
        elif s.startswith('html'): out.append(P + s[4:])
        else: out.append(P + ' ' + s)
    return ','.join(out) if out else None
def rules(nodes):
    res = []
    for n in nodes:
        if n.type == 'qualified-rule':
            sel = pref(tinycss2.serialize(n.prelude).strip())
            if not sel: continue
            out = []
            for d in tinycss2.parse_declaration_list(n.content, skip_comments=True, skip_whitespace=True):
                if d.type != 'declaration' or not COLORISH.match(d.lower_name): continue
                val = tinycss2.serialize(d.value).strip()
                out.append(f'{d.lower_name}:{sub(val, d.lower_name.startswith("background") and D not in sel)}{"!important" if d.important else ""}')
            if out: res.append(f'{sel}{{{";".join(out)}}}')
        elif n.type == 'at-rule' and n.lower_at_keyword in ('media', 'supports') and n.content:
            inner = rules(tinycss2.parse_rule_list(n.content, skip_comments=True, skip_whitespace=True))
            if inner: res.append(f'@{n.at_keyword} {tinycss2.serialize(n.prelude).strip()}{{{"".join(inner)}}}')
    return res
css = CSS.read_text()
css = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '', css, flags=re.S)
src = re.sub(r'/\* ==BEIGE-AUTO-START== \*/.*?/\* ==BEIGE-AUTO-END== \*/', '', css, flags=re.S)
gen = rules(tinycss2.parse_stylesheet(src, skip_comments=True, skip_whitespace=True))
import glob
html = ''.join(Path(f).read_text() for f in glob.glob(str(CSS.parent.parent / '**/*.html'), recursive=True))
inl = set()
for st in set(re.findall(r'style="([^"]*)"', html)):
    for prop, val in re.findall(r'(?:^|;)\s*([a-z-]+)\s*:\s*([^;]+)', st):
        if not COLORISH.match(prop): continue
        val = val.strip(); nv = sub(val, prop.startswith('background'))
        if nv != val: inl.add(f'{P} [style*="{prop}:{val}"]{{{prop}:{nv}!important}}')
css = css.rstrip() + '\n' + START + '\n' + '\n'.join(gen) + '\n' + '\n'.join(sorted(inl)) + '\n' + END + '\n'
CSS.write_text(css)
print(len(gen), 'rules')
