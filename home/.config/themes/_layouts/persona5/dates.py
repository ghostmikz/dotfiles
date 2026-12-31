"""The game's dates: the number, the weekday stuck on it, and the month, typed in Phantom Menu, a font."""
import functools, math
from p5 import *
from PIL import Image
DAY = HERE / "img/day"; INFO = FONT["info"]; WEEK = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
SUN, SAT = "#ee0016", "#45bbf1"


@functools.lru_cache(60)
def masks(name):
    """The layers of a date, typed once each: black edge, white backing, ink."""
    q = FONT["art"][name]; (w, h), out = q["size"], []
    for i in range(1 if name.endswith("-dark") else 3): s = cairo.ImageSurface(cairo.FORMAT_A8, w, h); c = cairo.Context(s); stamp(c, q["at"] + i); s.flush(); out.append(s)
    return out


def layer(c, m, col, x=0, y=0): c.set_source_rgba(*hx(col)); c.mask_surface(m, x, y)


def lockup(c, month, day, wd):
    """Month, day and weekday together, as in the corner of the screen while you walk about. About 400 by 270."""
    ink = SUN if wd == 6 else SAT if wd == 5 else "#000000"; m, n, w = masks(f"m{month}"), masks(str(day)), masks(WEEK[wd]); a, b = INFO[str(day)]["size"], INFO[WEEK[wd]]["size"]
    k = 172 / a[1]; q = .42; mk = 150 / m[0].get_height()
    def put(i, col, what):
        c.save()
        if what == "m": c.translate(4, 26); c.scale(mk, mk); layer(c, m[i], col)
        elif what == "d": c.translate(118, 4); c.scale(k, k); layer(c, n[i], col)
        else: c.translate(150, 116); c.scale(q, q); c.rotate(math.radians(-INFO[WEEK[wd]]["turn"] - 11)); layer(c, w[i], col)
        c.restore()
    for what in "dmw": put(0, "#000000", what)
    for what in "dmw": put(1, WHITE, what)
    put(2, "#000000", "m"); put(2, ink, "d"); put(1, WHITE, "w"); put(1, WHITE, "w")
    c.save(); c.translate(150, 116); c.scale(q, q); c.rotate(math.radians(-INFO[WEEK[wd]]["turn"] - 11)); layer(c, w[2], "#000000" if wd < 5 else ink); c.restore()


def strip(c, month, day, wd, tall):
    """The same date in one line, tall high. Returns its width."""
    ink = SUN if wd == 6 else SAT if wd == 5 else "#000000"; x, parts = 0, []
    for n, h, y, lap, turn in ((f"m{month}", 1.0, 0, .16, 0), (str(day), .98, .0, .1, 0), (WEEK[wd], .8, .2, 0, -INFO[WEEK[wd]]["turn"] - 5)):
        m = masks(n); k = tall * h / m[0].get_height() if not turn else tall * .0036 * .78; w, high = m[0].get_width() * k, m[0].get_height() * k; parts.append((m, x, tall * y, k, w, high, turn)); x += w - tall * lap
    def put(p, i, col):
        m, px, py, k, w, high, turn = p; c.save()
        if turn: c.translate(px + w / 2, tall * .56); c.rotate(math.radians(turn)); c.translate(-w / 2, -high / 2)
        else: c.translate(px, py)
        c.scale(k, k); c.set_source_rgba(*hx(col)); c.mask_surface(m[i], 0, 0); c.restore()
    for i, col in ((0, "#000000"), (1, WHITE)): [put(p, i, col) for p in parts]
    put(parts[0], 2, "#000000"); put(parts[1], 2, ink); put(parts[2], 2, "#000000" if wd < 5 else ink); return x
