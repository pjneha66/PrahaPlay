"""Draws every PrahaPlay logo and app icon from one shape.

PrahaPlay — Team Flocks. Black, white and cinematic red.
The mark: a cinematic-red play triangle beside a film strip of four white perforations — a film run into a play button.

Needs: pillow (pip install pillow). No SVG or font tools: the wordmark's outlines are read
straight from the app's font, and the PNGs are drawn with Pillow.
Run:   python3 brand/make.py
"""
import math, pathlib, struct, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
BRAND, RES, DESK = ROOT / "brand", ROOT / "androidApp/src/main/res", ROOT / "desktopApp"
BASE, TOP, WHITE, RED, DEEP, INK = "#07080A", "#15161A", "#FFFFFF", "#E8202E", "#A80F1C", "#07080A"

# --- the mark: a rounded play triangle (cinematic red) and a film strip of four perforations (white), in a 1024 box ---
X, Y0, TIP, Y1, R = 384, 150, 900, 874, 74                  # the triangle: left edge, top, tip, bottom, corner radius
DOT_X, DOT, DOT_R, DOT_GAP = 150, 108, 26, 97.333           # the perforations: left edge, side, corner radius, gap between
SY = (Y0 + Y1) / 2                                          # the mark's own line of symmetry

def _t(a, b): return (a[0] - b[0], a[1] - b[1])
def _unit(v): l = math.hypot(v[0], v[1]); return (v[0] / l, v[1] / l)

def corner(p, a, b, r):
    """Tangent points of a round corner at p, between a and b."""
    u, v = _unit(_t(a, p)), _unit(_t(b, p))
    t = r / math.tan(math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1]))) / 2)
    return (p[0] + u[0] * t, p[1] + u[1] * t), (p[0] + v[0] * t, p[1] + v[1] * t)

f = lambda *ps: " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)

def triangle():
    """The rounded play triangle as one SVG path."""
    top, tip, bot = (X, Y0), (TIP, SY), (X, Y1)
    a0, b0 = corner(top, bot, tip, R)
    a1, b1 = corner(tip, top, bot, R)
    a2, b2 = corner(bot, tip, top, R)
    return (f"M{f(a0)} A{R},{R} 0 0 1 {f(b0)} L{f(a1)} A{R},{R} 0 0 1 {f(b1)} "
            f"L{f(a2)} A{R},{R} 0 0 1 {f(b2)} Z")

def rrect(x, y, w, h, r):
    """A rounded square as one SVG path."""
    return (f"M{x + r:.1f},{y:.1f} L{x + w - r:.1f},{y:.1f} A{r},{r} 0 0 1 {x + w:.1f},{y + r:.1f} "
            f"L{x + w:.1f},{y + h - r:.1f} A{r},{r} 0 0 1 {x + w - r:.1f},{y + h:.1f} "
            f"L{x + r:.1f},{y + h:.1f} A{r},{r} 0 0 1 {x:.1f},{y + h - r:.1f} "
            f"L{x:.1f},{y + r:.1f} A{r},{r} 0 0 1 {x + r:.1f},{y:.1f} Z")

def dots():
    """The four film perforations as one SVG path."""
    return "".join(rrect(DOT_X, Y0 + i * (DOT + DOT_GAP), DOT, DOT, DOT_R) for i in range(4))

TRI, DOTS = triangle(), dots()
MARK_X0, MARK_Y0, MARK_X1, MARK_Y1 = DOT_X, Y0, TIP, Y1     # the mark's bounds in its 1024 box

DEFS = (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{TOP}"/>'
        f'<stop offset="1" stop-color="{BASE}"/></linearGradient></defs>')

def svg(w, h, body, attrs=""): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"{attrs}>{body}</svg>\n'
def two(a=RED, b=WHITE, p=(TRI, DOTS)): return f'<path fill="{a}" d="{p[0]}"/><path fill="{b}" d="{p[1]}"/>'
def centred(s, body, c=512): return f'<g transform="translate({c} {c}) scale({s}) translate(-512 -512)">{body}</g>'

# --- wordmark, as outlines so no font is needed (TrueType's glyf table, read here) ---
FONT = ROOT / "shared/src/commonMain/composeResources/font/display_bold.ttf"

class TrueType:
    def __init__(self, path):
        d = self.data = pathlib.Path(path).read_bytes()
        self.tables = {}
        for i in range(struct.unpack('>H', d[4:6])[0]):
            tag, _, off, ln = struct.unpack('>4sIII', d[12 + i * 16: 28 + i * 16])
            self.tables[tag.decode('ascii')] = (off, ln)
        ho = self.tables['head'][0]; mo = self.tables['maxp'][0]; hho = self.tables['hhea'][0]
        self.upem = struct.unpack('>H', d[ho + 18: ho + 20])[0]
        self.loc_fmt = struct.unpack('>h', d[ho + 50: ho + 52])[0]
        self.glyphs = struct.unpack('>H', d[mo + 4: mo + 6])[0]
        self.hmetrics = struct.unpack('>H', d[hho + 34: hho + 36])[0]
        self.cmap = self._cmap()
        lo = self.tables['loca'][0]
        self.loca = [struct.unpack('>H', d[lo + i * 2: lo + i * 2 + 2])[0] * 2 if self.loc_fmt == 0
                     else struct.unpack('>I', d[lo + i * 4: lo + i * 4 + 4])[0] for i in range(self.glyphs + 1)]

    def _cmap(self):
        d = self.data; co = self.tables['cmap'][0]; best = None
        for i in range(struct.unpack('>H', d[co + 2: co + 4])[0]):
            pid, _, off = struct.unpack('>HHI', d[co + 4 + i * 8: co + 12 + i * 8])
            fmt = struct.unpack('>H', d[co + off: co + off + 2])[0]
            score = (fmt == 12) * 10 + (pid == 3) * 2 + (pid == 0)
            if best is None or score > best[0]: best = (score, co + off, fmt)
        _, o, fmt = best; m = {}
        if fmt == 12:
            for i in range(struct.unpack('>I', d[o + 12: o + 16])[0]):
                s, e, g = struct.unpack('>III', d[o + 16 + i * 12: o + 28 + i * 12])
                for c in range(s, e + 1): m[c] = g + c - s
        else:
            seg = struct.unpack('>H', d[o + 6: o + 8])[0] // 2
            end_c, start_c = o + 14, o + 14 + seg * 2 + 2
            delta, range_o = start_c + seg * 2, start_c + seg * 4
            for i in range(seg):
                e = struct.unpack('>H', d[end_c + i * 2: end_c + i * 2 + 2])[0]
                s = struct.unpack('>H', d[start_c + i * 2: start_c + i * 2 + 2])[0]
                dl = struct.unpack('>h', d[delta + i * 2: delta + i * 2 + 2])[0]
                ro = struct.unpack('>H', d[range_o + i * 2: range_o + i * 2 + 2])[0]
                for c in range(s, e + 1):
                    if c == 0xFFFF: continue
                    if ro == 0: m[c] = (c + dl) & 0xFFFF
                    else:
                        p = range_o + i * 2 + ro + (c - s) * 2
                        g = struct.unpack('>H', d[p: p + 2])[0]
                        m[c] = (g + dl) & 0xFFFF if g else 0
        return m

    def advance(self, gid):
        i = min(gid, self.hmetrics - 1)
        o = self.tables['hmtx'][0] + i * 4
        return struct.unpack('>H', self.data[o: o + 2])[0]

    def contours(self, gid):
        """The glyph's contours as lists of (x, y, on_the_curve), in font units."""
        d = self.data; go = self.tables['glyf'][0]; start, end = self.loca[gid], self.loca[gid + 1]
        if end <= start: return []
        p = go + start; n = struct.unpack('>h', d[p: p + 2])[0]; p += 10
        if n < 0: raise ValueError("composite glyph: not used by the wordmark's letters")
        end_pts = struct.unpack('>%dH' % n, d[p: p + n * 2]); p += n * 2
        p += 2 + struct.unpack('>H', d[p: p + 2])[0]
        total = end_pts[-1] + 1 if n else 0; flags = []
        while len(flags) < total:
            fl = d[p]; p += 1; flags.append(fl)
            if fl & 8: flags += [fl] * d[p]; p += 1
        def coords(short, same):
            nonlocal p
            out = []; v = 0
            for fl in flags:
                if fl & short: dv = d[p]; p += 1; v += dv if (fl & same) else -dv
                elif not (fl & same): v += struct.unpack('>h', d[p: p + 2])[0]; p += 2
                out.append(v)
            return out
        xs, ys = coords(2, 16), coords(4, 32)
        out, i = [], 0
        for e in end_pts:
            out.append([(xs[j], ys[j], bool(flags[j] & 1)) for j in range(i, e + 1)]); i = e + 1
        return out

F = TrueType(FONT)

def _contour(pts, g):
    n = len(pts)
    first = next((i for i, q in enumerate(pts) if q[2]), None)
    if first is None:
        new = []
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            new += [(a[0], a[1], False), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, True)]
        pts, n, first = new, len(new), 1
    pts = pts[first:] + pts[:first]
    X0, Y0 = g(*pts[0][:2]); out = [f"M{X0:.1f} {Y0:.1f}"]; i = 1
    while i < n:
        x, y, on = pts[i]
        if on:
            X0, Y0 = g(x, y); out.append(f"L{X0:.1f} {Y0:.1f}"); i += 1
        else:
            nx, ny, non = pts[(i + 1) % n]
            if non:
                cx, cy = g(x, y); X0, Y0 = g(nx, ny); out.append(f"Q{cx:.1f} {cy:.1f} {X0:.1f} {Y0:.1f}"); i += 2
            else:
                cx, cy = g(x, y); X0, Y0 = g((x + nx) / 2, (y + ny) / 2); out.append(f"Q{cx:.1f} {cy:.1f} {X0:.1f} {Y0:.1f}"); i += 1
    out.append("Z")
    return "".join(out)

def text(s, size, x, y):
    """(path, x after the text); y is the baseline."""
    k = size / F.upem; d = ""
    for ch in s:
        gid = F.cmap[ord(ch)]
        d += "".join(_contour(c, lambda px, py, ox=x: (ox + px * k, y - py * k)) for c in F.contours(gid) if c)
        x += F.advance(gid) * k - size * .012
    return d, x

CAP = max(y for c in F.contours(F.cmap[ord("P")]) for _, y, on in c if on) / F.upem

def lockup(size, x, cy, ms):
    """Mark and name in a row, centred on cy. Returns the mark's group, the two names' paths, and the x after them."""
    by = cy + CAP * size / 2
    tx = x - MARK_X0 * ms / 1024; ty = cy - (MARK_Y0 + MARK_Y1) / 2 * ms / 1024; s = ms / 1024
    a, nx = text("Praha", size, x + ms * .69 + size * .17, by)
    b, nx = text("Play", size, nx, by)
    return (tx, ty, s), a, b, nx

def logo(ink, accent, low):
    m, a, b, end = lockup(200, 40, 160, 300)
    return svg(round(end + 40), 320, f'<g transform="translate({m[0]:.2f} {m[1]:.2f}) scale({m[2]:.5f})">{two(accent, low)}</g>'
               f'<path fill="{ink}" d="{a}"/><path fill="{accent}" d="{b}"/>')

def write(p, s): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s)

# --- raster: drawn with Pillow from the same geometry (4x, then shrunk, so the edges are smooth) ---
def _hex(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))

ANTLER = ('<path d="M0,0 C-20,-90 -10,-170 40,-230" /><path d="M-8,-100 L-80,-150" /><path d="M10,-170 L-40,-240" /><path d="M14,-160 L90,-200" />')
def antlers(): return "".join(f'<g transform="translate({x} {y}) scale({s:.1f} 1.3)" stroke="#9A6A3C" stroke-width="34" stroke-linecap="round" fill="none">{ANTLER}</g>'
                               for x, y, s in ((470, 300, -1.0), (600, 400, 1.0)))
NOSESVG = f'<circle cx="{TIP - 4}" cy="{SY}" r="78" fill="#E8303F"/><circle cx="{TIP - 28}" cy="{SY - 28}" r="20" fill="#fff" fill-opacity=".7"/>'

def _raster(size, style, ground, mark, antlers_on=False, nose_on=False):
    from PIL import Image, ImageDraw
    S = 4; N = size * S
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    top, bot = _hex(ground[0]), _hex(ground[1]); t0, t1 = _hex(mark[0]), _hex(mark[1])
    inset, rx = {"square": (0, 0), "win": (0, 210), "mac": (100, 185)}[style]
    rx = int(rx / 1024 * N); x0 = int(inset / 1024 * N); x1 = N - x0
    grad = Image.new("RGBA", (N, N)); gd = ImageDraw.Draw(grad)
    for y in range(N):
        k = (y - x0) / max(1, x1 - x0 - 1)
        gd.line([(0, y), (N, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * max(0.0, min(1.0, k))) for i in range(3)) + (255,))
    if rx:
        mask = Image.new("L", (N, N), 0); ImageDraw.Draw(mask).rounded_rectangle([x0, x0, x1, x1], rx, fill=255)
        img.paste(grad, (0, 0), mask)
    else:
        img.paste(grad, (0, 0))
    d = ImageDraw.Draw(img)
    sc = {"square": .84, "win": .95, "mac": .74}[style]
    def pt(x, y): return ((512 + (x - 512) * sc) / 1024 * N, (512 + (y - 512) * sc) / 1024 * N)
    if antlers_on:
        layer = Image.new("RGBA", (N, N), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        paths = [[(0, 0), (-20, -90), (-10, -170), (40, -230)], [(-8, -100), (-80, -150)], [(10, -170), (-40, -240)], [(14, -160), (90, -200)]]
        for ox, oy, ss in ((470, 300, -1.0), (600, 400, 1.0)):
            def mp(x, y): return pt(ox + x * ss, oy + y * 1.3)
            beam = []
            for s in range(21):
                u = s / 20; p0, p1, p2, p3 = paths[0]
                beam.append(mp((1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * p1[0] + 3 * (1 - u) * u * u * p2[0] + u ** 3 * p3[0],
                               (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * p1[1] + 3 * (1 - u) * u * u * p2[1] + u ** 3 * p3[1]))
            ld.line(beam, fill=(154, 106, 60, 255), width=max(1, int(34 * sc / 1024 * N)), joint="curve")
            for path in paths[1:]:
                ld.line([mp(*path[0]), mp(*path[1])], fill=(154, 106, 60, 255), width=max(1, int(34 * sc / 1024 * N)))
        img.alpha_composite(layer); d = ImageDraw.Draw(img)
    layer = Image.new("RGBA", (N, N), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    verts = [(X, Y0), (TIP, SY), (X, Y1)]; poly = []
    for i, p in enumerate(verts):                       # each corner's fillet arc, sampled: the same curve the SVG draws
        a, b = verts[i - 1], verts[(i + 1) % 3]
        u, v = _unit(_t(a, p)), _unit(_t(b, p))
        ang = math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1])))     # the corner's inside angle
        t = R / math.tan(ang / 2); bis = _unit((u[0] + v[0], u[1] + v[1])); c = (p[0] + bis[0] * R / math.sin(ang / 2), p[1] + bis[1] * R / math.sin(ang / 2))
        ain, aout = (p[0] + u[0] * t, p[1] + u[1] * t), (p[0] + v[0] * t, p[1] + v[1] * t)
        a1 = math.atan2(ain[1] - c[1], ain[0] - c[0]); a2 = math.atan2(aout[1] - c[1], aout[0] - c[0])
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        for st in range(17):
            ang2 = a1 + da * st / 16
            poly.append(pt(c[0] + R * math.cos(ang2), c[1] + R * math.sin(ang2)))
    ld.polygon(poly, fill=t0 + (255,))
    img.alpha_composite(layer); d = ImageDraw.Draw(img)
    for i in range(4):
        ax, ay = pt(DOT_X, Y0 + i * (DOT + DOT_GAP)); bx, by = pt(DOT_X + DOT, Y0 + i * (DOT + DOT_GAP) + DOT)
        d.rounded_rectangle([ax, ay, bx, by], DOT_R * sc / 1024 * N, fill=t1 + (255,))
    if nose_on:
        nx, ny = pt(TIP - 4, SY); rr = 78 * sc / 1024 * N
        d.ellipse([nx - rr, ny - rr, nx + rr, ny + rr], fill=(232, 48, 63, 255))
        d.ellipse([nx - rr * .55, ny - rr * .55, nx - rr * .05, ny - rr * .05], fill=(255, 255, 255, 180))
    return img.resize((size, size), Image.LANCZOS)

def png(out, n, style="square", ground=(TOP, BASE), mark=(RED, WHITE), antlers_on=False, nose_on=False):
    out.parent.mkdir(parents=True, exist_ok=True)
    _raster(n, style, ground, mark, antlers_on, nose_on).save(out)

# --- vector masters ---
write(BRAND / "mark.svg", svg(1024, 1024, two()))
write(BRAND / "mark-mono.svg", svg(1024, 1024, two("#000", "#000")))
write(BRAND / "icon.svg", svg(1024, 1024, DEFS + '<rect width="1024" height="1024" fill="url(#bg)"/>' + centred(.84, two())))
write(BRAND / "icon-mac.svg", svg(1024, 1024, DEFS + '<defs><filter id="s" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="10" stdDeviation="10" flood-opacity=".3"/></filter></defs>'
    f'<rect x="100" y="100" width="824" height="824" rx="185" fill="{BASE}" filter="url(#s)"/><rect x="100" y="100" width="824" height="824" rx="185" fill="url(#bg)"/>'
    '<rect x="102" y="102" width="820" height="820" rx="183" fill="none" stroke="#fff" stroke-opacity=".09" stroke-width="4"/>' + centred(.74, two())))
def win(r, s, p=(TRI, DOTS)):
    return svg(1024, 1024, DEFS + f'<rect width="1024" height="1024" rx="{r}" fill="url(#bg)"/>' + centred(s, two(p=p)))
write(BRAND / "icon-win.svg", win(210, .95))
write(BRAND / "icon-small.svg", win(190, 1.08))             # the roomier mark, for 16 to 32 px
write(BRAND / "logo-on-dark.svg", logo(WHITE, RED, WHITE))
write(BRAND / "logo-on-light.svg", logo(INK, DEEP, INK))

# --- Android ---
def vec(w, h, vw, vh, body): return f'<!-- Made by brand/make.py -->\n<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="{w}dp" android:height="{h}dp" android:viewportWidth="{vw}" android:viewportHeight="{vh}">\n{body}</vector>\n'
def vp(c, d): return f'    <path android:fillColor="{c}" android:pathData="{d}"/>\n'
def vg(x, y, s, body): return f'    <group android:translateX="{x:.3f}" android:translateY="{y:.3f}" android:scaleX="{s:.5f}" android:scaleY="{s:.5f}">\n{body}    </group>\n'
S = .066; off = 54 - 512 * S
write(RES / "drawable/ic_fg.xml", vec(108, 108, 108, 108, vg(off, off, S, vp(RED, TRI) + vp(WHITE, DOTS))))
write(RES / "drawable/ic_mono.xml", vec(108, 108, 108, 108, vg(off, off, S, vp("#FFFFFF", TRI) + vp("#FFFFFF", DOTS))))
write(RES / "drawable/ic_bg.xml", f'<!-- Made by brand/make.py -->\n<shape xmlns:android="http://schemas.android.com/apk/res/android"><gradient android:angle="270" android:startColor="{TOP}" android:endColor="{BASE}"/></shape>\n')
write(RES / "mipmap-anydpi-v26/ic_launcher.xml", '<!-- Made by brand/make.py -->\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@drawable/ic_bg"/>\n    <foreground android:drawable="@drawable/ic_fg"/>\n    <monochrome android:drawable="@drawable/ic_mono"/>\n</adaptive-icon>\n')
for dn, n in dict(mdpi=48, hdpi=72, xhdpi=96, xxhdpi=144, xxxhdpi=192).items():
    png(RES / f"mipmap-{dn}/ic_launcher.png", n, "win")   # Android 7
m, a, b, end = lockup(40, 0, 90, 70); sh = (320 - end) / 2
m, a, b, _ = lockup(40, sh, 90, 70)
write(RES / "drawable/banner.xml", vec(320, 180, 320, 180, vp(BASE, "M0,0h320v180h-320z") + vg(*m, vp(RED, TRI) + vp(WHITE, DOTS)) + vp(WHITE, a) + vp(RED, b)))
write(BRAND / "banner.svg", svg(320, 180, f'<rect width="320" height="180" fill="{BASE}"/><g transform="translate({m[0]:.2f} {m[1]:.2f}) scale({m[2]:.5f})">{two()}</g><path fill="{WHITE}" d="{a}"/><path fill="{RED}" d="{b}"/>'))
png(BRAND / "play-store-512.png", 512)
png(BRAND / "icon-1024.png", 1024)

# --- Mac and Windows ---
(DESK / "icons").mkdir(exist_ok=True)
png(DESK / "src/main/resources/icon.png", 256, "win")
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); sizes = [16, 20, 24, 32, 40, 48, 64, 128, 256]
    for n in sizes: png(t / f"{n}.png", n, "win")
    from PIL import Image
    Image.open(t / "256.png").save(DESK / "icons/icon.ico", sizes=[(n, n) for n in sizes])
    # the .icns itself: PNG chunks (icp4…ic14), as Finder writes it, with no tool needed
    icns = b""
    for kind, n in (("icp4", 16), ("icp5", 32), ("icp6", 64), ("ic07", 128), ("ic08", 256), ("ic09", 512), ("ic10", 1024)):
        png(t / f"icns-{n}.png", n, "mac")
        data = (t / f"icns-{n}.png").read_bytes()
        icns += kind.encode() + struct.pack(">I", len(data) + 8) + data
    (DESK / "icons/icon.icns").write_bytes(b"icns" + struct.pack(">I", len(icns) + 8) + icns)

# --- Other icons: the person's choice (Settings › Appearance › Theme › App icon), and Christmas's Reindeer ---
VARIANTS = {  # name: (ground top, ground bottom, the mark's triangle, its perforations)
    "ivory": ("#FBF8F1", "#ECE6D8", DEEP, "#111114"),
    "mono": ("#000000", "#000000", WHITE, "#9A9AA2"),
    "sunset": ("#FF9A4D", "#E2366F", "#FFF1C9", WHITE),
    "ocean": ("#13508F", "#071A33", WHITE, RED),
    "reindeer": ("#2A3B2E", "#0D1610", RED, WHITE),
}
def ground(v, rx=0, inset=0):
    t, b = VARIANTS[v][:2]; n = 1024 - 2 * inset
    return (f'<defs><linearGradient id="g{v}" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{t}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>'
            f'<rect x="{inset}" y="{inset}" width="{n}" height="{n}" rx="{rx}" fill="url(#g{v})"/>')
def marked(v, s):
    a, b = VARIANTS[v][2:]
    if v == "reindeer": return f'<g transform="translate(512 512) scale({s * .79:.3f}) translate(-512 -512)">{antlers()}{two(a, b)}{NOSESVG}</g>'
    return centred(s, two(a, b))
for v in VARIANTS:
    top_, bot_, tri_, dot_ = VARIANTS[v]
    write(BRAND / f"icon-{v}.svg", svg(1024, 1024, ground(v) + marked(v, .84)))                                   # iPhone (it rounds it)
    write(BRAND / f"icon-{v}-win.svg", svg(1024, 1024, ground(v, 210) + marked(v, .95)))                         # a window's, Windows' and Linux's
    write(BRAND / f"icon-{v}-mac.svg", svg(1024, 1024, ground(v, 185, 100) + marked(v, .74)))                    # the Mac's Dock
    name = v.capitalize()
    write(ROOT / f"iosApp/Assets.xcassets/{name}.appiconset/Contents.json", '{"images":[{"filename":"icon.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}}')
    png(ROOT / f"iosApp/Assets.xcassets/{name}.appiconset/icon.png", 1024, "square", (top_, bot_), (tri_, dot_), v == "reindeer", v == "reindeer")
    png(DESK / f"src/main/resources/icons/{v}.png", 256, "win", (top_, bot_), (tri_, dot_), v == "reindeer", v == "reindeer")
    png(DESK / f"src/main/resources/icons/{v}-mac.png", 512, "mac", (top_, bot_), (tri_, dot_), v == "reindeer", v == "reindeer")
    if v == "reindeer": continue
    write(RES / f"drawable/ic_{v}_fg.xml", vec(108, 108, 108, 108, vg(off, off, S, vp(tri_, TRI) + vp(dot_, DOTS))))
    write(RES / f"drawable/ic_{v}_bg.xml", f'<!-- Made by brand/make.py -->\n<shape xmlns:android="http://schemas.android.com/apk/res/android"><gradient android:angle="270" android:startColor="{top_}" android:endColor="{bot_}"/></shape>\n')
    write(RES / f"mipmap-anydpi-v26/ic_launcher_{v}.xml", f'<!-- Made by brand/make.py -->\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@drawable/ic_{v}_bg"/>\n    <foreground android:drawable="@drawable/ic_{v}_fg"/>\n    <monochrome android:drawable="@drawable/ic_mono"/>\n</adaptive-icon>\n')
    for dn, n in dict(mdpi=48, hdpi=72, xhdpi=96, xxhdpi=144, xxxhdpi=192).items():
        png(RES / f"mipmap-{dn}/ic_launcher_{v}.png", n, "win", (top_, bot_), (tri_, dot_))
png(DESK / "src/main/resources/icons/classic-mac.png", 512, "mac")
png(ROOT / "iosApp/Assets.xcassets/AppIcon.appiconset/icon.png", 1024)   # the iPhone's Classic icon, the same as icon.svg

# --- the in-app logo (shared/src/commonMain/kotlin/Logo.kt), from the same paths as brand/logo-on-dark.svg ---
m, a, b, end = lockup(200, 40, 160, 300)
LW = round(end + 40)
LOGO_KT = f'''package com.teamflocks.flockplay

import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.vector.*
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

// Made by brand/make.py from the shapes of brand/logo-on-dark.svg: change it there, not here.
private const val TRI = "{TRI}"
private const val DOTS = "{DOTS}"
private const val NAME = "{a}"
private const val PLAY = "{b}"

/** The same shapes, for the opening animation (Opening.kt), which draws each part by itself. */
internal const val LOGO_TOP = TRI
internal const val LOGO_STREAM = DOTS
internal const val LOGO_NAME = NAME
internal const val LOGO_LAH = PLAY

private fun logo(leaf: Color, ink: Color) = ImageVector.Builder("logo", {LW}.0f.dp, 320.0f.dp, {LW}.0f, 320.0f).apply {{
    fun nodes(d: String) = PathParser().parsePathString(d).toNodes()
    addGroup(translationX = {m[0]:.2f}f, translationY = {m[1]:.2f}f, scaleX = {m[2]:.5f}f, scaleY = {m[2]:.5f}f)
    addPath(nodes(TRI), fill = SolidColor(leaf)); addPath(nodes(DOTS), fill = SolidColor(ink))
    clearGroup()
    addPath(nodes(NAME), fill = SolidColor(ink)); addPath(nodes(PLAY), fill = SolidColor(leaf))
}}.build()

/** The mark and the name, in their own colours whatever the theme: cinematic red and white on dark, deep red and black on light. */
@Composable
fun Logo(height: Dp, modifier: Modifier = Modifier) {{
    val light = Ink.light
    val v = remember(light) {{ if (light) logo(Color(0xFF{DEEP[1:]}), Color(0xFF{INK[1:]})) else logo(Color(0xFF{RED[1:]}), Color(0xFF{WHITE[1:]})) }}
    Image(rememberVectorPainter(v), "PrahaPlay", modifier.size(height * ({LW}.0f / 320.0f), height))
}}

/** The mark alone (no name), in one [colour]: on a poster that has no picture. */
fun markVector(colour: Color) = ImageVector.Builder("mark", {MARK_X1 - MARK_X0}.0f.dp, {MARK_Y1 - MARK_Y0}.0f.dp, {MARK_X1 - MARK_X0}.0f, {MARK_Y1 - MARK_Y0}.0f).apply {{
    fun nodes(d: String) = PathParser().parsePathString(d).toNodes()
    // The shapes span x {MARK_X0}…{MARK_X1}, y {MARK_Y0}…{MARK_Y1} in their own units.
    addGroup(translationX = -{MARK_X0}f, translationY = -{MARK_Y0}f)
    addPath(nodes(TRI), fill = SolidColor(colour)); addPath(nodes(DOTS), fill = SolidColor(colour))
    clearGroup()
}}.build()

/** The mark in an app icon's box (1024 square, as brand/make.py draws it): its shapes in [top] and [dots], at 0.84 about the middle. */
fun iconMark(top: Color, dots: Color) = ImageVector.Builder("icon", 1024.0f.dp, 1024.0f.dp, 1024.0f, 1024.0f).apply {{
    fun nodes(d: String) = PathParser().parsePathString(d).toNodes()
    addGroup(pivotX = 512f, pivotY = 512f, scaleX = .84f, scaleY = .84f)
    addPath(nodes(TRI), fill = SolidColor(top)); addPath(nodes(DOTS), fill = SolidColor(dots))
    clearGroup()
}}.build()
'''
write(ROOT / "shared/src/commonMain/kotlin/Logo.kt", LOGO_KT)
print("PrahaPlay brand: wrote SVGs, Android vectors, iOS/desktop icons and Logo.kt")
