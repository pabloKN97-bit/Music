"""Vista de letra del modo concentración: palabras grandes que aparecen al ritmo de la canción."""
import bisect
import threading

from gi.repository import GLib, Gst, Gtk

from . import lyrics

SHIFT = (0, -90, 70, -40)  # desplazamiento horizontal para escalonar las palabras


class LyricsView:
    def __init__(self, app, overlay, center, hide):
        self.app, self.center, self.hide = app, center, hide
        self.words, self.times, self.key, self.enabled = [], [], None, False
        self.box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, halign=Gtk.Align.CENTER,
                           valign=Gtk.Align.CENTER, can_target=False, visible=False)
        self.labels = [Gtk.Label() for _ in range(4)]  # 0 = palabra actual, abajo
        for i in reversed(range(4)):
            self.labels[i].add_css_class("ly")
            self.labels[i].add_css_class(f"ly{i}")
            self.box.append(self.labels[i])
        overlay.add_overlay(self.box)
        self.button = Gtk.Button(label="Aa", halign=Gtk.Align.END, valign=Gtk.Align.END,
                                 margin_end=34, margin_bottom=34, tooltip_text="Letra")
        self.button.add_css_class("ly-btn")
        self.button.set_sensitive(False)
        self.button.connect("clicked", self.toggle)
        overlay.add_overlay(self.button)
        GLib.timeout_add(60, self.tick)

    def set_track(self, t):
        key = (t["title"], t["artist"], t["duration"]) if t else None
        if key == self.key:
            return
        self.key, self.words, self.times = key, [], []
        self.button.set_sensitive(False)
        self.apply()
        if key:
            threading.Thread(target=lambda: GLib.idle_add(self.loaded, key, lyrics.fetch(*key), priority=GLib.PRIORITY_DEFAULT),
                             daemon=True).start()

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

    def animate(self, label, back):
        """Alterna entre dos animaciones iguales: cambiar de nombre es lo que la reinicia."""
        b = label.has_css_class(f"a{back}")
        label.remove_css_class(f"a{back}" if b else f"b{back}")
        label.add_css_class(f"b{back}" if b else f"a{back}")

    def tick(self):
        if not (self.app.focus_mode and self.box.get_visible()):
            return True
        ok, pos = self.app.gst.query_position(Gst.Format.TIME)
        if not ok:
            return True
        i = bisect.bisect_right(self.times, pos / Gst.SECOND + 0.15) - 1
        shown = True
        for back, label in enumerate(self.labels):
            j = i - back
            shown = shown and j >= 0 and bool(self.words[j][1])  # una pausa limpia la pantalla
            text = self.words[j][1] if shown else ""
            if label.get_label() != text:
                self.animate(label, back)
                label.set_label(text)
                x = SHIFT[j % 4] if text else 0
                label.set_margin_start(max(x, 0))
                label.set_margin_end(max(-x, 0))
        return True
    