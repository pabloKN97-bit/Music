"""Ajustes de estilo del usuario (paleta, fondo, transparencia, desenfoque y tipografía)."""
import json
import os
import re

from .typography import BY_NAME

DIR = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "glassplayer")
FILE = os.path.join(DIR, "settings.json")
COLOR_KEYS = ("accent", "bg_top", "bg_bottom", "text")

PRESETS = [
    {"name": "Rosa cristal", "accent": "#ff5d8f", "bg_top": "#4d4d4f", "bg_bottom": "#0e0e10", "text": "#f6f8fb"},
    {"name": "Océano", "accent": "#4cc3ff", "bg_top": "#1b3a5c", "bg_bottom": "#09131f", "text": "#f2f7fc"},
    {"name": "Esmeralda", "accent": "#3ec9a7", "bg_top": "#174238", "bg_bottom": "#081412", "text": "#f2fbf8"},
    {"name": "Ámbar", "accent": "#f5a623", "bg_top": "#4a3216", "bg_bottom": "#140d06", "text": "#fcf7ef"},
    {"name": "Lavanda", "accent": "#a66bff", "bg_top": "#332252", "bg_bottom": "#100b1a", "text": "#f6f2fc"},
]

DEFAULT_THEME = {
    "accent": "#ff5d8f",
    "bg_top": "#4d4d4f",
    "bg_bottom": "#0e0e10",
    "text": "#f6f8fb",
    "transparency": 0,
    "bg_blur": 40,          # 0 = nítido … 100 = muy desenfocado (solo para fondo personalizado)
    "lyrics_font": "",
    "bg_image": None,
}


def is_hex(s):
    return isinstance(s, str) and bool(re.fullmatch(r"#[0-9a-fA-F]{6}", s))


def rgb_of(hex_color):
    h = hex_color.lstrip("#")
    return f"{int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)}"


def load():
    """Lee los ajustes y devuelve siempre un tema válido (valores erróneos o ausentes -> los de fábrica)."""
    try:
        with open(FILE, encoding="utf-8") as f:
            raw = json.load(f)
    except Exception:
        raw = {}
    if not isinstance(raw, dict):
        raw = {}
    theme = dict(DEFAULT_THEME)
    for k in COLOR_KEYS:
        if is_hex(raw.get(k)):
            theme[k] = raw[k].lower()
    try:
        theme["transparency"] = max(0, min(85, int(raw.get("transparency", 0))))
    except (TypeError, ValueError):
        pass
    try:
        theme["bg_blur"] = max(0, min(100, int(raw.get("bg_blur", 40))))
    except (TypeError, ValueError):
        pass
    font = raw.get("lyrics_font")
    if isinstance(font, str) and font in BY_NAME:
        theme["lyrics_font"] = font
    img = raw.get("bg_image")
    if isinstance(img, str) and os.path.isfile(img):
        theme["bg_image"] = img
    return theme


def save(theme):
    os.makedirs(DIR, exist_ok=True)
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(theme, f, indent=2, ensure_ascii=False)
        