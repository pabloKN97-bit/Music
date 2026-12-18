"""Vista de letra del modo concentración: palabras grandes con transición fluida al ritmo de la canción."""
import bisect
import math
import threading

from gi.repository import GLib, Gst, Gtk

from . import lyrics

SHIFT = (0, -84, 66, -38)       # desplazamiento horizontal objetivo para escalonar las palabras
SLOT_Y_OFFSET = (0, -18, -32, -44)  # ajuste vertical sutil durante la entrada/subida
SLOT_ALPHA = (1.0, 0.72, 0.42, 0.20)
SLOT_SCALE = (1.04, 0.96, 0.90, 0.85)


def _lerp(a, b, t):
    return a + (b - a) * t


def _ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


class LyricsView:
    def __init__(self, app, overlay, center, hide):
        self.app, self.center, self.hide = app, center, hide
        self.words, self.times, self.key, self.enabled = [], [], None, False

        self.box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            halign=Gtk.Align.CENTER,
            valign=Gtk.Align.CENTER,
            can_target=False,
            visible=False,
        )
        self.labels = [Gtk.Label() for _ in range(4)]  # 0 = palabra actual, abajo
        self._state = [
            {"text": "", "x": 0.0, "alpha": 0.0, "scale": 1.0, "changed_at": 0.0}
            for _ in range(4)
        ]
        for i in reversed(range(4)):
            self.labels[i].add_css_class("ly")
            self.labels[i].add_css_class(f"ly{i}")
            self.labels[i].set_opacity(0.0)
            self.box.append(self.labels[i])
        overlay.add_overlay(self.box)

        self.button = Gtk.Button(
            label="Aa",
            halign=Gtk.Align.END,
            valign=Gtk.Align.END,
            margin_end=34,
            margin_bottom=34,
            tooltip_text="Letra",
        )
        self.button.add_css_class("ly-btn")
        self.button.set_sensitive(False)
        self.button.connect("clicked", self.toggle)
        overlay.add_overlay(self.button)

        self._last_frame_us = None
        self._last_idx = -1
        self._tick_id = self.box.add_tick_callback(self.on_tick)

    def set_track(self, t):
        key = (t["title"], t["artist"], t["duration"]) if t else None
        if key == self.key:
            return
        self.key, self.words, self.times = key, [], []
        self._last_idx = -1
        for st, lbl in zip(self._state, self.labels):
            st["text"] = ""
            st["x"] = 0.0
            st["alpha"] = 0.0
            lbl.set_label("")
            lbl.set_opacity(0.0)
        self.button.set_sensitive(False)
        self.apply()
        if key:
            threading.Thread(
                target=lambda: GLib.idle_add(
                    self.loaded, key, lyrics.fetch(*key), priority=GLib.PRIORITY_DEFAULT
                ),
                daemon=True,
            ).start()

    def loaded(self, key, lrc):
        if key == self.key:  # la canción no ha cambiado mientras tanto
            self.words = lyrics.words(lyrics.parse(lrc))
            self.times = [w[0] for w in self.words]
            self.button.set_sensitive(bool(self.words))
            self.apply()
        return False

    def toggle(self, *_):
        self.enabled = not self.enabled
        self.apply()

    def apply(self):
        on = self.enabled and bool(self.words)
        self.box.set_visible(on)
        if self.app.focus_bubble:  # la burbuja solo sale con la letra en pantalla
            self.app.focus_bubble.set_active(on)
        for w in self.hide:
            w.set_visible(not on)
        self.center.set_valign(Gtk.Align.START if on else Gtk.Align.CENTER)

    def on_tick(self, _widget, clock):
        if not (self.app.focus_mode and self.box.get_visible()):
            self._last_frame_us = None
            return GLib.SOURCE_CONTINUE

        now_us = clock.get_frame_time()
        if self._last_frame_us is None:
            dt = 1.0 / 60.0
        else:
            dt = max(0.001, min(0.05, (now_us - self._last_frame_us) / 1_000_000.0))
        self._last_frame_us = now_us

        ok, pos = self.app.gst.query_position(Gst.Format.TIME)
        if not ok or not self.times:
            return GLib.SOURCE_CONTINUE

        pos_s = pos / Gst.SECOND + 0.15
        i = bisect.bisect_right(self.times, pos_s) - 1

        # Progreso normalizado dentro de la palabra actual para suavizar la entrada
        enter = 1.0
        if 0 <= i < len(self.times):
            t0 = self.times[i]
            t1 = self.times[i + 1] if i + 1 < len(self.times) else t0 + 0.8
            dur = max(0.18, min(1.2, t1 - t0))
            enter = _ease_out_cubic((pos_s - t0) / dur)

        # Velocidad de interpolación independiente del refresco del monitor
        smooth_pos = 1.0 - math.exp(-11.0 * dt)
        smooth_alpha = 1.0 - math.exp(-9.5 * dt)

        shown = True
        for back, label in enumerate(self.labels):
            j = i - back
            st = self._state[back]
            shown = shown and j >= 0 and bool(self.words[j][1])
            text = self.words[j][1] if shown else ""

            if text != st["text"]:
                st["text"] = text
                st["changed_at"] = pos_s
                label.set_label(text)
                if back == 0 and text:
                    # Arranca ligeramente atenuada para que la entrada sea suave
                    st["alpha"] = min(st["alpha"], 0.25)

            target_x = float(SHIFT[j % 4]) if text else st["x"]
            st["x"] = _lerp(st["x"], target_x, smooth_pos)
            ix = round(st["x"])
            label.set_margin_start(max(ix, 0))
            label.set_margin_end(max(-ix, 0))

            if text:
                target_alpha = SLOT_ALPHA[back] * (0.35 + 0.65 * enter if back == 0 else 1.0)
            else:
                # En pausas, las palabras anteriores se desvanecen suavemente en vez de desaparecer de golpe
                target_alpha = 0.0

            st["alpha"] = _lerp(st["alpha"], target_alpha, smooth_alpha)
            label.set_opacity(max(0.0, min(1.0, st["alpha"])))

        self._last_idx = i
        return GLib.SOURCE_CONTINUE
    