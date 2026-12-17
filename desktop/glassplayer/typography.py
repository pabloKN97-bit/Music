"""Tipografías para la letra. Van incluidas en fonts/ (licencias en fonts/licencias/),
así se ven igual en cualquier equipo sin instalar nada."""
import ctypes
import os

from gi.repository import PangoCairo

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")

# (familia, archivo, grosor, escala). La escala encoge las letras muy anchas y agranda las muy pequeñas.
FONTS = [
    ("Montserrat", "Montserrat[wght].ttf", 800, 0.95),
    ("Poppins", "Poppins-ExtraBold.ttf", 800, 0.95),
    ("Raleway", "Raleway[wght].ttf", 800, 1.0),
    ("Oswald", "Oswald[wght].ttf", 700, 1.05),
    ("Comfortaa", "Comfortaa[wght].ttf", 700, 0.95),
    ("Fredoka", "Fredoka[wdth,wght].ttf", 700, 1.0),
    ("Playfair Display", "PlayfairDisplay[wght].ttf", 800, 0.95),
    ("Lora", "Lora[wght].ttf", 700, 1.0),
    ("Cinzel", "Cinzel[wght].ttf", 800, 0.9),
    ("Abril Fatface", "AbrilFatface-Regular.ttf", 400, 1.0),
    ("Bebas Neue", "BebasNeue-Regular.ttf", 400, 1.15),
    ("Anton", "Anton-Regular.ttf", 400, 1.05),
    ("Archivo Black", "ArchivoBlack-Regular.ttf", 400, 0.9),
    ("Righteous", "Righteous-Regular.ttf", 400, 0.95),
    ("Bungee", "Bungee-Regular.ttf", 400, 0.8),
    ("Orbitron", "Orbitron[wght].ttf", 800, 0.8),
    ("Monoton", "Monoton-Regular.ttf", 400, 0.85),
    ("Press Start 2P", "PressStart2P-Regular.ttf", 400, 0.55),
    ("Special Elite", "SpecialElite-Regular.ttf", 400, 0.95),
    ("Permanent Marker", "PermanentMarker-Regular.ttf", 400, 0.9),
    ("Caveat", "Caveat[wght].ttf", 700, 1.15),
    ("Dancing Script", "DancingScript[wght].ttf", 700, 1.05),
    ("Pacifico", "Pacifico-Regular.ttf", 400, 0.85),
    ("Lobster", "Lobster-Regular.ttf", 400, 1.0),
    ("Great Vibes", "GreatVibes-Regular.ttf", 400, 1.15),
]
BY_NAME = {f[0]: f for f in FONTS}
SIZES = (120, 64, 42, 30)  # palabra actual y las tres anteriores (igual que en style.py)


def register():
    """Da a conocer las fuentes incluidas a la app. Llamar antes de crear la interfaz."""
    paths = [p for p in (os.path.join(DIR, f[1]) for f in FONTS) if os.path.isfile(p)]
    font_map = PangoCairo.FontMap.get_default()
    if hasattr(font_map, "add_font_file"):  # Pango 1.56+
        for p in paths:
            try:
                font_map.add_font_file(p)
            except Exception as e:
                print("No se pudo cargar la fuente", p, e)
        return
    try:  # Pango anterior (Ubuntu 24.04): se registran directamente en fontconfig
        fc = ctypes.CDLL("libfontconfig.so.1")
        fc.FcConfigAppFontAddFile.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        for p in paths:
            fc.FcConfigAppFontAddFile(None, os.fsencode(p))
        if hasattr(font_map, "config_changed"):
            font_map.config_changed()
    except OSError as e:
        print("No se pudieron cargar las fuentes incluidas:", e)


def lyrics_css(name):
    """CSS que se añade al estilo. Con la predeterminada no añade nada."""
    if name not in BY_NAME:
        return ""
    family, _file, weight, scale = BY_NAME[name]
    sizes = "".join(f".ly{i} {{ font-size: {round(s * scale)}px; }}\n" for i, s in enumerate(SIZES))
    return f".ly {{ font-family: '{family}'; font-weight: {weight}; }}\n{sizes}"
    
