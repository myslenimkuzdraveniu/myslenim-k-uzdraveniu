"""Generuje CSS pre nočný režim z site.css (blok medzi značkami) + inline štýly z HTML."""
import re, glob, tinycss2
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent / 'site'
CSS = ROOT / 'assets' / 'site.css'
START, END = '/* ==DARK-AUTO-START== */', '/* ==DARK-AUTO-END== */'
P = 'html[data-theme="dark"]'

TXT = {**{k: '#F3ECFA' for k in ['3D1656', '2A0F3D', '1F2F6B', '4A1C68']},
       **{k: '#CDBEDD' for k in ['55426A', '4A3560', '43305A']},
       **{k: '#C9AEEC' for k in ['6B3FA0', '5A3380', '5A2380']},
       **{k: '#DDB863' for k in ['8A6A1F', 'B08423', 'A47A1E', 'A08A63']}}
BG = {**{k: '#221530' for k in ['FFF', 'FFFFFF']},
      **{k: '#1A1024' for k in ['F1E9F8', 'F8F5FC', 'F8F2FD', 'FBF8FE', 'EFE6F8', 'F3ECFA', 'F7F2FB']},
      **{k: '#2B1A3C' for k in ['EADFF5', 'E4D8F0', 'E2D2F1', 'E2D4F0', 'EEE5F6', 'E6DAF2', 'D6C2EA']},
      **{k: '#2A2016' for k in ['FFF8E1', 'FBF7EC', 'FBF4E2', 'F6EDD3', 'F3E9CF', 'EFE6CF']}}
BD = {**{k: '#3A2850' for k in ['E2D2F1', 'EEE5F6', 'CFC0E0', 'D6C2EA', 'E6DAF2', 'BFA6DB', 'B9A3D4', 'E2D4F0', 'D9CCE8', 'E4D8F0', 'EADFF5', 'F1E9F8', 'FFF', 'FFFFFF']},
      **{k: 'rgba(201,174,236,.14)' for k in ['D2BFE8']},
      **{k: 'rgba(201,162,74,.35)' for k in ['EFE6CF', 'E3D6B5', 'E3D0A0']}}
GOLDBG = re.compile(r'background[^:]*:[^;]*#(C9A24A|EBCF83|D4B25E|F0D896|F3DFA6|D9C48A|F3DC9C)', re.I)
HEX = re.compile(r'#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b')
RGBA_LIGHT = re.compile(r'rgba\(\s*248\s*,\s*245\s*,\s*252\s*,')

def sub(val, m):
    v = HEX.sub(lambda x: m.get(x.group(1).upper(), x.group(0)), val)
    if m is BG:
        v = RGBA_LIGHT.sub('rgba(19,10,28,', v)
    return v

def role(prop):
    if prop == 'color' or prop in ('fill', 'stroke', '-webkit-text-fill-color', 'caret-color', 'text-decoration-color'):
        return TXT
    if prop.startswith('background'):
        return BG
    if prop.startswith('border') or prop.startswith('outline'):
        return BD
    return None

def pref(sel):
    out = []
    for s in sel.split(','):
        s = s.strip()
        if not s: continue
        if s.startswith(':root') or s == 'html': out.append(P + s[5:] if s.startswith(':root') else P)
        elif s.startswith('html'): out.append(P + s[4:])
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
            changed = False
            out = []
            for d in decls:
                if d.type != 'declaration': continue
                prop = d.lower_name; val = tinycss2.serialize(d.value).strip()
                m = role(prop)
                if not m: continue
                nv = val if (m is TXT and gold) else sub(val, m)
                changed = changed or nv != val or prop in ('color','background','background-color','border-color','-webkit-text-stroke')
                # aj nezmenené hodnoty kopírujeme, aby sa zachovalo poradie a priorita pravidiel
                out.append(f'{prop}:{nv}{"!important" if d.important else ""}')
            if out and any(HEX.search(x.split(':',1)[1]) is None or True for x in out) and changed: res.append(f'{pref(sel)}{{{";".join(out)}}}')
        elif n.type == 'at-rule' and n.lower_at_keyword in ('media', 'supports') and n.content:
            inner = rules(tinycss2.parse_rule_list(n.content, skip_comments=True, skip_whitespace=True))
            if inner: res.append(f'@{n.at_keyword} {tinycss2.serialize(n.prelude).strip()}{{{"".join(inner)}}}')
    return res

css = CSS.read_text()
css = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', css, flags=re.S).rstrip() + '\n'
gen = rules(tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True))

# inline štýly
html = ''.join(Path(f).read_text() for f in glob.glob(str(ROOT / '**/*.html'), recursive=True))
styles = set(re.findall(r'style="([^"]*)"', html))
inl = []
seen = set()
for st in styles:
    for prop, val in re.findall(r'(?:^|;)\s*([a-z-]+)\s*:\s*([^;]+)', st):
        m = role(prop)
        if not m: continue
        for h in HEX.findall(val):
            H = h.upper()
            if H not in m: continue
            key = (prop, h)
            if key in seen: continue
            seen.add(key)
            needle = f'{prop}:{val.strip()}' if prop in ('color',) else f'{prop}:'
            if m is TXT:
                inl.append(f'{P} [style*="color:#{h}"]:not([style*="background:#C9A24A"]):not(.btn){{color:{m[H]}!important}}')
            elif m is BG:
                inl.append(f'{P} [style*="{prop}:#{h}"]{{background-color:{m[H]}!important}}')
            else:
                inl.append(f'{P} [style*="#{h}"][style*="{prop}"]{{{prop}-color:{m[H]}!important}}' if prop in ('border', 'border-top', 'border-bottom', 'border-left', 'border-right', 'outline') else f'{P} [style*="{prop}:#{h}"]{{{prop}:{m[H]}!important}}')
block = START + '\n' + '\n'.join(gen) + '\n' + '\n'.join(sorted(set(inl))) + '\n' + END + '\n'
# vlož pred ručné doladenie (značka DARK-MANUAL), inak na koniec
if '/* ==DARK-MANUAL== */' in css:
    css = css.replace('/* ==DARK-MANUAL== */', block + '/* ==DARK-MANUAL== */')
else:
    css += block
CSS.write_text(css)
print(len(gen), 'rules,', len(set(inl)), 'inline')
