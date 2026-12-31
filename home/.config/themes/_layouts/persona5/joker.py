"""The pause menu's Joker: the game's own drawings, cut out of a recording, over stars that never stop.

img/joker-open.bin is him coming in when the menu opens, img/joker-sub.bin him turning for a list, img/joker-apps.bin for the apps, img/joker-stats.bin for the stats; the -rest files are how he stays.
Each is a line of json, then every picture squeezed on its own, four in one: light parts, him, red, and a spare.
"""
import ctypes as C, json, math, zlib
from pathlib import Path
IMG = Path(__file__).resolve().parent / "img"
F, U, I = C.c_float, C.c_uint, C.c_int
SIDE = """#version 150
uniform vec2 size; uniform vec4 line; uniform float bend;      // a point on the line, and the direction of its starry side
float side(vec2 p) { vec2 q = p - line.xy; float s = dot(q, vec2(-line.w, line.z)); return dot(q, line.zw) + bend * (s * s / size.y - size.y * .12); }
"""
FINAL = SIDE + """out vec4 col; uniform sampler2D stars, him, wide; uniform float drift, open, baked; uniform vec3 red;
void main() {
    vec2 p = vec2(gl_FragCoord.x, size.y - gl_FragCoord.y); float d = side(p), k = size.y / 1200., s;
    if (abs(d) > open * size.x * 1.1) { col = vec4(0.); return; } s = baked > .5 ? 1. : smoothstep(-.8, .8, d);   // a drawing for a list has its own panel and lines
    vec3 c = red;
    if (s > 0.) c = mix(red, texture(stars, (p + drift * vec2(1., -1.) * k) / (1200. * k)).rgb, s);
    vec2 at = gl_FragCoord.xy / size; vec4 body = texture(him, at);
    c = mix(c, vec3(s), texture(wide, at).a);   // his cut-out edge
    col = vec4(body.rgb + c * (1. - body.a), 1.); }"""
GROW = """#version 150
out vec4 col; uniform sampler2D him; uniform vec2 size, grow;
void main() { float o = 0.; for (int n = -12; n <= 12; n++) o = max(o, texture(him, gl_FragCoord.xy / size + grow * float(n) / 12.).a); col = vec4(smoothstep(.3, .7, o)); }"""
PLAY = SIDE + """out vec4 col; uniform sampler2D film; uniform float baked; uniform vec2 slip; uniform vec3 red;
float edge(float v) { float w = max(fwidth(v), .02); return smoothstep(.5 - w, .5 + w, v); }
void main() {
    vec2 p = vec2(gl_FragCoord.x, size.y - gl_FragCoord.y), at = (p - slip) * 1200. / size.y; vec4 t = texture(film, at / vec2(1920., 1200.)); float him = edge(t.g);
    if (at.x > 1920.) him = 0.;
    col = vec4(mix(vec3(1.), mix(vec3(edge(t.r)), red, edge(t.b)), baked > .5 ? 1. : smoothstep(-.8, .8, side(p))) * him, him); }"""
BOX = """#version 150
uniform vec4 box; out vec2 at;
void main() { at = vec2(gl_VertexID & 1, gl_VertexID >> 1); vec2 p = box.xy + at * box.zw; gl_Position = vec4(p.x * 2. - 1., 1. - p.y * 2., 0., 1.); }"""
GLOW = """#version 150
in vec2 at; out vec4 col; uniform sampler2D ink, paper; uniform vec2 size, cyan[4], red[4]; uniform float zoom, word;
float sheet(vec2 q[4], vec2 p) {   // how much of this pixel lies on a sheet with these corners
    int turns = 0; float far = 1e9;
    for (int i = 0; i < 4; i++) {
        vec2 a = q[i], b = q[(i + 1) % 4], e = b - a, w = p - a; far = min(far, length(w - e * clamp(dot(w, e) / dot(e, e), 0., 1.))); float c = e.x * w.y - e.y * w.x;
        if (a.y <= p.y && b.y > p.y && c > 0.) turns++; if (a.y > p.y && b.y <= p.y && c < 0.) turns--;
    }
    return clamp(.5 + (turns != 0 ? far : -far) * zoom, 0., 1.); }
void on(vec3 c, float a) { col = vec4(c * a, a) + col * (1. - a); }
void main() {
    vec2 p = at * size; float c = sheet(cyan, p), r = sheet(red, p); vec3 C = vec3(.1216, 1., 1.), R = vec3(1., 0., .1608); col = vec4(0.); on(C, c); on(R, r); if (word < .5) return;
    float i = texture(ink, at).r; on(vec3(.102, 0., .149), c * r); on(vec3(0.), texture(paper, at).r); on(vec3(1.), i); on(C, i * c); on(R, i * r); on(vec3(.902, 1., .8784), i * c * r); }"""
FULL = """#version 150
void main() { gl_Position = vec4(vec2((gl_VertexID << 1) & 2, gl_VertexID & 2) * 2. - 1., 0., 1.); }"""


def read():
    """Every move as it is on disk, and the first picture unpacked. Needs no graphics, so it can be done while the window is being made."""
    film = {}
    for name in ("open", "open-rest", "sub", "sub-rest", "apps", "apps-rest", "stats", "stats-rest"):
        raw = memoryview((IMG / f"joker-{name}.bin").read_bytes()); n = 4 + int.from_bytes(raw[:4], "little"); clip = film[name] = json.loads(bytes(raw[4:n]))
        for one in clip["frames"]: one["data"] = raw[n:n + one["bytes"]]; n += one["bytes"]
    one = film["open"]["frames"][0]; one["ready"] = zlib.decompress(one["data"]); return film


class Joker:
    def __init__(self, gl, stars, film=None):
        """stars is a cairo picture, film what read() gave."""
        self.gl = gl; self.room = self.posed = None; self.film, self.reel, self.words = film or read(), {}, {}
        gl.glUniform1f.argtypes = [I, F]; gl.glUniform2f.argtypes = [I, F, F]; gl.glUniform3f.argtypes = [I, F, F, F]
        self.final, self.grow, self.play = self.program(FULL, FINAL), self.program(FULL, GROW), self.program(FULL, PLAY); self.lamp = self.program(BOX, GLOW); self.vao = U(); gl.glGenVertexArrays(1, C.byref(self.vao)); gl.glBindVertexArray(self.vao)
        self.stars = self.picture(stars, 0x2901)

    def drawn(self, name, n):
        """One drawn frame as a texture; it is unpacked the first time it is needed."""
        if (name, n) in self.reel: return self.reel[name, n]
        gl = self.gl; clip = self.film[name]; w, h = clip["size"]; one = clip["frames"][n]; data = one.pop("ready", None) or zlib.decompress(one["data"]); kept = {}
        for what, v in ((0x0CF2, 0), (0x0CF3, 0), (0x0CF4, 0), (0x0CF5, 4)): kept[what] = I(); gl.glGetIntegerv(what, C.byref(kept[what])); gl.glPixelStorei(what, v)   # the lettering leaves its own row length behind
        t = U(); gl.glGenTextures(1, C.byref(t)); gl.glBindTexture(0x0DE1, t); gl.glTexImage2D(0x0DE1, 0, 0x8058, w, h, 0, 0x1908, 0x1401, data); self.reel[name, n] = t
        for k, v in ((0x2801, 0x2601), (0x2800, 0x2601), (0x2802, 0x812F), (0x2803, 0x812F)): gl.glTexParameteri(0x0DE1, k, v)
        for what, v in kept.items(): gl.glPixelStorei(what, v)
        return t

    def program(self, vert, frag):
        gl, p = self.gl, self.gl.glCreateProgram()
        for kind, src in ((0x8B31, vert), (0x8B30, frag)): s = gl.glCreateShader(kind); gl.glShaderSource(s, 1, C.byref(C.c_char_p(src.encode())), None); gl.glCompileShader(s); gl.glAttachShader(p, s)
        gl.glLinkProgram(p); ok = I(); gl.glGetProgramiv(p, 0x8B82, C.byref(ok))
        if not ok.value: log = C.create_string_buffer(3000); gl.glGetProgramInfoLog(p, 3000, None, log); raise RuntimeError(log.value.decode())
        return p, {}

    def picture(self, pic, wrap):
        gl, t = self.gl, U(); pic.flush(); data = bytes(pic.get_data()); gl.glGenTextures(1, C.byref(t)); gl.glBindTexture(0x0DE1, t); gl.glPixelStorei(0x0CF2, pic.get_stride() // 4)
        gl.glTexImage2D(0x0DE1, 0, 0x8058, pic.get_width(), pic.get_height(), 0, 0x80E1, 0x1401, data); gl.glPixelStorei(0x0CF2, 0); gl.glGenerateMipmap(0x0DE1)
        for k, v in ((0x2801, 0x2703), (0x2800, 0x2601), (0x2802, wrap), (0x2803, wrap)): gl.glTexParameteri(0x0DE1, k, v)
        return t

    def put(self, prog, **values):
        for k, v in values.items():
            if k not in prog[1]: prog[1][k] = self.gl.glGetUniformLocation(prog[0], k.encode())
            v = v if isinstance(v, tuple) else (v,); getattr(self.gl, f"glUniform{len(v)}f")(prog[1][k], *v)

    def space(self, W, H):
        """The finished picture, him alone, and him widened one way and then the other."""
        gl = self.gl; f, t = (U * 4)(), (U * 4)(); gl.glGenFramebuffers(4, f); gl.glGenTextures(4, t)
        for n in range(4):
            gl.glBindTexture(0x0DE1, t[n]); gl.glTexImage2D(0x0DE1, 0, 0x8058, W, H, 0, 0x1908, 0x1401, None)
            for k, v in ((0x2801, 0x2601), (0x2800, 0x2601), (0x2802, 0x812F), (0x2803, 0x812F)): gl.glTexParameteri(0x0DE1, k, v)
            gl.glBindFramebuffer(0x8D40, f[n]); gl.glFramebufferTexture2D(0x8D40, 0x8CE0, 0x0DE1, t[n], 0)
        self.room = W, H, f, t

    def at(self, name, t):
        """Which picture shows t seconds into a move; after the last one he stays."""
        n = int(t / self.film[name]["step"]); return (name, n) if n < len(self.film[name]["frames"]) else (name + "-rest", 0)

    def draw(self, W, H, film, slip=(0, 0), drift=0, open=1, red=(.831, 0, .031)):
        """Returns a texture, upside down as OpenGL has it. slip moves him, in pixels; open is how far the two sides have spread from the line."""
        gl = self.gl; old = I(); gl.glGetIntegerv(0x8CA6, C.byref(old)); clip = self.film[film[0]]; one = clip["frames"][film[1]]; k = H / 1200
        if not self.room or self.room[:2] != (W, H): self.space(W, H); self.posed = None
        f, tex = self.room[2:]; gl.glViewport(0, 0, W, H); gl.glDisable(0x0BE2); gl.glDisable(0x0B71); gl.glBindVertexArray(self.vao); x, y, a = one["line"]; a = math.radians(a)
        both = dict(size=(float(W), float(H)), line=(x * k, y * k, math.cos(a), math.sin(a)), bend=0., red=red, baked=float(clip.get("baked", 0))); r = 12.5 * k * one["edge"]
        turn, two = (r * .91 / W, r * .42 / H), (-r * .42 / W, r * .91 / H)   # the edge is a tilted square drawn round him, which keeps its corners sharp
        if self.posed != (film, slip):
            self.posed = film, slip; page = self.drawn(*film)
            gl.glBindFramebuffer(0x8D40, f[1]); gl.glUseProgram(self.play[0]); self.show(self.play, film=page); self.put(self.play, **both, slip=(float(slip[0]), float(slip[1]))); gl.glDrawArrays(4, 0, 3)
            gl.glUseProgram(self.grow[0])
            for n, way in ((2, turn), (3, two)) if r else (): gl.glBindFramebuffer(0x8D40, f[n]); self.show(self.grow, him=tex[n - 1]); self.put(self.grow, size=both["size"], grow=way); gl.glDrawArrays(4, 0, 3)
        gl.glBindFramebuffer(0x8D40, f[0]); gl.glUseProgram(self.final[0]); self.show(self.final, stars=self.stars, him=tex[1], wide=tex[3] if r else tex[1])
        self.put(self.final, **both, drift=float(drift), open=float(open)); gl.glDrawArrays(4, 0, 3); gl.glBindFramebuffer(0x8D40, old.value); gl.glActiveTexture(0x84C0)
        return tex[0]

    def glow(self, W, H, x, y, w, h, zoom, sheets, key=None, masks=None):
        """The two sheets of colour behind the chosen row, w by h pixels before zooming, and the word on them if there is one: key names it, masks are its letters and its paper."""
        gl = self.gl
        if key and key not in self.words:
            if len(self.words) > 40: [gl.glDeleteTextures(1, C.byref(t)) for two in self.words.values() for t in two]; self.words.clear()
            two = self.words[key] = []; gl.glPixelStorei(0x0CF5, 1)
            for m in masks:
                t = U(); m.flush(); gl.glGenTextures(1, C.byref(t)); gl.glBindTexture(0x0DE1, t); gl.glPixelStorei(0x0CF2, m.get_stride()); gl.glTexImage2D(0x0DE1, 0, 0x8229, m.get_width(), m.get_height(), 0, 0x1903, 0x1401, bytes(m.get_data())); two.append(t)
                for k, v in ((0x2801, 0x2601), (0x2800, 0x2601), (0x2802, 0x812F), (0x2803, 0x812F)): gl.glTexParameteri(0x0DE1, k, v)
            gl.glPixelStorei(0x0CF5, 4); gl.glPixelStorei(0x0CF2, 0)
        prog = self.lamp; gl.glUseProgram(prog[0]); at = lambda n: gl.glGetUniformLocation(prog[0], n)
        if key: self.show(prog, ink=self.words[key][0], paper=self.words[key][1])
        for n, q in ((b"cyan", sheets[0]), (b"red", sheets[1])): gl.glUniform2fv(at(n), 4, (F * 8)(*[v for p in q for v in p]))
        self.put(prog, size=(float(w), float(h)), zoom=float(zoom), word=float(bool(key))); gl.glUniform4f(at(b"box"), x / W, y / H, w * zoom / W, h * zoom / H); gl.glDrawArrays(5, 0, 4); gl.glActiveTexture(0x84C0)

    def show(self, prog, **pictures):
        for n, (k, t) in enumerate(pictures.items()): self.gl.glActiveTexture(0x84C0 + n); self.gl.glBindTexture(0x0DE1, t); self.gl.glUniform1i(self.gl.glGetUniformLocation(prog[0], k.encode()), n)
