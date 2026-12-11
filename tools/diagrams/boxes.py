"""SVG writer shared by the box-and-wire diagram scripts, cdrom.py and
interrupts.py. A note is (x, y, text) in the dimmer text colour.
"""
import os

FONT = 'font-family="monospace"'
INK = '#222'
DIM = '#555'
GREEN = '#1a7f37'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def render(out, path, label, boxes, wires, W, H, notes=()):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" style="max-width:100%;background-color:white" '
         f'role="img" aria-label="{esc(label)}">',
         '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
         'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
         f'fill="{GREEN}"/></marker></defs>']
    for pts, style, text, lx, ly, *anchor in wires:
        marks = {'>': ' marker-end="url(#a)"',
                 '<>': ' marker-start="url(#a)" marker-end="url(#a)"', '-': ''}[style]
        o.append('<polyline fill="none" points="' + ' '.join(f'{x},{y}' for x, y in pts) +
                 f'" stroke="{GREEN}" stroke-width="2"{marks}/>')
        for i, line in enumerate(text.split('\n') if text else []):
            o.append(f'<text x="{lx}" y="{ly + i * 14}" {FONT} font-size="11" '
                     f'text-anchor="{anchor[0] if anchor else "middle"}" '
                     f'fill="#444">{esc(line)}</text>')
    for x, y, w, h, title, *sub in boxes:
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" '
                 f'fill="#f6f8fa" stroke="{INK}" stroke-width="1.5"/>')
        o.append(f'<text x="{x + w / 2}" y="{y + 18}" {FONT} font-size="13" '
                 f'font-weight="bold" text-anchor="middle" fill="{INK}">{esc(title)}</text>')
        for i, line in enumerate(sub):
            o.append(f'<text x="{x + w / 2}" y="{y + 34 + i * 14}" {FONT} font-size="11" '
                     f'text-anchor="middle" fill="#444">{esc(line)}</text>')
    for x, y, text in notes:
        o.append(f'<text x="{x}" y="{y}" {FONT} font-size="11" text-anchor="middle" '
                 f'fill="{DIM}">{esc(text)}</text>')
    o.append('</svg>')
    with open(os.path.join(out, path), 'w') as f:
        f.write('\n'.join(o) + '\n')
    print(path, W, H)
