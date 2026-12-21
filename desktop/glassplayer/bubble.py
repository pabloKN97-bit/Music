"""Aura luminosa orgánica para el modo concentración: manchas suaves que derivan y
respiran detrás de la letra (sin el recorte duro tipo "gooey" del mask anterior).

Se dibuja con GSK/GTK4 usando degradados radiales amplios y de baja opacidad
sobre la textura de portada, para lograr el resplandor ambiental del vídeo."""
import math
import random

import gi

gi.require_version("Graphene", "1.0")
gi.require_version("Gsk", "4.0")
from gi.repository import Gdk, GLib, Graphene, Gsk, Gtk

_stops = None


def rect(x, y, w, h):
    r = Graphene.Rect()
    r.init(x, y, w, h)
    return r


def soft_stops():
    """Caída muy suave (1 - x²)³ para halos amplios sin bordes marcados."""
    global _stops
    if _stops is None:
        _stops = []
        for i in range(11):
            x = i / 10
            c = Gdk.RGBA()
            c.red = c.green = c.blue = 1.0
            c.alpha = (1 - x * x) ** 3
            s = Gsk.ColorStop()
            s.offset, s.color = x, c
            _stops.append(s)
    return _stops


class Orb:
    """Un foco de luz/nitidez que cruza lentamente y cambia de tamaño."""

    def __init__(self, w, h, now, idx=0):
        short = min(w, h)
        self.r0 = short * random.uniform(0.28, 0.48)
        self.t0 = now - random.uniform(0, 8)
        self.dur = random.uniform(10, 15) #velocidad del fluido borroso en las letras
        self.phase = idx * 2.1 + random.uniform(0, 1.4)
        self.sway = short * random.uniform(0.08, 0.18)
        self.freq = random.uniform(0.22, 0.42)
        self.alpha_peak = (0.34, 0.24, 0.18)[idx % 3]
        side = (idx + random.randint(0, 1)) % 2
        ext = self.r0 * 1.3
        if side == 0:
            l2r = random.random() < 0.5
            self.a = (-ext if l2r else w + ext, h * random.uniform(0.2, 0.8))
            self.b = (w + ext if l2r else -ext, h * random.uniform(0.2, 0.8))
        else:
            t2b = random.random() < 0.5
            self.a = (w * random.uniform(0.2, 0.8), -ext if t2b else h + ext)
            self.b = (w * random.uniform(0.2, 0.8), h + ext if t2b else -ext)

    def state(self, now):
        elapsed = (now - self.t0) % self.dur
        s = elapsed / self.dur
        # Entrada y salida suaves en los extremos del recorrido
        edge = math.sin(math.pi * s) ** 0.65
        dx, dy = self.b[0] - self.a[0], self.b[1] - self.a[1]
        norm = math.hypot(dx, dy) or 1.0
        sway = self.sway * math.sin(2.0 * math.pi * s + self.phase)
        cx = self.a[0] + dx * s - dy / norm * sway
        cy = self.a[1] + dy * s + dx / norm * sway
        breath = 1.0 + 0.18 * math.sin(self.freq * now + self.phase)
        r = self.r0 * breath
        alpha = self.alpha_peak * (0.65 + 0.35 * math.sin(self.freq * 0.7 * now + self.phase)) * edge
        return cx, cy, r, alpha


class BubbleBackground(Gtk.Widget):
    __gtype_name__ = "GlassBubbleBackground"

    def __init__(self):
        super().__init__(hexpand=True, vexpand=True)
        self.set_can_target(False)
        self.tex, self.active, self.tick_id, self.now = None, False, 0, 0.0
        self.orbs = []
        self._size = (0, 0)

    def set_cover(self, texture):
        """Portada nítida para revelar suavemente en los focos de luz."""
        self.tex = texture
        self.queue_draw()

    def set_active(self, on):
        if on == self.active:
            return
        self.active = on
        if on:
            self.orbs = []
            self._size = (0, 0)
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
            if not self.orbs or abs(w - self._size[0]) > 120 or abs(h - self._size[1]) > 120:
                self.orbs = [Orb(w, h, self.now, idx=i) for i in range(3)]
                self._size = (w, h)
        self.queue_draw()
        return GLib.SOURCE_CONTINUE

    def do_snapshot(self, snap):
        w, h = self.get_width(), self.get_height()
        if not (self.active and self.tex and self.orbs and w > 0 and h > 0):
            return

        tw, th = self.tex.get_width(), self.tex.get_height()
        if tw <= 0 or th <= 0:
            return
        k = max(w / tw, h / th)
        cover = rect((w - tw * k) / 2, (h - th * k) / 2, tw * k, th * k)

        stops = soft_stops()
        has_mask = hasattr(Gtk.Snapshot, "push_mask")

        for orb in self.orbs:
            cx, cy, r, alpha = orb.state(self.now)
            if alpha <= 0.01:
                continue
            center = Graphene.Point()
            center.init(cx, cy)
            bounds = rect(cx - r, cy - r, 2 * r, 2 * r)

            if has_mask:
                snap.push_mask(Gsk.MaskMode.ALPHA)
                snap.append_radial_gradient(bounds, center, r * 0.25, r, 0.0, 1.0, stops)
                snap.pop()
                snap.push_opacity(alpha)
                snap.append_texture(self.tex, cover)
                snap.pop()
                snap.pop()
            else:
                snap.push_opacity(alpha * 0.55)
                snap.append_radial_gradient(bounds, center, r * 0.15, r, 0.0, 1.0, stops)
                snap.pop()
