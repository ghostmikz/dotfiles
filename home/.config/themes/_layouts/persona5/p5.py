"""Persona 5 lettering and paper shapes, shared by everything in this layout."""
import functools, importlib.machinery, json, math, random, sys
from pathlib import Path
import cairo, gi
for n, v in (("Gtk", "3.0"), ("Gdk", "3.0"), ("Pango", "1.0"), ("PangoCairo", "1.0")): gi.require_version(n, v)
from gi.repository import Pango, PangoCairo
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; P3 = HERE.parent / "persona"


def borrow(name):
    """Persona 3's version of a part, to build on."""
    return importlib.machinery.SourceFileLoader("p3" + name.split(".")[0], str(P3 / name)).load_module()


hud = borrow("hud.py"); hx, text = hud.hx, hud.text
RED, BLACK, WHITE, GREY, CYAN, PALE = "#e60012", "#000000", "#ffffff", "#8f8f8f", "#1fffff", "#e6ffe0"
PAD = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 1, 1))
clamp = lambda v: min(1, max(0, v))
out = lambda p: 1 - (1 - clamp(p)) ** 4


def poly(c, pts, col=None):
    c.new_path(); [c.line_to(*p) for p in pts]; c.close_path()
    if col: c.set_source_rgba(*(hx(col) if isinstance(col, str) else col)); c.fill()


def star(c, x, y, r, col=None, turn=0, inner=.45):
    poly(c, [(x + (r if i % 2 == 0 else r * inner) * math.sin(turn + math.pi * i / 5), y - (r if i % 2 == 0 else r * inner) * math.cos(turn + math.pi * i / 5)) for i in range(10)], col)


FONT = json.loads((HERE / "font.json").read_text())   # what is where in Phantom Menu, the font with the game's own lettering
SMOOTH = cairo.FontOptions(); SMOOTH.set_hint_style(cairo.HINT_STYLE_NONE); SMOOTH.set_hint_metrics(cairo.HINT_METRICS_OFF)


def glyph(c, s, font, px):
    """A letter ready to draw, and the box its ink fills."""
    l = PangoCairo.create_layout(c); PangoCairo.context_set_font_options(l.get_context(), SMOOTH); d = Pango.FontDescription(font); d.set_absolute_size(px * Pango.SCALE); l.set_font_description(d); l.set_text(s, -1); return l, l.get_pixel_extents()[0]


def stamp(c, at, x=0, y=0):
    """One layer of a date, or COMMAND, with its top left corner at x, y and in its own size."""
    l, _ = glyph(c, chr(at), "Phantom Menu", 1024); c.move_to(x, y - l.get_baseline() / Pango.SCALE); PangoCairo.show_layout(c, l)


def cut(c, s, px, ink=WHITE, paper=BLACK, edge=None, accent=None):
    """A word in the pause menu's lettering, stuck down on black. The same word always looks the same.

    Draws with the word's middle on y = 0, starting at x = 0, and returns its width. Nothing is drawn if ink is None.
    It is typed in Phantom Menu, which has several of most letters; B, H, J, W, X, Z and signs come from fonts like the ones the game cuts up.
    """
    rnd, x, new, bits, used = random.Random(s.lower()), px * .16, True, [], {}
    for ch in s:
        if ch == " ": x += px * .3; new = True; continue
        num, real = ch.isdigit(), ch.isalnum(); tall = px * .76 * (.98 if num else 1.18 if new else rnd.uniform(.84, .95)); turn = 0 if num else math.radians(rnd.uniform(-3, 3)); pick = FONT["letters"].get(ch.upper())
        if pick: order = used.setdefault(ch.upper(), rnd.sample(pick, len(pick)) if not new else sorted(pick, key=lambda q: -q[1] - rnd.random() * 40)); q = order.pop(0); order.append(q); l, box = glyph(PAD, chr(q[0]), "Phantom Menu", px)
        else: l, box = glyph(PAD, ch.upper(), rnd.choice(("C059 Bold", "Archivo Black", "URW Bookman Semi-Bold")) if real else "Archivo Black", px)
        k = (tall if real else px * .76) / max(1, box.height if real else px * .73); w, h = box.width * k, box.height * k
        low = px * .4 - h / 2 if real or ch in ".,_" else 0; bits.append(((l, box), k, x, w, h, turn, low + rnd.uniform(-.03, .03) * px * (not num), [rnd.uniform(.07, .19) * px for _ in range(8)])); x += w + px * .05; new = False
    if ink is None: return x + px * .12
    def corner(w, h, j, extra=0):
        a = [v + extra for v in j]; return ((-w / 2 - a[0], -h / 2 - a[1]), (w / 2 + a[2], -h / 2 - a[3]), (w / 2 + a[4], h / 2 + a[5]), (-w / 2 - a[6], h / 2 + a[7]))
    def each(fn):
        for b in bits: c.save(); c.translate(b[2] + b[3] / 2, b[6]); c.rotate(b[5]); fn(*b); c.restore()
    if edge: each(lambda what, k, bx, w, h, t, dy, j: poly(c, corner(w, h, j, px * .055), edge))
    if paper: each(lambda what, k, bx, w, h, t, dy, j: poly(c, corner(w, h, j), paper))
    def letter(what, k, bx, w, h, t, dy, j):
        l, box = what; c.set_source_rgba(*hx(ink)); c.scale(k, k); c.move_to(-box.x - box.width / 2, -box.y - box.height / 2); PangoCairo.show_layout(c, l)
    each(letter); return x + px * .12


def name(c, s, px, x, y, col=WHITE, mid=False):
    """Names in lists: the game's heavy flared type. Returns the width."""
    w = text(c, s, "P052 Bold", px, -9999, 0, hx(col)); x -= w / 2 if mid else 0
    text(c, s, "P052 Bold", px, x, y, hx(col), edge=hx(col), width=px * .045); return w


def caption(c, s, px, x, y, mid=True):
    """The line under COMMAND and the words on the key hints: black round the letters, white round that."""
    f = "Nimbus Sans Narrow Bold Oblique"; w = text(c, s, f, px, -9999, 0, hx(WHITE)); x -= w / 2 if mid else 0
    text(c, s, f, px, x, y, None, edge=hx(WHITE), width=px * .52); c.new_path(); text(c, s, f, px, x, y, hx(WHITE), edge=hx(BLACK), width=px * .34); return w


def keys(c, right, y, parts, k=1):
    """Key hints, right to left: a black key with a white rim, then what it does."""
    x = right; f = "Nimbus Sans Narrow Bold"
    for key, what in reversed(parts):
        w = text(c, what, f, 38 * k, -9999, 0, hx(WHITE)); r = random.Random(what); n = max(2, len(what) // 2)
        def paper(e): return [(x - w - 7 * k - e + (w + 14 * k + 2 * e) * i / n, y - 20 * k - e - r2.uniform(0, 7) * k) for i in range(n + 1)] + [(x + 7 * k + e - (w + 14 * k + 2 * e) * i / n, y + 20 * k + e + r2.uniform(0, 6) * k) for i in range(n + 1)]
        for e, col in ((4 * k, WHITE), (0, BLACK)): r2 = random.Random(what); poly(c, paper(e), col)
        c.save(); c.translate(x - w / 2, y); c.rotate(-.04); text(c, what, f, 38 * k, -w / 2, 13 * k, hx(WHITE)); c.restore(); x -= w + 20 * k
        b = 58 * k; kw = max(b, text(c, key, "Archivo Bold", 23 * k, -9999, 0, hx(WHITE)) + 24 * k)
        for e, col in ((0, WHITE), (4 * k, BLACK)): c.rectangle(x - kw + e, y - b / 2 + e, kw - 2 * e, b - 2 * e); c.set_source_rgba(*hx(col)); c.fill()
        text(c, key, "Archivo Bold", 23 * k, x - kw / 2 - (kw - 24 * k) / 2 if kw > b else x - kw / 2 - text(c, key, "Archivo Bold", 23 * k, -9999, 0, hx(WHITE)) / 2, y + 8 * k, hx("#d8d8d8")); x -= kw + 18 * k
    return x


def shards(w, h, t, seed=0):
    """The two sheets of colour that drift behind the chosen word, cyan and red, as corners round a w by h word."""
    r = random.Random(seed); v = lambda x, y, dx, dy: (x * w + dx * h * math.sin(t * r.uniform(1.5, 2.6) + r.uniform(0, 6)), y * h + dy * h * math.sin(t * r.uniform(1.5, 2.6) + r.uniform(0, 6)))
    flip = r.random() < .5; cy = [v(-.1, .6, .4, .08), v(.1, -.55, .5, .1), v(1.12, -.85, .45, .2), v(1.0, .55, .35, .1)]; re = [v(-.13, -.5, .35, .2), v(1.02, -.6, .3, .12), v(1.16, .12, .5, .22), v(.06, .68, .4, .12)]
    return [[(w - x, y) for x, y in q] for q in (cy, re)] if flip else (cy, re)


def glow(c, pic, black, w, h, t, seed=0):
    """The chosen word: letters turn red under the red sheet, cyan under the cyan one, and pale where both lie. pic and black are masks, their word at 0, 0, or as large as c with no place given."""
    def lay(q):
        if q[1] is None: c.save(); c.identity_matrix(); c.mask_surface(q[0], 0, 0); c.restore()   # already tilted and in place
        else: c.mask_surface(*q)
    cy, re = shards(w, h, t, seed)
    def both(): poly(c, cy); c.clip(); poly(c, re); c.clip()
    poly(c, cy, "#1fffff"); poly(c, re, "#ff0029"); c.save(); both(); c.set_source_rgba(*hx("#1a0026")); c.paint(); c.restore()
    c.set_source_rgba(0, 0, 0, 1); lay(black); c.set_source_rgba(1, 1, 1, 1); lay(pic)
    for q, col in ((cy, "#1fffff"), (re, "#ff0029")): c.save(); poly(c, q); c.clip(); c.set_source_rgba(*hx(col)); lay(pic); c.restore()
    c.save(); both(); c.set_source_rgba(*hx(PALE)); lay(pic); c.restore()


@functools.lru_cache(300)
def fit(s, px, room):
    """The size at which a word fits the room."""
    w = cut(PAD, s, px, None); return px * min(1, room / w)


def torn(c, W, y, col, seed, deep=7, step=46, top=0):
    """A strip of paper from the top edge, cut by hand along the bottom."""
    r, pts, x = random.Random(seed), [(0, top), (W, top)], W
    while x > 0: pts.append((x, y + r.uniform(-deep, deep))); x -= r.uniform(step * .5, step * 1.6)
    poly(c, pts + [(0, y + r.uniform(-deep, deep))], col)


def starfield(W, H, seed=5):
    """Nested black, white and grey stars, as behind Joker in the pause menu. Repeats when tiled.
    img/stars.png is starfield(1200, 1200), kept because it is slow to draw."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); c.set_source_rgb(1, 1, 1); c.paint(); r = random.Random(seed); spots = []
    for size, step in ((230, 200), (130, 300)):   # big ones on a loose grid so nothing stays empty, then small ones on top
        a, b = round(W / step), round(H / step)
        some = [((i + r.uniform(.1, .9)) * W / a, (j + r.uniform(.1, .9)) * H / b, size * r.uniform(.75, 1.1), r.uniform(-.5, .5), "#0a0a0a" if r.random() < .68 else "#6a6a6a") for i in range(a) for j in range(b)]
        r.shuffle(some); spots += some
    for x, y, R, turn, col in spots:
        for dx in (-W, 0, W):
            for dy in (-H, 0, H):
                if not (-R < x + dx < W + R and -R < y + dy < H + R): continue
                for i, q in enumerate((1.06, 1, .87, .74, .61, .48, .35, .22, .11)): star(c, x + dx, y + dy, R * q, "#ffffff" if i % 2 == 0 else col, turn, .56)
    return s


def png(name, w=None):
    """A picture from img, scaled to a width once."""
    if name.endswith(".png"):
        s = cairo.ImageSurface.create_from_png(str(HERE / "img" / name))
        if w is None or round(w) == s.get_width(): return s
    from gi.repository import Gdk, GdkPixbuf
    pb = GdkPixbuf.Pixbuf.new_from_file(str(HERE / "img" / name)); z = (w or pb.get_width()) / pb.get_width()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, round(pb.get_width() * z), round(pb.get_height() * z)); c = cairo.Context(s); c.scale(z, z)
    Gdk.cairo_set_source_pixbuf(c, pb, 0, 0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); return s
