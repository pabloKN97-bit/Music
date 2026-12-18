"""Burbuja de masa variable: una mancha que cruza la pantalla y deja ver la portada nítida
sobre el fondo desenfocado. Es una capa del fondo: la sombra y la letra van por encima.

La mancha son varios lóbulos que se fusionan y se separan (el material pasa de uno a otro y
la masa total cambia). Se dibuja con la GPU: degradados radiales sumados + umbral sobre el
alfa (efecto "gooey") como máscara de la portada. Hace falta GTK 4.10 para la máscara; con
una versión anterior queda un círculo sencillo."""
import math
import random

import gi

gi.require_version("Graphene", "1.0")
gi.require_version("Gsk", "4.0")
from gi.repository import Gdk, GLib, Graphene, Gsk, Gtk

HAS_MASK = hasattr(Gtk.Snapshot, "push_mask")
THRESHOLD, GAIN = 0.5, 26.0   # a mayor ganancia, borde más nítido
FALLOFF = 1 / 0.541           # radio del degradado / radio visible de un lóbulo aislado
_stops = None


def rect(x, y, w, h):
    r = Graphene.Rect()
    r.init(x, y, w, h)
    return r


def gradient_stops():
    """Perfil (1 - x²)²: suave en los bordes, así los lóbulos cercanos se funden."""
    global _stops
    if _stops is None:
        _stops = []
        for i in range(9):
            x = i / 8
            c = Gdk.RGBA()
            c.red = c.green = c.blue = 1.0
            c.alpha = (1 - x * x) ** 2
            s = Gsk.ColorStop()
            s.offset, s.color = x, c
            _stops.append(s)
    return _stops


class Pass:
    """Un recorrido: entra por un lado, cruza con una masa que cambia y sale por otro."""

    def __init__(self, w, h, now):
        short = min(w, h)
        self.r0 = short * random.uniform(0.15, 0.28)
        self.t0, self.dur = now, random.uniform(17, 28)
        self.phase = random.uniform(0, 6.28)
        self.sway = short * random.uniform(0.05, 0.14)
        self.freq = random.uniform(0.35, 0.6)
        ext = self.r0 * 3.4
        lat = lambda span: span * random.uniform(0.2, 0.8)
        side = random.random()
        if side < 0.7:  # horizontal (mejor en pantallas anchas)
            l2r = random.random() < 0.5
            xa, xb = (-ext, w + ext) if l2r else (w + ext, -ext)
            self.a, self.b = (xa, lat(h)), (xb, lat(h))
        else:
            t2b = random.random() < 0.5
            ya, yb = (-ext, h + ext) if t2b else (h + ext, -ext)
            self.a, self.b = (lat(w), ya), (lat(w), yb)
        self.sats = [dict(
            ratio=random.uniform(0.3, 0.58), dist=random.uniform(1.0, 1.5),
            ang=random.uniform(0, 6.28), spin=random.choice((-1, 1)) * random.uniform(0.15, 0.4),
            osc=random.uniform(0.4, 0.85), ph=random.uniform(0, 6.28), br=random.uniform(0.5, 1.0),
        ) for _ in range(3)]

    def done(self, now):
        return now - self.t0 >= self.dur

    def circles(self, now):
        """[(x, y, radio visible)] de cada lóbulo en este instante."""
        t = now - self.t0
        s = t / self.dur
        dx, dy = self.b[0] - self.a[0], self.b[1] - self.a[1]
        norm = math.hypot(dx, dy) or 1
        sway = self.sway * math.sin(6.28 * 1.1 * s + self.phase)
        cx = self.a[0] + dx * s - dy / norm * sway
        cy = self.a[1] + dy * s + dx / norm * sway
        main = self.r0 * (1 + 0.3 * math.sin(self.freq * t + self.phase))  # la masa respira
        out = [(cx, cy, main)]
        for q in self.sats:
            r = main * q["ratio"] * (1 + 0.3 * math.sin(q["br"] * t + q["ph"]))
            d = main * q["dist"] * (1 + 0.45 * math.sin(q["osc"] * t + q["ph"]))  # se acerca y se separa
            a = q["ang"] + q["spin"] * t
            out.append((cx + d * math.cos(a), cy + d * math.sin(a), r))
        return out


class BubbleBackground(Gtk.Widget):
    __gtype_name__ = "GlassBubbleBackground"

    def __init__(self):
        super().__init__(hexpand=True, vexpand=True)
        self.set_can_target(False)
        self.tex, self.active, self.tick_id, self.now = None, False, 0, 0.0
        self.pass_, self.next_at = None, 0.0
        self.matrix, self.offset = Graphene.Matrix(), Graphene.Vec4()
        self.matrix.init_from_float([0.0] * 15 + [GAIN])   # solo escala el alfa
        self.offset.init(1.0, 1.0, 1.0, 0.5 - GAIN * THRESHOLD)

    def set_cover(self, texture):
        """Portada a calidad completa (misma que el fondo desenfocado, sin desenfoque)."""
        self.tex = texture
        self.queue_draw()

    def set_active(self, on):
        if on == self.active:
            return
        self.active = on
        if on:
            self.pass_, self.next_at = None, 0.0
            if not self.tick_id:
                self.tick_id = self.add_tick_callback(self.on_tick)
        elif self.tick_id:
            self.remove_tick_callback(self.tick_id)
            self.tick_id = 0
        self.queue_draw()

    def on_tick(self, _widget, clock):
        if not self.active:
            self.tick_id = 0
            return GLib.SOURCE_REMOVE
        self.now = clock.get_frame_time() / 1e6
        w, h = self.get_width(), self.get_height()
        if w > 0 and h > 0:
            if self.pass_ and self.pass_.done(self.now):
                self.pass_, self.next_at = None, self.now + random.uniform(1.5, 4)
            if self.pass_ is None and self.now >= self.next_at:
                self.pass_ = Pass(w, h, self.now)
        self.queue_draw()
        return GLib.SOURCE_CONTINUE

    def do_snapshot(self, snap):
        w, h = self.get_width(), self.get_height()
        if not (self.active and self.tex and self.pass_ and w > 0 and h > 0):
            return
        circles = [c for c in self.pass_.circles(self.now)
                   if c[0] + c[2] > 0 and c[0] - c[2] < w and c[1] + c[2] > 0 and c[1] - c[2] < h]
        if not circles:
            return
        pad = 1.45  # al fundirse, la mancha sobresale del radio de cada lóbulo
        x0 = max(0, min(c[0] - c[2] * pad for c in circles))
        y0 = max(0, min(c[1] - c[2] * pad for c in circles))
        x1 = min(w, max(c[0] + c[2] * pad for c in circles))
        y1 = min(h, max(c[1] + c[2] * pad for c in circles))
        box = rect(x0, y0, x1 - x0, y1 - y0)
        tw, th = self.tex.get_width(), self.tex.get_height()
        k = max(w / tw, h / th)  # misma colocación que el fondo desenfocado (cubrir y centrar)
        cover = rect((w - tw * k) / 2, (h - th * k) / 2, tw * k, th * k)

        if not HAS_MASK:  # GTK < 4.10: un círculo con el lóbulo principal
            cx, cy, r = circles[0]
            rr = Gsk.RoundedRect()
            rr.init_from_rect(rect(cx - r, cy - r, 2 * r, 2 * r), r)
            snap.push_rounded_clip(rr)
            snap.append_texture(self.tex, cover)
            snap.pop()
            return

        stops = gradient_stops()
        snap.push_mask(Gsk.MaskMode.ALPHA)
        snap.push_color_matrix(self.matrix, self.offset)
        for cx, cy, r in circles:
            rho = r * FALLOFF
            center = Graphene.Point()
            center.init(cx, cy)
            snap.append_radial_gradient(rect(cx - rho, cy - rho, 2 * rho, 2 * rho),
                                        center, rho, rho, 0.0, 1.0, stops)
        snap.pop()   # fin del umbral
        snap.pop()   # fin de la máscara; lo siguiente es lo que se ve a través de ella
        snap.push_clip(box)
        snap.append_texture(self.tex, cover)
        snap.pop()
        snap.pop()

