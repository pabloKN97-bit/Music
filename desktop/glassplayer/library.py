"""Biblioteca: etiquetas MP3, portadas, listas de canciones y favoritos en ~/.local/share/glassplayer."""
import colorsys
import json
import os
import time

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf, Gio, GLib
import mutagen
from mutagen.id3 import APIC, ID3, ID3NoHeaderError, TALB, TIT2, TPE1

DATA = os.path.join(GLib.get_user_data_dir(), "glassplayer")
COVERS = os.path.join(DATA, "covers")
BACKGROUNDS = os.path.join(DATA, "backgrounds")
LIB = os.path.join(DATA, "library.json")
os.makedirs(COVERS, exist_ok=True)

# Lista que existe siempre: aquí van los MP3 que genera el botón de descarga.
DOWNLOADS_PLAYLIST = "DescargadasSinConexion"

# Cuántas canciones se recuerdan en la lista de inicio «Recientes».
RECENT_MAX = 50


def _downloads_dir():
    """<carpeta Música del usuario>/GlassPlayer (si no hay carpeta Música configurada, ~/Music)."""
    home = os.path.expanduser("~")
    music = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_MUSIC)
    if not music or os.path.abspath(music) == os.path.abspath(home):
        music = os.path.join(home, "Music")
    return os.path.join(music, "GlassPlayer")


DOWNLOADS = _downloads_dir()


def fmt(sec):
    sec = int(sec or 0)
    return f"{sec // 60}:{sec % 60:02d}"


def save_cover(data: bytes):
    """Recorta la imagen en cuadrado (máx. 800 px), la guarda como JPEG y devuelve la ruta."""
    try:
        ld = GdkPixbuf.PixbufLoader()
        ld.write(data)
        ld.close()
        pb = ld.get_pixbuf()
        s = min(pb.get_width(), pb.get_height())
        pb = pb.new_subpixbuf((pb.get_width() - s) // 2, (pb.get_height() - s) // 2, s, s)
        if s > 800:
            pb = pb.scale_simple(800, 800, GdkPixbuf.InterpType.BILINEAR)
        path = os.path.join(COVERS, f"c{time.time_ns()}.jpg")
        pb.savev(path, "jpeg", ["quality"], ["90"])
        return path
    except Exception:
        return None


def save_background(src_path):
    """Copia propia (máx. 1920 px, JPEG) de la imagen de fondo elegida; devuelve la ruta o None."""
    try:
        os.makedirs(BACKGROUNDS, exist_ok=True)
        pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(src_path, 1920, 1920, True)
        path = os.path.join(BACKGROUNDS, f"bg{time.time_ns()}.jpg")
        pb.savev(path, "jpeg", ["quality"], ["88"])
        return path
    except Exception:
        return None


def drop_background(path):
    if path and path.startswith(BACKGROUNDS):
        try:
            os.remove(path)
        except OSError:
            pass


def tag_file(path, title, artist, album="", cover=None):
    """Escribe título, artista, álbum y portada (JPEG, bytes) en las etiquetas ID3 del MP3."""
    try:
        tags = ID3(path)
    except ID3NoHeaderError:
        tags = ID3()
    for frame, cls, text in (("TIT2", TIT2, title), ("TPE1", TPE1, artist), ("TALB", TALB, album)):
        tags.delall(frame)
        if text:
            tags.add(cls(encoding=3, text=text))
    if cover:
        tags.delall("APIC")
        tags.add(APIC(encoding=3, mime="image/jpeg", type=3, desc="Cover", data=cover))
    tags.save(path, v2_version=3)


def blur(pb):
    """Efecto cristal barato: reducir mucho y reescalar con filtro."""
    small = pb.scale_simple(16, 16, GdkPixbuf.InterpType.HYPER)
    return small.scale_simple(256, 256, GdkPixbuf.InterpType.BILINEAR)


def square(pb):
    """Recorte cuadrado centrado (las miniaturas de vídeo son apaisadas)."""
    side = min(pb.get_width(), pb.get_height())
    return pb.new_subpixbuf((pb.get_width() - side) // 2, (pb.get_height() - side) // 2, side, side)


def backdrop(pb):
    """Fondo del modo concentración: desenfoque suave que conserva los colores de la portada."""
    img = square(pb).scale_simple(70, 70, GdkPixbuf.InterpType.HYPER)
    img.saturate_and_pixelate(img, 1.25, False)
    # duplicar paso a paso evita los cuadros que deja un único reescalado grande
    for size in (64, 128, 256, 512, 1024):
        img = img.scale_simple(size, size, GdkPixbuf.InterpType.BILINEAR)
    return img


def edge_colors(pb):
    """Dos colores vivos y distintos de la portada, como tuplas «r,g,b», para los bordes."""
    small = square(pb).scale_simple(32, 32, GdkPixbuf.InterpType.BILINEAR)
    data, step, row = small.get_pixels(), small.get_n_channels(), small.get_rowstride()
    hues = {}  # tono -> [peso, r, g, b]
    for y in range(32):
        for x in range(32):
            i = y * row + x * step
            r, g, b = data[i:i + 3]
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            w = s * s * v * v  # los grises y los negros casi no cuentan
            acc = hues.setdefault(int(h * 12) % 12, [0, 0, 0, 0])
            for k, val in enumerate((1, r, g, b)):
                acc[k] += w * val
    ranked = sorted((k for k in hues if hues[k][0] > 0), key=lambda k: -hues[k][0])
    if not ranked:
        return ("150,150,160", "90,90,100")  # portada en blanco y negro
    first = ranked[0]
    second = next((k for k in ranked[1:] if min((k - first) % 12, (first - k) % 12) > 1), first)
    return tuple(",".join(str(round(c / hues[k][0])) for c in hues[k][1:]) for k in (first, second))


def read_track(path):
    t = {"uri": Gio.File.new_for_path(path).get_uri(),
         "title": os.path.splitext(os.path.basename(path))[0],
         "artist": "Artista desconocido", "album": "", "duration": 0, "cover": None}
    try:
        f = mutagen.File(path, easy=True)
        if f is not None:
            t["title"] = (f.get("title") or [t["title"]])[0]
            t["artist"] = (f.get("artist") or [t["artist"]])[0]
            t["album"] = (f.get("album") or [""])[0]
            t["duration"] = f.info.length
        pics = ID3(path).getall("APIC")
        if pics:
            t["cover"] = save_cover(pics[0].data)
    except Exception:
        pass
    return t


def load():
    """Devuelve {"tracks": [...], "playlists": {nombre: [uri]}, "favorites": [uri],
    "downloads": {enlace de YouTube: uri del MP3 descargado},
    "recent": [pista, ...]}  (la más reciente primero)."""
    try:
        with open(LIB, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = {}
    if isinstance(data, list):  # formato antiguo: solo la lista de pistas
        data = {"tracks": data}
    data.setdefault("tracks", [])
    data.setdefault("playlists", {})
    data.setdefault("favorites", [])
    data.setdefault("downloads", {})
    data.setdefault("recent", [])
    data.setdefault("news_genres", [])  # ids de los géneros favoritos de Novedades
    data["playlists"].setdefault(DOWNLOADS_PLAYLIST, [])
    return data


def push_recent(lib, track):
    """Pone la pista la primera de «Recientes» (sin duplicados, máximo RECENT_MAX)."""
    rec = lib["recent"]
    rec[:] = [t for t in rec if t["uri"] != track["uri"]]
    rec.insert(0, dict(track))
    del rec[RECENT_MAX:]


def save(lib):
    with open(LIB, "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False)


def drop_cover(path, tracks):
    """Borra el fichero de portada solo si ya no lo usa ninguna pista."""
    if path and path.startswith(COVERS) and not any(t.get("cover") == path for t in tracks):
        try:
            os.remove(path)
        except OSError:
            pass

def apply_blur(pb, amount, max_size=1024):
    """amount: 0 (nítido) … 100 (muy desenfocado)."""
    if amount <= 0:
        return pb
    # A más amount, más pequeña la reducción intermedia (más borroso)
    side = max(10, round(220 - amount * 2.0))
    img = pb.scale_simple(side, side, GdkPixbuf.InterpType.HYPER)
    size = min(max_size, max(pb.get_width(), pb.get_height()))
    # Duplicado progresivo para evitar cuadros duros
    step = side
    while step * 2 < size:
        step *= 2
        img = img.scale_simple(step, step, GdkPixbuf.InterpType.BILINEAR)
    return img.scale_simple(size, size, GdkPixbuf.InterpType.BILINEAR)
