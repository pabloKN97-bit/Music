"""Letras sincronizadas de LRCLIB, guardadas en disco para no volver a pedirlas."""
import hashlib
import json
import os
import re
import urllib.parse
import urllib.request

API = "https://lrclib.net/api/"
DIR = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "glassplayer", "lyrics")


def clean(title, artist):
    """«Artista - Canción [Official Visualizer]» -> («Canción», «Artista»)."""
    artist = re.sub(r"\s*-\s*Topic$|VEVO$", "", artist or "").strip()
    title = re.sub(r"\[[^\]]*\]|\([^)]*(official|video|audio|lyric|visuali[sz]er|oficial|letra|feat|ft\.)[^)]*\)",
                   "", title or "", flags=re.I)
    title = title.split("|")[0]
    if " - " in title:
        artist, title = (p.strip() for p in title.split(" - ", 1))
    title = re.sub(r"\s(feat\.?|ft\.)\s.*$", "", title, flags=re.I)
    return title.strip(), artist


def parse(lrc):
    """LRC -> [(segundos, texto)] en orden."""
    out = []
    for line in (lrc or "").splitlines():
        stamps = re.findall(r"\[(\d+):(\d+(?:\.\d+)?)\]", line)
        text = re.sub(r"\[[^\]]*\]", "", line).strip()
        out += [(int(m) * 60 + float(s), text) for m, s in stamps]
    return sorted(out)


def words(lines):
    """Reparte cada línea en palabras [(inicio, palabra, nº de línea)].
    LRCLIB da el tiempo por línea: el de cada palabra se estima según su longitud,
    asegurando un espaciado mínimo suave para evitar ráfagas bruscas."""
    out = []
    min_step = 0.14  # separación mínima entre palabras para una transición fluida
    for n, (start, text) in enumerate(lines):
        parts = text.split()
        if not parts:
            out.append((start, "", n))  # pausa: se desvanece suavemente
            continue
        end = lines[n + 1][0] if n + 1 < len(lines) else start + 4.0
        available = max(0.3, (end - start) * 0.92)
        span = min(available, max(min_step * len(parts), 0.55 * len(parts) + 0.6))
        total = sum(len(w) + 2 for w in parts)
        t = start
        for w in parts:
            out.append((t, w, n))
            step = span * (len(w) + 2) / total
            t += max(min_step, step) if available >= min_step * len(parts) else step
    return out


def _get(path, **params):
    req = urllib.request.Request(API + path + "?" + urllib.parse.urlencode(params),
                                 headers={"User-Agent": "GlassPlayer"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def fetch(title, artist, duration):
    """Texto LRC de la canción, o None si no hay letra sincronizada."""
    title, artist = clean(title, artist)
    if not title:
        return None
    key = hashlib.sha1(f"{artist}|{title}|{int(duration or 0)}".lower().encode()).hexdigest()
    path = os.path.join(DIR, key + ".lrc")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    try:
        found = _get("search", track_name=title, artist_name=artist)
        found = [x for x in found if x.get("syncedLyrics")
                 and (not duration or abs((x.get("duration") or 0) - duration) <= 12)]
        if not found:
            return None
        best = min(found, key=lambda x: abs((x.get("duration") or 0) - (duration or 0)))
        os.makedirs(DIR, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(best["syncedLyrics"])
        return best["syncedLyrics"]
    except (OSError, ValueError):
        return None  # sin conexión o servicio caído
    