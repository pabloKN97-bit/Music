"""Estilo Apple Music "glass": tokens de Reparaciones.txt adaptados a CSS de GTK4.
GTK no soporta backdrop-filter, así que el desenfoque lo da la portada borrosa del fondo
y las capas translúcidas con brillo superior (inset) recrean el cristal.

El CSS es una plantilla: build_css(tema) la rellena con la paleta y la transparencia elegidas.
Con el tema por defecto el resultado es el mismo estilo de siempre."""
from string import Template

from .settings import PRESETS, rgb_of
from .typography import lyrics_css

TEMPLATE = Template("""
window.glass {
  background-color: rgba(0,0,0,$g_tint);
  background-image: linear-gradient(180deg, rgba($top_rgb,$op) 0%, rgba($bot_rgb,$op) 100%);
  color: $text;
  font-family: 'Inter', 'Ubuntu', sans-serif;
}
.shell { background: rgba(255,255,255,$a_shell); box-shadow: inset 0 0 0 1px rgba(255,255,255,$g_edge); }
.sub, .crumb, .num { color: rgba($text_rgb,0.50); }
.nm { font-weight: 600; font-size: 13.5px; }

/* barra de título */
headerbar.glass-bar {
  background: rgba(255,255,255,$a_bar); border: none; border-bottom: 1px solid rgba(255,255,255,0.08);
  box-shadow: none; color: $text; min-height: 56px;
}
.brand { font-family: 'Instrument Serif', 'Playfair Display', serif; font-size: 22px; padding: 0 8px; }
.global-search {
  background: rgba(0,0,0,0.22); color: $text; border: 1px solid rgba(255,255,255,0.08);
  border-radius: 10px; box-shadow: inset 0 1px 0 rgba(255,255,255,0.08); min-width: 340px;
}

/* barra lateral */
.side { border-right: 1px solid rgba(255,255,255,0.08); padding: 14px 8px 14px 14px; }
.side-title { font-size: 11px; font-weight: 600; letter-spacing: 0.08em; color: rgba($text_rgb,0.50); margin: 10px 8px 4px; }
button.side-item {
  background: transparent; background-image: none; border: none; box-shadow: none;
  border-radius: 8px; padding: 7px 10px; color: rgba($text_rgb,0.74); font-weight: 500; font-size: 13.5px;
}
button.side-item image { color: $accent; }
button.side-item:hover { background: rgba(255,255,255,0.06); color: $text; }
button.side-item.on {
  background-image: linear-gradient(180deg, rgba(255,255,255,0.18), rgba(255,255,255,0.06));
  color: $text; box-shadow: inset 0 1px 0 rgba(255,255,255,0.35);
}
entry.new-list { background: rgba(0,0,0,0.22); color: $text; border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; margin-top: 8px; }

/* contenido */
.main { padding: 18px 22px 8px; }
.page-title { font-size: 28px; font-weight: 700; letter-spacing: -0.02em; }
.crumb { font-size: 12px; letter-spacing: 0.04em; }
list, row { background: transparent; color: $text; }
.row-item { border-radius: 10px; padding: 7px 8px; }
.row-item:hover { background: rgba(255,255,255,0.06); }
.row-item.playing {
  background-image: linear-gradient(180deg, rgba($accent_rgb,0.16), rgba($accent_rgb,0.04));
  box-shadow: inset 0 0 0 1px rgba($accent_rgb,0.25);
}
.row-item.playing .num { color: $accent; }
.cv { border-radius: 8px; background: rgba(255,255,255,0.12); box-shadow: inset 0 1px 0 rgba(255,255,255,0.4); }

/* botones */
button.btn-primary {
  background-image: linear-gradient(180deg, #ffffff 0%, #d8e0e8 100%); color: #0a1018; border: none;
  border-radius: 999px; padding: 9px 18px; font-weight: 600;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.9), inset 0 -1px 0 rgba(0,0,0,0.18), 0 8px 20px -6px rgba(0,0,0,0.4);
}
button.btn-ghost { background: rgba(0,0,0,0.28); background-image: none; color: #fff; border: 1px solid rgba(255,255,255,0.32); border-radius: 999px; padding: 9px 18px; font-weight: 600; }
button.btn-ghost:hover { background: rgba(0,0,0,0.42); }
button.btn-ghost.on, button.btn-ghost.on:hover { background: $accent; background-image: none; border-color: $accent; }
button.ibtn, button.heart, button.cbtn {
  background: transparent; background-image: none; border: none; box-shadow: none;
  color: rgba($text_rgb,0.55); border-radius: 8px;
}
button.ibtn:hover, button.cbtn:hover { color: $text; background: rgba(255,255,255,0.08); }
button.heart:hover, button.heart.on { color: $accent; }
button.cbtn { color: rgba($text_rgb,0.74); border-radius: 999px; min-width: 34px; min-height: 34px; }
button.play {
  background-image: linear-gradient(180deg, #ffffff, #cdd5dd); color: #0a1018; border-radius: 999px; border: none;
  min-width: 44px; min-height: 44px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.9), inset 0 -2px 4px rgba(0,0,0,0.18), 0 0 0 4px rgba(255,255,255,0.08), 0 8px 22px -6px rgba(0,0,0,0.55);
}
button.play:hover { background-image: linear-gradient(180deg, #ffffff, #e2e8ee); }

/* barra de reproducción */
.transport { border-top: 1px solid rgba(255,255,255,0.08); background: rgba(0,0,0,$a_transport); padding: 10px 22px; min-height: 88px; }
scale trough { background: rgba(255,255,255,0.12); min-height: 5px; border-radius: 999px; }
scale highlight { background-image: linear-gradient(90deg, #e8ecf0, #ffffff); border-radius: 999px; }
scale slider { background: #fff; min-width: 13px; min-height: 13px; border-radius: 999px; box-shadow: 0 4px 10px rgba(0,0,0,0.4); }

/* menús emergentes */
popover > contents {
  background: rgba(28,29,32,0.92); border: 1px solid rgba(255,255,255,0.10); border-radius: 12px; padding: 6px;
  box-shadow: 0 8px 28px -6px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.08);
}
button.menu-item { background: transparent; background-image: none; border: none; box-shadow: none; color: $text; border-radius: 8px; padding: 8px 10px; font-weight: 500; }
button.menu-item:hover { background: rgba(255,255,255,0.08); }

/* ---------- modo concentración ---------- */
.focus-screen {
  background-color: #09070c;
  background-image: linear-gradient(135deg, rgba($top_rgb,0.36), rgba($bot_rgb,0.58));
  color: $text; font-family: 'SF Pro Display', 'Inter', 'Cantarell', 'Ubuntu', sans-serif;
}
.focus-bg { opacity: 1; }
.focus-shade { background-image: linear-gradient(180deg, rgba(0,0,0,0.12), rgba(0,0,0,0.20) 55%, rgba(0,0,0,0.60));
  box-shadow: inset 0 0 52px 7px rgba($accent_rgb,0.55), inset 0 0 120px rgba($accent_rgb,0.25); }
.focus-content { min-width: 380px; }
.ly { color: rgba($text_rgb,0.95); font-weight: 800; text-shadow: 0 2px 18px rgba(0,0,0,0.55); }
.ly0 { font-size: 120px; }
.ly1 { font-size: 64px; opacity: 0.75; }
.ly2 { font-size: 42px; opacity: 0.45; }
.ly3 { font-size: 30px; opacity: 0.22; }
@keyframes ly-a0 { from { transform: translateY(36px) scale(0.8); opacity: 0; } to { transform: none; opacity: 1; } }
.ly.a0 { animation: ly-a0 320ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
@keyframes ly-b0 { from { transform: translateY(36px) scale(0.8); opacity: 0; } to { transform: none; opacity: 1; } }
.ly.b0 { animation: ly-b0 320ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
@keyframes ly-a1 { from { transform: translateY(48px) scale(1.6); opacity: 1; } to { transform: none; opacity: 0.75; } }
.ly.a1 { animation: ly-a1 320ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
@keyframes ly-b1 { from { transform: translateY(48px) scale(1.6); opacity: 1; } to { transform: none; opacity: 0.75; } }
.ly.b1 { animation: ly-b1 320ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
@keyframes ly-a2 { from { transform: translateY(30px) scale(1.4); opacity: 0.75; } to { transform: none; opacity: 0.45; } }
.ly.a2 { animation: ly-a2 320ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
@keyframes ly-b2 { from { transform: translateY(30px) scale(1.4); opacity: 0.75; } to { transform: none; opacity: 0.45; } }
.ly.b2 { animation: ly-b2 320ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
@keyframes ly-a3 { from { transform: translateY(20px) scale(1.3); opacity: 0.45; } to { transform: none; opacity: 0.22; } }
.ly.a3 { animation: ly-a3 320ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
@keyframes ly-b3 { from { transform: translateY(20px) scale(1.3); opacity: 0.45; } to { transform: none; opacity: 0.22; } }
.ly.b3 { animation: ly-b3 320ms cubic-bezier(0.2, 0.8, 0.2, 1) both; }
.ly-btn { min-width: 40px; min-height: 40px; padding: 0; border-radius: 999px; color: $text;
  background: rgba(0,0,0,0.35); background-image: none; border: none; }
.f-date, .f-clock { font-family: 'New York', 'Playfair Display', 'Noto Serif', 'DejaVu Serif', serif;
  font-style: italic; }
.f-date { color: rgba($text_rgb,0.75); font-size: 19px; font-weight: 500; }
.f-clock { color: rgba($text_rgb,0.62); font-size: 108px; font-weight: 500;
  text-shadow: 0 0 30px rgba($accent_rgb,0.35); }
.f-cover { border-radius: 8px; background: transparent; box-shadow: 0 22px 48px -16px rgba(0,0,0,0.60); }
.f-mini { min-width: 290px; padding: 10px 14px; border-radius: 20px;
  background: rgba(0,0,0,0.30); border: 1px solid rgba($text_rgb,0.22);
  box-shadow: inset 0 1px 0 rgba($text_rgb,0.35), 0 12px 36px rgba(0,0,0,0.24); }
.f-title { color: $text; font-weight: 700; font-size: 14px; }
.f-artist { color: rgba($text_rgb,0.60); font-weight: 500; font-size: 12px; }
.f-time { color: rgba($text_rgb,0.60); font-weight: 500; font-size: 11px; }
.f-mini scale trough { background: rgba($text_rgb,0.25); min-height: 4px; border-radius: 999px; }
.f-mini scale highlight { background: $text; border-radius: 999px; }
.f-mini scale slider { min-width: 7px; min-height: 7px; opacity: 0.65; }
.f-controls button.cbtn, .f-controls button.f-play {
  background: transparent; background-image: none; color: $text; border: none; box-shadow: none;
  border-radius: 999px; min-width: 34px; min-height: 34px; padding: 0;
}
.f-controls button.cbtn:hover, .f-controls button.f-play:hover { background: rgba($text_rgb,0.12); }
.f-controls button.f-play { min-width: 44px; min-height: 44px; }
.f-controls menubutton > button { background: transparent; background-image: none; color: $text;
  border: none; box-shadow: none; border-radius: 999px; min-width: 34px; min-height: 34px; padding: 0; }
.f-controls menubutton > button:hover, .f-controls menubutton > button:checked { background: rgba($text_rgb,0.12); }
.f-controls button image { -gtk-icon-size: 22px; }
.f-controls button.f-play image { -gtk-icon-size: 30px; }

/* ---------- panel «Personalizar estilo» ---------- */
window.style-panel { background: #1c1d20; color: #f6f8fb; font-family: 'Inter', 'Ubuntu', sans-serif; }
.panel-h { font-size: 20px; font-weight: 700; }
.panel-sec { font-size: 11px; font-weight: 600; letter-spacing: 0.08em; color: rgba(246,248,251,0.50); }
.panel-hint { font-size: 12px; color: rgba(246,248,251,0.50); }
button.panel-btn {
  background: rgba(255,255,255,0.08); background-image: none; color: #f6f8fb; border: 1px solid rgba(255,255,255,0.14);
  border-radius: 999px; padding: 6px 14px; font-weight: 500; box-shadow: none;
}
button.panel-btn:hover { background: rgba(255,255,255,0.16); }
button.swatch { min-width: 30px; min-height: 30px; padding: 0; border-radius: 999px; border: 2px solid rgba(255,255,255,0.35); box-shadow: none; }
button.swatch:hover { border-color: #ffffff; }
window.style-panel dropdown > button {
  background: rgba(255,255,255,0.08); background-image: none; color: #f6f8fb; border: 1px solid rgba(255,255,255,0.14);
  border-radius: 10px; box-shadow: none; min-height: 34px;
}
window.style-panel dropdown > button:hover { background: rgba(255,255,255,0.16); }
window.style-panel dropdown popover listview { background: transparent; color: #f6f8fb; }
window.style-panel dropdown popover row:hover, window.style-panel dropdown popover row:selected { background: rgba(255,255,255,0.12); }

/* novedades: cajas de género */
.genre-box { border-radius: 14px; min-width: 180px; box-shadow: inset 0 1px 0 rgba(255,255,255,0.35), 0 8px 20px -8px rgba(0,0,0,0.5); }
.genre-box:hover { box-shadow: inset 0 1px 0 rgba(255,255,255,0.55), 0 0 0 2px rgba(255,255,255,0.35), 0 10px 24px -8px rgba(0,0,0,0.6); }
.genre-name { font-weight: 700; font-size: 17px; color: #ffffff; text-shadow: 0 1px 6px rgba(0,0,0,0.35); }
.genre-pic { border-radius: 10px; box-shadow: 0 6px 16px -4px rgba(0,0,0,0.55); }
.g0 { background-image: linear-gradient(135deg, #ff5d8f, #b03060); }
.g1 { background-image: linear-gradient(135deg, #5b8def, #2a3f9e); }
.g2 { background-image: linear-gradient(135deg, #3ec9a7, #1b6f78); }
.g3 { background-image: linear-gradient(135deg, #f5a623, #b5541a); }
.g4 { background-image: linear-gradient(135deg, #a66bff, #5a2a9e); }
.g5 { background-image: linear-gradient(135deg, #ff7a59, #a82f3c); }
.g6 { background-image: linear-gradient(135deg, #4cc3ff, #1f5f9e); }
.g7 { background-image: linear-gradient(135deg, #8bd450, #3d7a2e); }
button.gstar { background: rgba(0,0,0,0.25); background-image: none; border: none; box-shadow: none; color: rgba(255,255,255,0.8); border-radius: 999px; min-width: 28px; min-height: 28px; padding: 0; }
button.gstar:hover { background: rgba(0,0,0,0.4); color: #ffffff; }
button.gstar.on { color: #ffd60a; }
.genre-flow { padding: 4px 2px 18px; }
""")


def swatch_css():
    """Un círculo por paleta: mitad color de fondo, mitad color de acento."""
    return "".join(
        f"button.swatch.sw{i} {{ background-image: linear-gradient(135deg, {p['bg_top']} 0%, {p['bg_top']} 50%, "
        f"{p['accent']} 50%, {p['accent']} 100%); }}\n" for i, p in enumerate(PRESETS))


def build_css(theme):
    t = theme["transparency"] / 100
    op = max(0.15, 1 - t)  # nunca por debajo del 15 %: la ventana jamás desaparece del todo
    return TEMPLATE.substitute(
        accent=theme["accent"], accent_rgb=rgb_of(theme["accent"]),
        text=theme["text"], text_rgb=rgb_of(theme["text"]),
        top_rgb=rgb_of(theme["bg_top"]), bot_rgb=rgb_of(theme["bg_bottom"]),
        op=f"{op:.2f}",
        a_shell=f"{0.10 * op:.3f}", a_bar=f"{0.06 * op:.3f}", a_transport=f"{0.15 * op:.3f}",
        g_tint=f"{0.22 * t:.3f}",  # tinte oscuro que mantiene legible el texto al ver otras ventanas detrás (0 con 0 %)
        g_edge=f"{0.30 * t:.3f}",  # filo claro del cristal (0 con 0 %)
    ) + swatch_css() + lyrics_css(theme.get("lyrics_font", ""))
