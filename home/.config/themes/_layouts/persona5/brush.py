"""The game's own way out of a screen: four fast brush strokes, ragged and black at the front, take the old picture away.

Traced from a recording of the pause menu closing and going back. Brush does it inside a window that already draws with the
graphics chip; Screen is a window of its own for everything else.
"""
import ctypes as C, sys
import gi
for n, v in (("Gtk", "3.0"), ("Gdk", "3.0"), ("GtkLayerShell", "0.1")): gi.require_version(n, v)
from gi.repository import Gdk, Gtk, GtkLayerShell as L
LAST = .36   # seconds from the first stroke to a clean screen
F, U, I = C.c_float, C.c_uint, C.c_int
VERT = b"""#version 150
void main() { gl_Position = vec4(vec2((gl_VertexID << 1) & 2, gl_VertexID & 2) * 2. - 1., 0., 1.); }"""
FRAG = b"""#version 150
out vec4 col; uniform sampler2D pic; uniform vec2 size; uniform float p, flip, seed; uniform int paint, upside;
float hash(float n) { return fract(sin(n * 12.9898 + seed * 4.1) * 43758.5453); }
float bristle(float v, float s) { return hash(floor(v / s) + s * 7.); }                 // the same all along a stroke, like hairs of a brush
vec2 swipe(vec2 q, float turn, float a, float b, float from, float till, float id) {    // x: already swept, y: wet paint. a and b are the stroke's two sides
    float t = clamp((p - from) / (till - from), 0., 1.); if (t <= 0.) return vec2(0.);
    float r = radians(turn); vec2 d = vec2(cos(r), sin(r)); float u = dot(q, d), v = dot(q, vec2(-d.y, d.x)) + id * 977.; a += id * 977.; b += id * 977.;
    float rag = bristle(v, 71.) * 70. + bristle(v, 23.) * 58. + bristle(v, 9.) * 24. + step(.92, bristle(v, 6.)) * 60.;
    float front = mix(-1330., 1400., t) - rag, wet = 30. + 90. * bristle(v, 31.) * bristle(v, 11.) + step(.8, bristle(v, 9.)) * 90. * bristle(v, 9.5);
    float in_ = smoothstep(a - .8, a + .8, v) * (1. - smoothstep(b - .8, b + .8, v)), swept = in_ * smoothstep(-.8, .8, front - u);
    float side = min(abs(v - a), abs(v - b)), wob = 3. + 4. * hash(floor(u / 90.) + id);   // a black line where the hair ends, and a thin one beside it
    float line = max(1. - smoothstep(wob - .8, wob + .8, side), 1. - smoothstep(.6, 1.8, abs(side - 15.))) * smoothstep(-.8, .8, front + wet - u);
    return vec2(swept, max(in_ * smoothstep(-.8, .8, front + wet - u), line)); }
void main() {
    vec2 at = gl_FragCoord.xy / size, q = vec2(gl_FragCoord.x - size.x / 2., size.y / 2. - gl_FragCoord.y) * 1200. / size.y; q.x *= flip;
    vec2 s[4]; s[0] = swipe(q, 158., -40., 400., 0., .52, 1.);          // across the top, leftwards
    s[1] = swipe(q, 111., -3000., -300., .16, .64, 2.);                // steeply down the right
    s[2] = swipe(q, -24., -60., 3000., .34, .88, 3.);                  // back across the bottom
    s[3] = swipe(q, 157., 370., 3000., .5, 1., 4.);                    // the corner that is left
    float swept = 0., wet = 0.; for (int i = 0; i < 4; i++) { swept = max(swept, s[i].x); wet = max(wet, s[i].y); }
    vec4 c = texture(pic, upside == 1 ? vec2(at.x, 1. - at.y) : at); float ink = wet * (1. - swept);
    col = paint == 1 ? mix(c * swept, vec4(0., 0., 0., 1.), ink) : mix(c, vec4(0., 0., 0., 1.), ink) * (1. - swept); }"""


class Brush:
    def __init__(self, gl):
        self.gl = gl; gl.glUniform1f.argtypes = [I, F]; gl.glUniform2f.argtypes = [I, F, F]; self.prog = gl.glCreateProgram(); self.room = None
        for kind, src in ((0x8B31, VERT), (0x8B30, FRAG)): s = gl.glCreateShader(kind); gl.glShaderSource(s, 1, C.byref(C.c_char_p(src)), None); gl.glCompileShader(s); gl.glAttachShader(self.prog, s)
        gl.glLinkProgram(self.prog); ok = I(); gl.glGetProgramiv(self.prog, 0x8B82, C.byref(ok))
        if not ok.value: log = C.create_string_buffer(3000); gl.glGetProgramInfoLog(self.prog, 3000, None, log); raise RuntimeError(log.value.decode())
        self.vao = U(); gl.glGenVertexArrays(1, C.byref(self.vao)); self.at = {n: gl.glGetUniformLocation(self.prog, n.encode()) for n in ("pic", "size", "p", "flip", "seed", "paint", "upside")}

    def texture(self, W, H, data=None, stride=0):
        gl, t = self.gl, U(); gl.glGenTextures(1, C.byref(t)); gl.glBindTexture(0x0DE1, t); gl.glPixelStorei(0x0CF2, stride // 4); gl.glTexImage2D(0x0DE1, 0, 0x8058, W, H, 0, 0x80E1, 0x1401, data); gl.glPixelStorei(0x0CF2, 0)
        for k, v in ((0x2801, 0x2601), (0x2800, 0x2601), (0x2802, 0x812F), (0x2803, 0x812F)): gl.glTexParameteri(0x0DE1, k, v)
        return t

    def keep(self, W, H, draw):
        """Draw into a picture of its own instead of the window."""
        gl, old = self.gl, I(); gl.glGetIntegerv(0x8CA6, C.byref(old))
        if not self.room or self.room[:2] != (W, H): f = U(); gl.glGenFramebuffers(1, C.byref(f)); t = self.texture(W, H); gl.glBindFramebuffer(0x8D40, f); gl.glFramebufferTexture2D(0x8D40, 0x8CE0, 0x0DE1, t, 0); self.room = W, H, f, t
        gl.glBindFramebuffer(0x8D40, self.room[2]); gl.glViewport(0, 0, W, H)
        try: draw()
        finally: gl.glBindFramebuffer(0x8D40, old.value); gl.glViewport(0, 0, W, H)
        return self.room[3]

    def show(self, tex, W, H, p, flip=1, seed=1, paint=False, upside=False):
        """The picture as the strokes have left it, p from 0 to 1. paint: they bring it instead."""
        gl, a = self.gl, self.at; gl.glUseProgram(self.prog); gl.glBindVertexArray(self.vao); gl.glEnable(0x0BE2); gl.glBlendFunc(1, 0x0303); gl.glActiveTexture(0x84C0); gl.glBindTexture(0x0DE1, tex); gl.glUniform1i(a["pic"], 0)
        gl.glUniform2f(a["size"], W, H); [gl.glUniform1f(a[k], v) for k, v in (("p", p), ("flip", flip), ("seed", seed))]; gl.glUniform1i(a["paint"], int(paint)); gl.glUniform1i(a["upside"], int(upside)); gl.glDrawArrays(4, 0, 3)


class Screen:
    """A window over one monitor holding a cairo picture. now(W, H) says how it stands: (p, paint), and is asked for every refresh."""
    def __init__(self, picture, now, monitor=None, name="persona-brush", flip=1):
        self.make, self.now, self.flip, self.brush, self.bad, self.shown = picture, now, flip, None, False, False
        w = self.win = Gtk.Window(); L.init_for_window(w); L.set_namespace(w, name); L.set_layer(w, L.Layer.OVERLAY); L.set_exclusive_zone(w, -1)
        if monitor: L.set_monitor(w, monitor)
        for e in (L.Edge.TOP, L.Edge.BOTTOM, L.Edge.LEFT, L.Edge.RIGHT): L.set_anchor(w, e, True)
        w.set_app_paintable(True); w.set_visual(w.get_screen().get_rgba_visual()); a = self.area = Gtk.GLArea(); a.set_required_version(3, 2); a.set_auto_render(False); a.set_has_alpha(True)
        a.connect("realize", self.ready); a.connect("render", self.render); w.add(a); w.show_all(); w.add_tick_callback(lambda *_: a.queue_render() or True)

    def ready(self, a):
        a.make_current()
        try:
            if a.get_error(): raise RuntimeError(a.get_error().message)
            self.brush = Brush(C.CDLL("libOpenGL.so.0")); self.tex = None
        except Exception as e: print("no graphics chip:", e, file=sys.stderr); self.bad = True

    def render(self, a, _):
        if self.bad: return True
        W, H = a.get_allocated_width(), a.get_allocated_height(); gl = self.brush.gl
        if not self.tex: s = self.make(W, H); s.flush(); self.tex = self.brush.texture(s.get_width(), s.get_height(), bytes(s.get_data()), s.get_stride())
        self.shown = True; p, paint = self.now(); gl.glClearColor.argtypes = [F] * 4; gl.glClearColor(0, 0, 0, 0); gl.glClear(0x4000); self.brush.show(self.tex, W, H, p, self.flip, 1, paint, True); return True
