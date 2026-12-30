"""Minecraft screens drawn from the game's own textures: shared by the bar, inventory, world list and pause menu."""
import fcntl, os, signal, subprocess, time
from pathlib import Path
import cairo, gi
for n, v in (("Gtk", "3.0"), ("Gdk", "3.0"), ("GtkLayerShell", "0.1"), ("Pango", "1.0"), ("PangoCairo", "1.0")): gi.require_version(n, v)
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk, GtkLayerShell as L, Pango, PangoCairo
IMG, HOME = Path(__file__).resolve().parent / "img", Path.home()
WHITE, GRAY, DARK, GOLD, BLUE = (1, 1, 1), (.63, .63, .63), (.25, .25, .25), (1, .83, .2), (.33, .33, 1)
_tex, _icons = {}, {}


def tex(name):
    if name not in _tex: _tex[name] = cairo.ImageSurface.create_from_png(str(IMG / "gui" / f"{name}.png"))
    return _tex[name]


def blit(c, s, x, y, k, w=None, h=None, u=0, v=0, alpha=1):
    """Draw part of a texture, each of its pixels k screen pixels wide."""
    w, h = w or s.get_width(), h or s.get_height()
    c.save(); c.translate(round(x), round(y)); c.scale(k, k); c.rectangle(0, 0, w, h); c.clip(); c.set_source_surface(s, -u, -v); c.get_source().set_filter(cairo.FILTER_NEAREST)
    c.paint_with_alpha(alpha) if alpha < 1 else c.paint(); c.restore()


def nine(c, name, x, y, w, h, k, b):
    """Stretch a texture to w by h (in texture pixels) while keeping its b pixel border sharp."""
    s = tex(name); W, H = s.get_width(), s.get_height()
    for sx, sw, dx, dw in ((0, b, 0, b), (b, W - 2 * b, b, w - 2 * b), (W - b, b, w - b, b)):
        for sy, sh, dy, dh in ((0, b, 0, b), (b, H - 2 * b, b, h - 2 * b), (H - b, b, h - b, b)):
            c.save(); c.translate(round(x) + dx * k, round(y) + dy * k); c.rectangle(0, 0, dw * k, dh * k); c.clip(); c.scale(dw * k / sw, dh * k / sh)
            c.set_source_surface(s, -sx, -sy); c.get_source().set_filter(cairo.FILTER_NEAREST); c.paint(); c.restore()


def text(c, s, x, y, k, col=WHITE, shadow=True, align=0, alpha=1, width=None, draw=True):
    """Game text; y is the top of the letters. Returns its width in screen pixels."""
    l = PangoCairo.create_layout(c); f = Pango.FontDescription("Craft Pixel"); f.set_absolute_size(8 * k * Pango.SCALE); l.set_font_description(f)
    o = cairo.FontOptions(); o.set_antialias(cairo.ANTIALIAS_NONE); o.set_hint_style(cairo.HINT_STYLE_NONE); PangoCairo.context_set_font_options(l.get_context(), o)
    if width: l.set_width(int(width * Pango.SCALE)); l.set_ellipsize(Pango.EllipsizeMode.END); l.set_height(-1)
    l.set_text(s, -1); w = l.get_pixel_size()[0]
    if draw:
        x, y = round(x - w * align), round(y - l.get_baseline() / Pango.SCALE + 7 * k)
        if shadow: c.set_source_rgba(*(v * .25 for v in col), alpha); c.move_to(x + k, y + k); PangoCairo.show_layout(c, l)
        c.set_source_rgba(*col, alpha); c.move_to(x, y); PangoCairo.show_layout(c, l)
    return w


def tooltip(c, lines, x, y, k, W, H):
    """The purple-edged box. lines: (text, color). Kept on screen like the game does."""
    w = max(text(c, s, 0, 0, k, draw=False) for s, _ in lines) / k; h = 8 + 10 * (len(lines) - 1) + (2 if len(lines) > 1 else 0)
    x = min(x, W - (w + 8) * k); y = min(max(y, 8 * k), H - (h + 8) * k)
    for n, b in (("background", 9), ("frame", 10)): nine(c, n, x - 12 * k, y - 12 * k, w + 24, h + 24, k, b)
    for i, (s, col) in enumerate(lines): text(c, s, x, y + (10 * i + (2 if i else 0)) * k, k, col)


def button(c, label, x, y, w, k, hot=False, on=True):
    nine(c, "button_disabled" if not on else "button_highlighted" if hot else "button", x, y, w, 20, k, 3)
    text(c, label, x + w * k / 2, y + 6 * k, k, WHITE if on else GRAY, True, .5)


def icon(name, size, pixels=32):
    """An app icon as a surface, drawn small and blown up so it has pixels like an item."""
    key = (str(name), size, pixels)
    if key not in _icons:
        pb, th = None, Gtk.IconTheme.get_default()
        for t in (name, "application-x-executable"):
            try:
                if isinstance(t, Gio.Icon): i = th.lookup_by_gicon(t, 48, Gtk.IconLookupFlags.FORCE_SIZE); pb = i and i.load_icon()
                elif t and str(t).startswith("/"): pb = GdkPixbuf.Pixbuf.new_from_file(str(t))
                elif t and th.has_icon(t): pb = th.load_icon(t, 48, Gtk.IconLookupFlags.FORCE_SIZE)
            except GLib.Error: pass
            if pb: break
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
        if pb:
            c = cairo.Context(s); c.scale(size / pixels, size / pixels); Gdk.cairo_set_source_pixbuf(c, pb.scale_simple(pixels, pixels, GdkPixbuf.InterpType.HYPER), 0, 0); c.get_source().set_filter(cairo.FILTER_NEAREST); c.paint()
        _icons[key] = s
    return _icons[key]


def run(*cmd): subprocess.Popen([str(a) for a in cmd], start_new_session=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=HOME)


class Screen:
    """A full-screen game screen. Subclasses give paint(c, W, H) and may give key, click, scroll and over."""
    K, OPEN, CLOSE = 4, .16, .1

    def __init__(self, name):
        self.born, self.end, self.after, self.mouse, self.spots, self.hot = None, 0, None, (-1, -1), [], None
        w = self.win = Gtk.Window(); L.init_for_window(w); L.set_namespace(w, name); L.set_layer(w, L.Layer.OVERLAY); L.set_exclusive_zone(w, -1)
        for e in (L.Edge.TOP, L.Edge.BOTTOM, L.Edge.LEFT, L.Edge.RIGHT): L.set_anchor(w, e, True)
        L.set_keyboard_mode(w, L.KeyboardMode.EXCLUSIVE); w.set_app_paintable(True); w.set_visual(w.get_screen().get_rgba_visual())
        w.add_events(Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.SCROLL_MASK)
        w.connect("draw", self._draw); w.connect("motion-notify-event", self._move); w.connect("button-press-event", lambda *a: self._press(*a) or True)
        w.connect("key-press-event", lambda _, e: self.key(Gdk.keyval_name(e.keyval), chr(Gdk.keyval_to_unicode(e.keyval) or 0), e.state) or True)
        w.connect("scroll-event", lambda _, e: self.scroll({Gdk.ScrollDirection.UP: -1, Gdk.ScrollDirection.DOWN: 1}.get(e.direction, 0)) or True)
        w.show_all(); GLib.timeout_add(14, self._tick)

    def key(self, name, char, mods): self.close() if name == "Escape" else None
    def scroll(self, d): pass
    def redraw(self): self.win.queue_draw()
    def moving(self): return False   # true while something animates
    def spot(self, x, y, w, h, what): self.spots.append((x, y, x + w, y + h, what))
    def at(self, x, y): return next((s[4] for s in reversed(self.spots) if s[0] <= x < s[2] and s[1] <= y < s[3]), None)

    def _move(self, _, e): self.mouse = (e.x, e.y); self.hot = self.at(e.x, e.y); self.hover(self.hot); self.redraw()
    def hover(self, what): pass
    def click(self, what, b): pass
    def _press(self, _, e):
        if e.type == Gdk.EventType.BUTTON_PRESS and not self.end: self.click(self.at(e.x, e.y), e.button); self.redraw()

    def close(self, after=None):
        if not self.end: self.end, self.after = time.monotonic(), after; self.redraw()

    def _tick(self):
        now = time.monotonic()
        if self.end and now - self.end > self.CLOSE: self.win.destroy(); self.after and self.after(); Gtk.main_quit(); return False
        if self.born is None or now - self.born < self.OPEN + .05 or self.end or self.moving(): self.redraw()
        return True

    def _draw(self, _, c):
        if self.born is None: self.born = time.monotonic()
        W, H = self.win.get_allocated_width(), self.win.get_allocated_height(); self.spots = []
        p = min(1, (time.monotonic() - self.born) / self.OPEN) if not self.end else max(0, 1 - (time.monotonic() - self.end) / self.CLOSE); self.p = 1 - (1 - p) ** 3
        c.set_operator(cairo.OPERATOR_SOURCE); c.set_source_rgba(0, 0, 0, 0); c.paint(); c.set_operator(cairo.OPERATOR_OVER); self.paint(c, W, H)

    def dim(self, c, W, H):   # the dark gradient behind in-game screens
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, .06, .06, .06, .7 * self.p); g.add_color_stop_rgba(1, .06, .06, .06, .8 * self.p); c.set_source(g); c.paint()


def only(name, make):
    """Run one screen at a time; starting it again closes it."""
    lock = open(Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / f"{name}.lock", "a+")
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        lock.seek(0); pid = lock.read().strip()
        if pid.isdigit(): os.kill(int(pid), signal.SIGUSR1)
        return
    lock.truncate(0); lock.write(str(os.getpid())); lock.flush()
    s = make(); GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGUSR1, lambda: s.close() or True); Gtk.main()


def window_icon(app_id):
    """The icon of the app a window belongs to."""
    a = app_id.lower()
    for i in Gio.AppInfo.get_all():
        if a and (i.get_id() or "").lower().removesuffix(".desktop") in (a, a.split(".")[-1]) or a and (i.get_startup_wm_class() or "").lower() == a: return i.get_icon() or a
    return a
