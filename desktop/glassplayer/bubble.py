"""Burbuja de masa variable: una mancha que deambula por la pantalla (sin salir nunca) y deja ver
la portada nítida e iluminada sobre el fondo desenfocado, con un halo que va de borroso a nítido. Es una capa del fondo: la sombra y la letra van por encima.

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


class Drift:
    """Movimiento de la burbuja: deambula suavemente SIN salir nunca de la pantalla, con la masa
    cambiando (respira y reparte material entre lóbulos que se funden y se separan)."""

    def __init__(self):
        u = random.uniform
        self.ph = [u(0, 6.28) for _ in range(8)]
        self.wx = (u(0.10, 0.14), u(0.19, 0.25))
        self.wy = (u(0.09, 0.13), u(0.17, 0.23))
        self.sats = [dict(
            ratio=u(0.3, 0.58), dist=u(1.0, 1.5), ang=u(0, 6.28),
            spin=random.choice((-1, 1)) * u(0.15, 0.4), osc=u(0.4, 0.85), ph=u(0, 6.28), br=u(0.5, 1.0),
        ) for _ in range(3)]

    def circles(self, w, h, t):
        """[(x, y, radio visible)] de cada lóbulo; todos quedan dentro de la ventana."""
        r0 = min(w, h) * 0.17
        mass = 1 + 0.28 * math.sin(0.23 * t + self.ph[0]) + 0.12 * math.sin(0.61 * t + self.ph[1])
        main = r0 * mass                         # masa: de ~0,6 a ~1,4 veces la base
        m = r0 * 1.4                             # margen: el cuerpo principal nunca lo cruza
        ux = 0.62 * math.sin(self.wx[0] * t + self.ph[2]) + 0.38 * math.sin(self.wx[1] * t + self.ph[3])
        uy = 0.62 * math.sin(self.wy[0] * t + self.ph[4]) + 0.38 * math.sin(self.wy[1] * t + self.ph[5])
        cx = w / 2 + max(0, w / 2 - m) * ux
        cy = h / 2 + max(0, h / 2 - m) * uy
        out = [(cx, cy, main)]
        for q in self.sats:
            r = main * q["ratio"] * (1 + 0.3 * math.sin(q["br"] * t + q["ph"]))
            d = main * q["dist"] * (1 + 0.45 * math.sin(q["osc"] * t + q["ph"]))  # se acerca y se separa
            a = q["ang"] + q["spin"] * t
            out.append((cx + d * math.cos(a), cy + d * math.sin(a), r))
        fit = []
        for x, y, r in out:                      # los lóbulos que se alejan resbalan por el borde
            e = r * 1.2
            fit.append((min(max(x, e), max(e, w - e)), min(max(y, e), max(e, h - e)), r))
        return fit


class BubbleBackground(Gtk.Widget):
    __gtype_name__ = "GlassBubbleBackground"

    def __init__(self):
        super().__init__(hexpand=True, vexpand=True)
        self.set_can_target(False)
        self.tex, self.active, self.tick_id, self.now = None, False, 0, 0.0
        self.drift, self.t_on = None, None
        # máscara del núcleo: umbral (borde nítido) · del halo: rampa muy suave (borroso -> nítido)
        self.core_mask = self.alpha_matrix(GAIN, 0.5 - GAIN * THRESHOLD)
        self.halo_mask = self.alpha_matrix(0.85, -0.102)
        # brillo: el núcleo se ilumina más que el halo
        self.core_light = self.light_matrix(1.3, 0.0)
        self.halo_light = self.light_matrix(1.1, 0.0)

    @staticmethod
    def alpha_matrix(gain, bias):
        m, o = Graphene.Matrix(), Graphene.Vec4()
        m.init_from_float([0.0] * 15 + [gain])   # solo escala el alfa
        o.init(1.0, 1.0, 1.0, bias)
        return m, o

    @staticmethod
    def light_matrix(gain, bias):
        m, o = Graphene.Matrix(), Graphene.Vec4()
        m.init_from_float([gain, 0, 0, 0, 0, gain, 0, 0, 0, 0, gain, 0, 0, 0, 0, 1.0])
        o.init(bias, bias, bias, 0.0)
        return m, o

    def set_cover(self, texture):
        """Portada a calidad completa (misma que el fondo desenfocado, sin desenfoque)."""
        self.tex = texture
        self.queue_draw()

    def set_active(self, on):
        if on == self.active:
            return
        self.active = on
        if on:
            self.drift, self.t_on = Drift(), None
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
        if self.t_on is None:
            self.t_on = self.now
        self.queue_draw()
        return GLib.SOURCE_CONTINUE

    def layer(self, snap, circles, mask, light, box, cover):
        """Una capa: la portada nítida e iluminada, vista a través de la mancha."""
        stops = gradient_stops()
        snap.push_mask(Gsk.MaskMode.ALPHA)
        snap.push_color_matrix(*mask)
        for cx, cy, r in circles:
            rho = r * FALLOFF
            center = Graphene.Point()
            center.init(cx, cy)
            snap.append_radial_gradient(rect(cx - rho, cy - rho, 2 * rho, 2 * rho),
                                        center, rho, rho, 0.0, 1.0, stops)
        snap.pop()   # fin del umbral
        snap.pop()   # fin de la máscara; lo siguiente es lo que se ve a través de ella
        snap.push_clip(box)
        snap.push_color_matrix(*light)
        snap.append_texture(self.tex, cover)
        snap.pop()
        snap.pop()
        snap.pop()

    def do_snapshot(self, snap):
        w, h = self.get_width(), self.get_height()
        if not (self.active and self.tex and self.drift and self.t_on is not None and w > 0 and h > 0):
            return
        t = self.now - self.t_on
        circles = self.drift.circles(w, h, t)
        pad = 2.0  # el halo y la fusión sobresalen del radio de cada lóbulo
        x0 = max(0, min(c[0] - c[2] * pad for c in circles))
        y0 = max(0, min(c[1] - c[2] * pad for c in circles))
        x1 = min(w, max(c[0] + c[2] * pad for c in circles))
        y1 = min(h, max(c[1] + c[2] * pad for c in circles))
        box = rect(x0, y0, x1 - x0, y1 - y0)
        tw, th = self.tex.get_width(), self.tex.get_height()
        k = max(w / tw, h / th)  # misma colocación que el fondo desenfocado (cubrir y centrar)
        cover = rect((w - tw * k) / 2, (h - th * k) / 2, tw * k, th * k)

        snap.push_opacity(min(1.0, t / 1.5))  # aparece con suavidad al activar la letra
        if HAS_MASK:
            self.layer(snap, circles, self.halo_mask, self.halo_light, box, cover)
            self.layer(snap, circles, self.core_mask, self.core_light, box, cover)
        else:  # GTK < 4.10: un círculo con el lóbulo principal
            cx, cy, r = circles[0]
            rr = Gsk.RoundedRect()
            rr.init_from_rect(rect(cx - r, cy - r, 2 * r, 2 * r), r)
            snap.push_rounded_clip(rr)
            snap.push_color_matrix(*self.core_light)
            snap.append_texture(self.tex, cover)
            snap.pop()
            snap.pop()
        snap.pop()
        