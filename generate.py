#!/usr/bin/env python3
"""Genera un perfil de GitHub hecho de cuadritos de contribución (versión azul).

Uso:
    python generate.py
Lee config.json y escribe assets/*.svg y README.md
"""
import datetime as dt
import hashlib
import html
import json
import math
import random
import unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))

# ---------- paletas azules (oscuro y claro) ----------
THEMES = {
    "dark": dict(BG="#0d1117", BORDER="#21262d", TEXT="#e6edf3", MUTED="#7d8590", CHIP="#0f1620",
                 LV=["#161b22", "#0c2d6b", "#1158c7", "#2f81f7", "#79c0ff"], ACCENT="#2f81f7", BRIGHT="#a5d6ff"),
    "light": dict(BG="#ffffff", BORDER="#d0d7de", TEXT="#1f2328", MUTED="#59636e", CHIP="#f6f8fa",
                  LV=["#eff2f5", "#b6d7ff", "#54aeff", "#0969da", "#0550ae"], ACCENT="#0969da", BRIGHT="#0550ae"),
}


def set_theme(name):
    globals().update(THEMES[name])


set_theme("dark")
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
W = 840

rnd = random.Random(7)


def esc(s):
    return html.escape(str(s), quote=True)


def svg(w, h, body, style=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<style>text{{font-family:{MONO}}}"
        ".s{transform-box:fill-box;transform-origin:center}"
        f"{style}</style>"
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="{BG}" stroke="{BORDER}"/>'
        f"{body}</svg>"
    )


def title(x, y, label, cmd):
    return (
        f'<rect x="{x}" y="{y-10}" width="10" height="10" rx="2" fill="{ACCENT}"/>'
        f'<text x="{x+18}" y="{y}" fill="{TEXT}" font-size="15" font-weight="700">{esc(label)}</text>'
        f'<text x="{x+18+len(label)*9+12}" y="{y}" fill="{MUTED}" font-size="12">{esc(cmd)}</text>'
    )


# ---------- fuente de píxeles 5x7 ----------
F = {
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"],
    "F": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "],
    "G": [" ####", "#    ", "#    ", "#  ##", "#   #", "#   #", " ####"],
    "H": ["#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"],
    "J": ["  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "],
    "K": ["#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"],
    "M": ["#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "],
    "Q": [" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "],
    "W": ["#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"],
    "X": ["#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"],
    "Y": ["#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "],
    "Z": ["#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"],
    "0": [" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "],
    "1": ["  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "2": [" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"],
    "3": ["#### ", "    #", "    #", " ### ", "    #", "    #", "#### "],
    "4": ["   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "],
    "5": ["#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "],
    "6": [" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "],
    "7": ["#####", "    #", "   # ", "  #  ", " #   ", " #   ", " #   "],
    "8": [" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "],
    "9": [" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "],
    "-": ["     ", "     ", "     ", " ### ", "     ", "     ", "     "],
    ".": ["     ", "     ", "     ", "     ", "     ", "     ", "  #  "],
    " ": ["   "] * 7,
}


def text_pixels(s):
    s = unicodedata.normalize("NFKD", s.upper())
    s = "".join(c for c in s if c in F)
    cols, x = [], 0
    for ch in s:
        g = F[ch]
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == "#":
                    cols.append((x + c, r))
        x += len(g[0]) + 1
    return cols, max(x - 1, 1)


# ---------- avatar: foto pixelada o gato pixel ----------
CAT = [
    "................",
    "..2..........2..",
    "..22........22..",
    "..232......232..",
    "..222222222222..",
    ".22222222222222.",
    ".22442222222222.",
    ".22442222242222.",
    ".22222222222222.",
    ".22222233222222.",
    ".12222222222221.",
    "..122211112221..",
    "...1222222221...",
    "....11111111....",
    "................",
    "................",
]


def avatar_cells(n=16):
    p = ROOT / "avatar.png"
    if p.exists():
        from PIL import Image, ImageOps

        im = ImageOps.fit(Image.open(p).convert("L"), (n, n))
        im = ImageOps.autocontrast(im)
        out = []
        for y in range(n):
            for x in range(n):
                if (x - n / 2 + .5) ** 2 + (y - n / 2 + .5) ** 2 > (n / 2) ** 2:
                    continue
                v = im.getpixel((x, y))
                out.append((x, y, min(4, v // 52)))
        return out, n
    out = []
    for y, row in enumerate(CAT):
        for x, ch in enumerate(row):
            if ch.isdigit():
                out.append((x, y, int(ch)))
    return out, 16


# ---------- header ----------
def header():
    H = 200
    body, css = [], [
        "@keyframes b{0%{opacity:0;transform:scale(.2)}5%{opacity:1;transform:scale(1)}"
        "72%{opacity:1;transform:scale(1)}80%{opacity:0;transform:scale(.2)}100%{opacity:0}}",
        "@keyframes t{0%,100%{opacity:.25}50%{opacity:.9}}",
        "@keyframes a{0%{opacity:0}100%{opacity:1}}",
        ".b{animation:b 10s infinite both}.t{animation:t 4s infinite}",
        ".a{animation:a .4s both}",
    ]
    # avatar
    cells, n = avatar_cells()
    size, ax, ay = 13, 30, 22
    for x, y, lv in cells:
        if lv == 0:
            continue
        d = (y * 0.05 + x * 0.01)
        body.append(
            f'<rect class="s a" style="animation-delay:{d:.2f}s" x="{ax+x*size}" y="{ay+y*size}" '
            f'width="{size-2}" height="{size-2}" rx="2" fill="{LV[lv]}"/>'
        )
    # nombre
    px, cols = text_pixels(CFG["name"])
    nx0, area = 270, W - 270 - 30
    cell = max(6, min(15, int(area / max(cols, 1))))
    gw, gh = cols + 4, 11
    ny0 = 48
    on = set(px)
    for gx in range(gw):
        for gy in range(gh):
            x, y = gx - 2, gy - 2
            X, Y = nx0 + (gx - 2) * cell, ny0 + (gy - 2) * cell
            if X < 250 or X + cell > W - 14:
                continue
            if (x, y) in on:
                lv = rnd.choice([3, 4, 4])
                d = x * 0.035 + rnd.random() * 0.15
                body.append(
                    f'<rect class="s b" style="animation-delay:{d:.2f}s" x="{X}" y="{Y}" '
                    f'width="{cell-2}" height="{cell-2}" rx="2" fill="{LV[lv]}"/>'
                )
            else:
                r = rnd.random()
                fill = LV[1] if r < .05 else LV[0]
                extra = ""
                if r < .04:
                    extra = f' class="t" style="animation-delay:{rnd.random()*4:.2f}s;animation-duration:{3+rnd.random()*4:.1f}s"'
                body.append(
                    f'<rect{extra} x="{X}" y="{Y}" width="{cell-2}" height="{cell-2}" rx="2" fill="{fill}"/>'
                )
    ty = ny0 + 9 * cell + 22
    body.append(f'<text x="{nx0 - 2*cell}" y="{ty}" fill="{TEXT}" font-size="14" font-weight="700">{esc(CFG["tagline"])}</text>')
    body.append(
        f'<rect x="{nx0 - 2*cell}" y="{ty+12}" width="8" height="8" rx="1.5" fill="{ACCENT}"/>'
        f'<text x="{nx0 - 2*cell + 14}" y="{ty+20}" fill="{MUTED}" font-size="12">{esc(CFG["location"])}</text>'
    )
    H = max(H, ty + 40)
    return svg(W, H, "".join(body), "".join(css))


# ---------- about: git log --graph ----------
def about():
    items = CFG["about"]
    lh, top = 30, 62
    H = top + lh * len(items) + 14
    css = "@keyframes i{0%{opacity:0;transform:translateX(-8px)}100%{opacity:1;transform:none}}.i{animation:i .5s both}"
    body = [title(26, 34, "about", "git log --graph")]
    gx = 34
    body.append(f'<rect x="{gx+3}" y="{top-4}" width="4" height="{lh*(len(items)-1)+8}" fill="{LV[1]}"/>')
    for k, it in enumerate(items):
        y = top + k * lh
        hsh = hashlib.sha1(it["msg"].encode()).hexdigest()[:7]
        d = 0.15 + k * 0.18
        g = [f'<g class="i" style="animation-delay:{d:.2f}s">']
        g.append(f'<rect x="{gx-2}" y="{y-7}" width="14" height="14" rx="3" fill="{BG}" stroke="{ACCENT}" stroke-width="2.5"/>')
        x = gx + 28
        g.append(f'<text x="{x}" y="{y+5}" fill="{ACCENT}" font-size="13">{hsh}</text>')
        x += 8 * 7.8 + 10
        if it.get("head"):
            lab = "(HEAD → main)"
            g.append(f'<text x="{x}" y="{y+5}" fill="{BRIGHT}" font-size="13" font-weight="700">{esc(lab)}</text>')
            x += len(lab) * 7.8 + 10
        g.append(f'<text x="{x}" y="{y+5}" fill="{TEXT}" font-size="13">{esc(it["msg"])}</text>')
        g.append(f'<text x="{W-26}" y="{y+5}" fill="{MUTED}" font-size="11" text-anchor="end">{esc(it.get("when",""))}</text>')
        g.append("</g>")
        body.append("".join(g))
    return svg(W, H, "".join(body), css)


# ---------- stack ----------
def stack():
    items = CFG["stack"]
    per, cw, ch = 5, 152, 44
    rows = math.ceil(len(items) / per)
    H = 58 + rows * (ch + 10) + 12
    css = "@keyframes p{0%{opacity:0;transform:scale(.6)}100%{opacity:1;transform:scale(1)}}.p{animation:p .45s both}"
    body = [title(26, 34, "stack", f"ls ~/stack | wc -l  {len(items)}")]
    for k, name in enumerate(items):
        r, c = divmod(k, per)
        x, y = 26 + c * (cw + 6), 54 + r * (ch + 10)
        h = int(hashlib.md5(name.encode()).hexdigest(), 16)
        mini = []
        for q in range(9):
            lv = 1 + (h >> (q * 2)) % 4
            mini.append(f'<rect x="{x+12+(q%3)*8}" y="{y+10+(q//3)*8}" width="7" height="7" rx="1.5" fill="{LV[lv]}"/>')
        body.append(
            f'<g class="s p" style="animation-delay:{k*0.06:.2f}s">'
            f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="8" fill="{CHIP}" stroke="{BORDER}"/>'
            + "".join(mini)
            + f'<text x="{x+46}" y="{y+27}" fill="{TEXT}" font-size="13">{esc(name)}</text></g>'
        )
    return svg(W, H, "".join(body), css)


# ---------- proyectos ----------
def wrap(s, n):
    out, line = [], ""
    for w in s.split():
        if len(line) + len(w) + 1 > n:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    return out + [line] if line else out


def project(p, i):
    w, h = 414, 168
    css = "@keyframes f{0%{opacity:0}100%{opacity:1}}.f{animation:f .6s both}"
    body = []
    for q in range(4):
        body.append(f'<rect x="{22+(q%2)*8}" y="{22+(q//2)*8}" width="7" height="7" rx="1.5" fill="{LV[4-q]}"/>')
    body.append(f'<text x="48" y="36" fill="{ACCENT}" font-size="15" font-weight="700">{esc(p["name"])}</text>')
    bx = 48 + len(p["name"]) * 9.2 + 12
    url = p.get("url") or ""
    badge = p.get("badge") or ("repo" if (not url or "github.com" in url) else "en vivo")
    bw = len(badge) * 6.2 + 22
    dot = ACCENT if badge == "en vivo" else MUTED
    body.append(f'<rect x="{bx}" y="23" width="{bw:.0f}" height="18" rx="9" fill="none" stroke="{BORDER}"/>'
                f'<circle cx="{bx+10}" cy="32" r="3" fill="{dot}"/>'
                f'<text x="{bx+17}" y="36" fill="{MUTED}" font-size="10">{esc(badge)}</text>')
    for k, line in enumerate(wrap(p["desc"], 52)[:4]):
        body.append(f'<text class="f" style="animation-delay:{0.1+k*0.1:.1f}s" x="22" y="{68+k*18}" fill="{TEXT}" font-size="12">{esc(line)}</text>')
    x = 22
    for t in p["tags"]:
        body.append(f'<rect x="{x}" y="{h-30}" width="9" height="9" rx="2" fill="{LV[3]}"/>'
                    f'<text x="{x+14}" y="{h-22}" fill="{MUTED}" font-size="11">{esc(t)}</text>')
        x += 14 + len(t) * 7 + 16
    return svg(w, h, "".join(body), css)


# ---------- footer ----------
def footer():
    H, n = 110, 50
    css = ("@keyframes z{0%,4%{opacity:0}8%,85%{opacity:1}92%,100%{opacity:0}}"
           ".z{animation:z 6s infinite both}"
           "@keyframes k{0%,49%{opacity:1}50%,100%{opacity:0}}.k{animation:k 1s infinite}")
    body = [f'<text x="26" y="38" fill="{ACCENT}" font-size="14" font-weight="700">$</text>'
            f'<text x="42" y="38" fill="{TEXT}" font-size="14" font-weight="700">git push origin main</text>'
            f'<rect class="k" x="222" y="26" width="8" height="15" fill="{TEXT}"/>'
            f'<text x="26" y="62" fill="{MUTED}" font-size="12">Writing objects: 100% ({n}/{n}), done.</text>']
    for i in range(n):
        lv = 4 if i % 7 == 0 else 3
        body.append(f'<rect class="z" style="animation-delay:{i*0.06:.2f}s" x="{26+i*15.8:.1f}" y="76" width="13" height="13" rx="2" fill="{LV[lv]}"/>')
    return svg(W, H, "".join(body), css)


# ---------- README ----------
def readme():
    u = CFG["username"]
    v = dt.date.today().isoformat()

    def img(f, alt, width="100%"):
        light = f.replace(".svg", "-light.svg")
        return (f'<picture><source media="(prefers-color-scheme: light)" srcset="./assets/{light}?v={v}">'
                f'<img src="./assets/{f}?v={v}" alt="{esc(alt)}" width="{width}"/></picture>')

    rows = []
    ps = CFG["projects"]
    for i in range(0, len(ps), 2):
        cells = []
        for j, p in enumerate(ps[i:i + 2]):
            url = p.get("url") or f"https://github.com/{u}/{p['name']}"
            cells.append(f'<td width="50%"><a href="{esc(url)}">{img(f"project-{i+j}.svg", p["name"])}</a></td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")
    links = " · ".join(f'<a href="{esc(l["url"])}"><b>{esc(l["label"])}</b></a>' for l in CFG["links"] if l.get("url"))
    return f"""<div align="center">

{img("header.svg", CFG["name"])}

{img("about.svg", "about")}

{img("stack.svg", "stack")}

<table>
{chr(10).join(rows)}
</table>

{img("footer.svg", "git push")}

{links}

</div>
"""


def main():
    ASSETS.mkdir(exist_ok=True)
    names = []
    for theme, suffix in (("dark", ""), ("light", "-light")):
        set_theme(theme)
        global rnd
        rnd = random.Random(7)  # mismo patrón de cuadritos en los dos modos
        files = {"header": header(), "about": about(), "stack": stack(), "footer": footer()}
        for i, p in enumerate(CFG["projects"]):
            files[f"project-{i}"] = project(p, i)
        for name, content in files.items():
            (ASSETS / f"{name}{suffix}.svg").write_text(content, encoding="utf-8")
            names.append(f"{name}{suffix}.svg")
    (ROOT / "README.md").write_text(readme(), encoding="utf-8")
    print("listo:", ", ".join(names))


if __name__ == "__main__":
    main()
