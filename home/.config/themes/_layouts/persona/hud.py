"""Persona 3 Reload date display and helpers, shared by the bar, the menu and the theme cards."""
import math, time
from pathlib import Path
import cairo, gi
gi.require_version("Pango", "1.0"); gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo
hx = lambda h, a=1: (*(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)), a)


def text(cr, s, font, px, x, y, col, right=False, edge=None, width=3, track=0):
    """Text with its baseline at y, and an outline if asked for. Returns its width."""
    l = PangoCairo.create_layout(cr); f = Pango.FontDescription(font); f.set_absolute_size(px * Pango.SCALE); l.set_font_description(f)
    a = Pango.AttrList(); a.insert(Pango.attr_letter_spacing_new(int(track * Pango.SCALE))); l.set_attributes(a); l.set_text(s, -1)
    w = l.get_size()[0] / Pango.SCALE
    cr.move_to(x - w if right else x, y - l.get_baseline() / Pango.SCALE)
    if edge:
        PangoCairo.layout_path(cr, l); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_width(width); cr.set_source_rgba(*edge); cr.stroke()
        cr.move_to(x - w if right else x, y - l.get_baseline() / Pango.SCALE)
    if col: cr.set_source_rgba(*col); PangoCairo.show_layout(cr, l)
    else: PangoCairo.layout_path(cr, l)
    return w


def daypart(h):
    return ("Dark Hour" if h == 0 else "Late Night" if h < 5 else "Early Morning" if h < 8 else "Morning" if h < 12 else "Lunchtime" if h < 13
            else "Afternoon" if h < 15 else "After School" if h < 18 else "Evening" if h < 22 else "Late Night")


def moon(c, x, y, r, frac, lit, dark):
    c.new_path(); c.arc(x, y, r, 0, 7); c.set_source_rgba(*dark); c.fill(); k = math.cos(2 * math.pi * frac)
    c.save(); c.translate(x, y); c.scale(1 if frac <= .5 else -1, 1); c.arc(0, 0, r, -math.pi / 2, math.pi / 2)
    for i in range(41): a = math.pi / 2 - math.pi * i / 40; c.line_to(r * k * math.cos(a), r * math.sin(a))
    c.close_path(); c.restore(); c.set_source_rgba(*lit); c.fill()


def moon_age(): return (time.time() - 947182440) / 86400 % 29.530588   # days since a known new moon


def date(cr, W=330, H=62):
    d = time.localtime()
    word = "WEEKEND" if d.tm_wday > 4 else "WEEKDAY"
    big = lambda col: text(cr, word, "Archivo Black", 61, 22, 41, col, track=-3)
    big(hx("#141c5c"))
    def wave(top, bottom, a, ph, col):
        cr.move_to(0, top + a * math.sin(ph))
        for x in range(0, W + 4, 4): cr.line_to(x, top + a * math.sin(ph + x / 46))
        for x in range(W + 4, -1, -4): cr.line_to(x, bottom + a * .8 * math.sin(ph * 1.7 + x / 60))
        cr.close_path()
        g = cairo.LinearGradient(0, 0, 70, 0); g.add_color_stop_rgba(0, *col[:3], 0); g.add_color_stop_rgba(1, *col); cr.set_source(g)
    cr.push_group()   # the water
    for w in ((15, 50, 5, .4, hx("#1450e6", .75)), (20, 56, 4, 2.6, hx("#0a28e6", .8)), (18, 44, 6, 4.4, hx("#0a3cff", .7))): wave(*w); cr.fill()
    water = cr.pop_group()
    cr.set_source(water); cr.paint()
    cr.push_group(); big(None); g = cairo.LinearGradient(0, 14, 0, 44); g.add_color_stop_rgba(0, *hx("#1450dc")); g.add_color_stop_rgba(1, *hx("#1e96ff")); cr.set_source(g); cr.fill()
    letters = cr.pop_group(); cr.set_source(letters); cr.mask(water)   # letters go light where the water covers them
    x = 226   # date and weekday, right-aligned like the game
    cr.move_to(x - 34, 17); cr.line_to(x + 8, 17); cr.line_to(x - 13, 43); cr.close_path(); cr.set_source_rgba(*hx("#060a24")); cr.fill()
    text(cr, time.strftime("%a", d), "Archivo Condensed Bold", 17, x, 34, (1, 1, 1, 1) if d.tm_wday < 6 else hx("#ff5a6e"), True)
    text(cr, f"{d.tm_mon}/{d.tm_mday}", "Archivo Bold", 32, x - 36, 38, (1, 1, 1, 1), True, track=-.5)
    text(cr, f"{daypart(d.tm_hour)}  {d.tm_hour:02}:{d.tm_min:02}", "Archivo Bold", 14.5, x + 2, 56, hx("#28f0ff"), True, hx("#0a1e78", .8), 3)
    mx, my, r, age = 278, 33, 20, moon_age()
    g = cairo.RadialGradient(mx, my, r - 2, mx, my, r + 10); g.add_color_stop_rgba(0, 1, .9, 0, .5); g.add_color_stop_rgba(1, 1, .9, 0, 0); cr.set_source(g); cr.arc(mx, my, r + 10, 0, 7); cr.fill()
    cr.arc(mx, my, r, 0, 7); cr.set_source_rgba(*hx("#f5e100")); cr.fill()
    cr.arc(mx, my, r - 1.6, 0, 7); cr.set_source_rgba(*hx("#4a4a22")); cr.fill()
    k = math.cos(2 * math.pi * age / 29.530588)
    cr.save(); cr.translate(mx, my); cr.scale(1 if age < 14.765 else -1, 1); cr.arc(0, 0, r, -math.pi / 2, math.pi / 2)
    for i in range(33): a = math.pi / 2 - math.pi * i / 32; cr.line_to(r * k * math.cos(a), r * math.sin(a))
    cr.close_path(); cr.restore(); cr.set_source_rgba(*hx("#f5e100")); cr.fill()
    left = round((14.765 - age) % 29.530588)
    return f"{time.strftime('%A %-d %B %Y', d)}\n" + ("Full moon tonight" if left in (0, 30) else f"Full moon in {left} days")


def vitals():
    b = next(iter(Path("/sys/class/power_supply").glob("BAT*")), None)
    hp, st = (int((b / "capacity").read_text()), (b / "status").read_text().strip().lower()) if b else (100, "plugged in")
    m = {a: int(c.split()[0]) for a, c in (l.split(":") for l in open("/proc/meminfo"))}
    return hp, st, round(100 * m["MemAvailable"] / m["MemTotal"])
