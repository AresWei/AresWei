"""Draw the profile's SVGs as architectural drawing sheets, in a desktop and a phone layout.

Text is outlined to paths, so it looks the same on every device.
Run from the repo root:  python scripts/gen.py
In GitHub Actions (CI set) the merged-PR count must come from the API, or the run fails.
Everything sits on one 24 px grid.
"""
import json, os, sys, urllib.parse, urllib.request
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {"disp": "InterDisplay-SemiBold.otf", "med": "Inter-Medium.otf",
         "reg": "Inter-Regular.otf", "mono": "IBMPlexMono-Regular.ttf"}
USER = "AresWei"

def merged_prs(fallback=38):
    q = f"is:pr author:{USER} is:merged -user:{USER}"
    req = urllib.request.Request("https://api.github.com/search/issues?per_page=1&q=" + urllib.parse.quote(q),
                                 headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return int(json.load(r)["total_count"])
    except Exception as e:
        if os.environ.get("CI"):
            raise SystemExit(f"search API failed, not writing a stale count: {e}")
        return fallback

# ---------------- type ----------------
_c = {}
def font(k):
    if k not in _c:
        f = TTFont(os.path.join(HERE, "fonts", FONTS[k]))
        _c[k] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _c[k]

def glyph(cmap, ch, k):
    g = cmap.get(ord(ch))
    if g is None:
        sys.exit(f"glyph missing: {ch!r} in {k} (add it to the font subset)")
    return g

def tw(s, k, size, track=0):
    gs, cmap, upm = font(k)
    return sum(gs[glyph(cmap, ch, k)].width for ch in s) * size / upm + track * size * (len(s) - 1)

def T(s, x, y, k, size, fill, track=0, anchor="start"):
    gs, cmap, upm = font(k)
    sc = size / upm
    if anchor == "end": x -= tw(s, k, size, track)
    if anchor == "middle": x -= tw(s, k, size, track) / 2
    pen = SVGPathPen(gs, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
    for ch in s:
        g = glyph(cmap, ch, k)
        gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, x, y)))
        x += gs[g].width * sc + track * size
    d = pen.getCommands()
    return f'<path d="{d}" fill="{fill}"/>' if d else ""

THEMES = {  # page colours are GitHub's own; red is the architect's markup pen
    "dark":  dict(bg="#0D1117", ink="#F0F3F6", sub="#9198A1", grid="#1A2029", rule="#30363D", dim="#7D8590", red="#FF7B6B"),
    "light": dict(bg="#FFFFFF", ink="#1F2328", sub="#59636E", grid="#EEF1F4", rule="#D1D9E0", dim="#6E7781", red="#C4382B"),
}

# ---------------- sheet geometry ----------------
M = 24
class Sheet:
    def __init__(self, mobile):
        self.mobile = mobile
        if mobile:   # 648 wide: 25 cells; two columns
            self.W, self.L, self.R, self.colw, self.n = 648, 48, 600, 288, 2
        else:        # 1272 wide: 51 cells; four columns
            self.W, self.L, self.R, self.colw, self.n = 1272, 72, 1200, 288, 4
        self.cols = [self.L + i * self.colw for i in range(self.n)]

def frame(S, c, H, sheet):
    W = S.W
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'<defs><pattern id="g" x="{M}" y="{M}" width="24" height="24" patternUnits="userSpaceOnUse">'
         f'<path d="M24 0H0V24" fill="none" stroke="{c["grid"]}"/></pattern>'
         f'<pattern id="h" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         f'<path d="M0 0V12" stroke="{c["red"]}" stroke-width="1.5" opacity="{0.42 if c["bg"] == "#0D1117" else 0.26}"/></pattern></defs>',
         f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{c["bg"]}" stroke="{c["rule"]}"/>',
         f'<rect x="{M}" y="{M}" width="{W-2*M}" height="{H-2*M}" fill="url(#g)" stroke="{c["rule"]}"/>']
    ms = 18 if S.mobile else 14
    for i, x in enumerate(S.cols):
        if i: o.append(f'<path d="M{x} {M}v12M{x} {H-M}v-12" stroke="{c["rule"]}"/>')
        o.append(T("ABCD"[i], x + 4, M - 6, "mono", ms, c["dim"]))
    o.append(T(sheet, W - M, H - 6, "mono", ms, c["dim"], anchor="end", track=0.05))
    return o

def dim_line(c, x1, x2, y, t=5):
    return (f'<path d="M{x1} {y}H{x2}M{x1} {y-6}v20M{x2} {y-6}v20" stroke="{c["dim"]}"/>'
            f'<path d="M{x1-t} {y+t}L{x1+t} {y-t}M{x2-t} {y+t}L{x2+t} {y-t}" stroke="{c["red"]}" stroke-width="1.25"/>')

def stat(S, c, x, y, n, label, colw=None):
    num, lab = (56, 25) if S.mobile else (58, 24)
    return [dim_line(c, x, x + (colw or S.colw) - 36, y),
            T(n, x - 2, y + 70, "disp", num, c["ink"], track=-0.03),
            T(label, x, y + 106, "reg", lab, c["sub"])]

def stat_grid(S, c, items, y, cols=None, row=144, colw=None):
    cols = cols or S.cols
    o = []
    for i, (n, l) in enumerate(items):
        o += stat(S, c, cols[i % len(cols)], y + (i // len(cols)) * row, n, l, colw)
    return o

def lines(c, arr, x, y, size, lead, color, k="reg"):
    return [T(s, x, y + i * lead, k, size, color) for i, s in enumerate(arr)]

def title_block(S, c, x, y, w, rows):
    o, yy = [], y
    h = sum(24 * (1 + len(v)) for _, v in rows)
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c["bg"]}" stroke="{c["rule"]}"/>')
    for i, (k, v) in enumerate(rows):
        if i: o.append(f'<path d="M{x} {yy}h{w}" stroke="{c["rule"]}"/>')
        o.append(T(k, x + 14, yy + 31, "mono", 14, c["dim"], track=0.04))
        for j, s in enumerate(v):
            o.append(T(s, x + 100, yy + 32 + j * 24, "med", 16, c["ink"]))
        yy += 24 * (1 + len(v))
    return o

# ---------------- sheet 1: banner ----------------
def banner(S, c, prs):
    hero = [("60+", "AI models shipped"), ("10K+", "platform DAU"),
            ("4 yrs", "in AI product"), (str(prs), "PRs merged upstream")]
    if S.mobile:
        H = 864
        o = frame(S, c, H, "SHEET 1/3")
        o.append(T("AI PRODUCT MANAGER", S.L, 96, "mono", 22, c["red"], track=0.05))
        o += lines(c, ["I turn generative", "AI into products"], S.L - 3, 168, 58, 66, c["ink"], "disp")
        o.append(T("people", S.L - 3, 300, "disp", 58, c["ink"], track=-0.03))
        o.append(T("pay for.", S.L - 3 + tw("people ", "disp", 58, -0.03), 300, "disp", 58, c["red"], track=-0.03))
        o.append(T("DESIGN-TRAINED  ·  WRITES CODE", S.L, 360, "mono", 20, c["dim"], track=0.04))
        o += stat_grid(S, c, hero, 432, row=168)
        o.append(T("Formerly an architect. Drawn by AresWei, 2026.", S.L, 792, "reg", 22, c["sub"]))
    else:
        H = 624
        o = frame(S, c, H, "SHEET 1 OF 3  ·  AI PRODUCT")
        o.append(T("AI PRODUCT MANAGER  ·  DESIGN-TRAINED  ·  WRITES CODE", S.L, 108, "mono", 20, c["red"], track=0.04))
        o += [T(s, S.L - 4, 192 + i * 80, "disp", 72, c["red"] if i == 2 else c["ink"], track=-0.03)
              for i, s in enumerate(["I turn generative AI", "into products people", "pay for."])]
        o += title_block(S, c, S.cols[3], 72, S.colw - 36,
                         [("DRAWN BY", ["AresWei"]), ("PRACTICE", ["Consumer AIGC", "Enterprise agents"]),
                          ("BEFORE", ["Architecture, 4 yrs"]), ("REV", ["2026.12"])])
        o += stat_grid(S, c, hero, 432)
    o.append("</svg>")
    return "\n".join(o), H

# ---------------- sheet 2: TC68, the pipeline runs full width ----------------
def pipeline(S, c, y, cols, bw, bh=88):
    names = ["Insight", "Design", "Sampling", "Production"]
    o = []
    pos = [(cols[i % len(cols)], y + (i // len(cols)) * (bh + 48)) for i in range(4)]
    for i, ((x, yy), n) in enumerate(zip(pos, names)):
        mine = i in (1, 3)
        o.append(f'<rect x="{x}" y="{yy}" width="{bw}" height="{bh}" fill="{c["bg"]}" stroke="{c["ink"] if mine else c["dim"]}" stroke-width="{1.5 if mine else 1}"/>')
        if mine:  # the parts I led, hatched the way a drawing marks new work
            o.append(f'<rect x="{x}" y="{yy}" width="{bw}" height="{bh}" fill="url(#h)"/>')
        o.append(T(f"0{i+1}", x + 16, yy + 30, "mono", 18 if S.mobile else 16, c["red"] if mine else c["dim"]))
        o.append(T(n, x + 16, yy + 66, "med", 26 if S.mobile else 24, c["ink"]))
    a = c["red"]
    for i in range(3):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if y1 == y2:
            ya = y1 + bh / 2
            o.append(f'<path d="M{x1+bw+4} {ya}H{x2-4}m-7 -6l7 6l-7 6" fill="none" stroke="{a}" stroke-width="1.5"/>')
        else:
            xs = x1 + bw / 2
            o.append(f'<path d="M{xs} {y1+bh+4}v20H{x2+bw/2}v20m-6 -7l6 7l6 -7" fill="none" stroke="{a}" stroke-width="1.5"/>')
    return o, pos

def textile(S, c):
    items = [("2 yrs", "embedded on-site"), ("50%+", "faster design cycle"),
             ("100+", "people trained"), ("1 of 2", "PMs on the platform")]
    if S.mobile:
        H = 1104
        o = frame(S, c, H, "SHEET 2/3")
        o.append(T("ENTERPRISE  ·  ON-SITE FDE  ·  2024–26", S.L, 96, "mono", 22, c["red"], track=0.04))
        o.append(T("TC68 Textile Agent", S.L - 3, 156, "disp", 50, c["ink"], track=-0.025))
        o += lines(c, ["An end-to-end AI platform for textile", "design, built on-site with a mill.", "I co-designed the 0→1 architecture."], S.L, 208, 27, 38, c["sub"])
        p, _ = pipeline(S, c, 336, S.cols, S.colw - 36, 96)
        o += p
        o.append(T("02 + 04  ·  THE MODULES I LED", S.L, 600, "mono", 18, c["red"], track=0.04))
        o += stat_grid(S, c, items, 672, row=168)
    else:
        H = 648
        o = frame(S, c, H, "SHEET 2 OF 3  ·  ENTERPRISE")
        o.append(T("ENTERPRISE  ·  ON-SITE FDE  ·  2024 — 2026", S.L, 108, "mono", 20, c["red"], track=0.04))
        o.append(T("TC68 Textile Agent", S.L - 3, 176, "disp", 56, c["ink"], track=-0.025))
        o += lines(c, ["An end-to-end AI platform for textile design, built on-site at a textile company.",
                       "I co-designed the 0→1 architecture and led the AI design and production modules."], S.L, 228, 25, 36, c["sub"])
        p, _ = pipeline(S, c, 312, S.cols, S.colw - 36)
        o += p
        o.append(T("02 + 04  ·  THE MODULES I LED", S.cols[3] + S.colw - 36, 432, "mono", 16, c["red"], anchor="end", track=0.04))
        o += stat_grid(S, c, items, 468)
    o.append("</svg>")
    return "\n".join(o), H

# ---------------- sheet 3: Magic Mirror, elevation on the left ----------------
def kiosk(S, c, x0, ground, w=168, h=360):
    """Front elevation of the kiosk on its pedestal, with one real dimension: the screen sits at eye height."""
    ink, dim, red = c["ink"], c["dim"], c["red"]
    y0 = ground - h
    body = 264
    cx = x0 + w / 2
    o = [f'<rect x="{x0}" y="{y0}" width="{w}" height="{body}" rx="12" fill="{c["bg"]}" stroke="{ink}" stroke-width="1.5"/>',
         f'<circle cx="{cx}" cy="{y0+20}" r="6" fill="none" stroke="{ink}"/>',
         f'<rect x="{x0+18}" y="{y0+40}" width="{w-36}" height="156" rx="4" fill="none" stroke="{dim}"/>',
         f'<circle cx="{cx}" cy="{y0+104}" r="24" fill="none" stroke="{red}" stroke-width="1.25"/>',
         f'<path d="M{cx-46} {y0+194}c6 -42 86 -42 92 0" fill="none" stroke="{red}" stroke-width="1.25"/>',
         f'<rect x="{x0+40}" y="{y0+218}" width="{w-80}" height="8" rx="4" fill="none" stroke="{ink}"/>',
         f'<rect x="{cx-14}" y="{y0+234}" width="28" height="20" fill="none" stroke="{dim}"/>',
         # neck and plinth
         f'<path d="M{cx-18} {y0+body}V{ground-14}M{cx+18} {y0+body}V{ground-14}" stroke="{ink}" stroke-width="1.5"/>',
         f'<rect x="{cx-56}" y="{ground-14}" width="112" height="14" fill="{c["bg"]}" stroke="{ink}" stroke-width="1.5"/>']
    gx1, gx2 = x0 - 24, x0 + w + 24
    o.append(f'<path d="M{gx1} {ground}H{gx2}" stroke="{ink}" stroke-width="1.5"/>')
    o.append("".join(f'<path d="M{x} {ground+12}l12 -12" stroke="{dim}"/>' for x in range(gx1, gx2, 12)))
    # dimension on the left: ground to the camera, i.e. eye height
    dx = x0 - 36
    o.append(f'<path d="M{dx} {y0+20}V{ground}M{dx-6} {y0+20}h{x0-dx+cx-x0-12}" stroke="{dim}"/>')
    o.append(f'<path d="M{dx-5} {y0+25}l10 -10M{dx-5} {ground+5}l10 -10" stroke="{red}" stroke-width="1.25"/>')
    # label the dimension along the line, as drawings do
    o.append(f'<g transform="rotate(-90 {dx-10} {(y0+20+ground)/2})">' + T("EYE LEVEL", dx - 10, (y0 + 20 + ground) / 2, "mono", 13, dim, anchor="middle", track=0.08) + '</g>')
    return o, (x0, y0, w, h)

def callout(c, x1, y1, x2, label, sub, size=22, subsize=14):
    """Leader from a point on the drawing to a note, the way a drawing annotates."""
    return [f'<circle cx="{x1}" cy="{y1}" r="3" fill="{c["red"]}"/>',
            f'<path d="M{x1} {y1}H{x2}" stroke="{c["red"]}" stroke-width="1.25"/>',
            T(label, x2 + 10, y1 + 8, "disp", size, c["ink"]),
            T(sub, x2 + 10, y1 + 8 + subsize + 10, "mono", subsize, c["dim"])]

def mirror(S, c):
    items = [("5,000+", "uses a day"), ("32.4%", "scan-to-pay, AI video"), ("21.6%", "repeat shoots")]
    if S.mobile:
        items = items + [("400+", "templates")]
        H = 1176
        o = frame(S, c, H, "SHEET 3/3")
        o.append(T("CONSUMER  ·  AI PHOTO KIOSK  ·  2023–26", S.L, 96, "mono", 22, c["red"], track=0.04))
        o.append(T("Magic Mirror", S.L - 3, 156, "disp", 50, c["ink"], track=-0.025))
        o += lines(c, ["Self-service AI portraits. I owned the", "experience and the template system,", "and launched the AI video templates."], S.L, 208, 27, 38, c["sub"])
        k, (x, y, w, h) = kiosk(S, c, 72, 696)
        o += k
        o += callout(c, x + w - 18, y + 112, 288, "30 s", "PHOTO TO RESULT", 30, 18)
        o += callout(c, x + w - 48, y + 222, 288, "Print", "OR SAVE TO PHONE", 30, 18)
        o += stat_grid(S, c, items, 792, row=168)
    else:
        H = 600
        o = frame(S, c, H, "SHEET 3 OF 3  ·  CONSUMER")
        k, (x, y, w, h) = kiosk(S, c, 96, 504)
        o += k
        o += callout(c, x + w - 18, y + 112, 264, "400+", "TEMPLATES")
        o += callout(c, x + w - 48, y + 222, 264, "30 s", "PHOTO TO RESULT", subsize=13)
        tx = 432   # 18 grid cells; three columns of 268 end on the right edge
        o.append(T("CONSUMER  ·  AI PHOTO KIOSK  ·  2023 — 2026", tx, 108, "mono", 20, c["red"], track=0.04))
        o.append(T("Magic Mirror", tx - 3, 176, "disp", 56, c["ink"], track=-0.025))
        o += lines(c, ["Self-service AI portraits: scan, pick, shoot, print.",
                       "I owned the experience and the template system, and",
                       "launched the AI video templates in museums and cinemas."], tx, 228, 25, 36, c["sub"])
        o += stat_grid(S, c, items, 396, cols=[432, 696, 960], colw=264)
    o.append("</svg>")
    return "\n".join(o), H

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(HERE), "assets")
    os.makedirs(out, exist_ok=True)
    prs = merged_prs()
    files = {}
    # GitHub rewrites any <source> that names a colour scheme, so width-based variants
    # never reach visitors; only the desktop sheets are written.
    for mobile in (False,):
        S = Sheet(mobile)
        tag = "-m" if mobile else ""
        for t, c in THEMES.items():
            files[f"banner{tag}-{t}.svg"] = banner(S, c, prs)[0]
            files[f"case-textile{tag}-{t}.svg"] = textile(S, c)[0]
            files[f"case-kiosk{tag}-{t}.svg"] = mirror(S, c)[0]
    for name, svg in files.items():   # write only once everything has been drawn
        p = os.path.join(out, name)
        with open(p + ".tmp", "w") as f:
            f.write(svg)
        os.replace(p + ".tmp", p)
    print("merged PRs:", prs, "· files:", len(files))
