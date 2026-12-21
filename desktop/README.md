# GlassPlayer para Ubuntu

Reproductor (GTK4 + GStreamer) con estética Apple Music "glass": degradado gris, portada desenfocada de fondo, paneles translúcidos con brillo superior y acento coral `#ff5d8f`.
No obstante este es personalizable mediante los menús del reproductor.

## Índice
- [Resumen](#resumen)
- [Instalar y ejecutar](#instalar-y-ejecutar)
- [Uso](#uso)
- [Personalizar estilo](#personalizar-estilo)
- [Modo concentración](#modo-concentración)
- [Letras sincronizadas](#letras-sincronizadas)
- [Descargar canciones](#descargar-canciones)
- [Barra de tareas y barra superior](#barra-de-tareas-y-barra-superior)
- [Novedades](#novedades)
- [Reproducción sin cortes](#reproducción-sin-cortes)
- [YouTube](#youtube)
- [Panel multimedia del sistema y pantalla de bloqueo](#panel-multimedia-del-sistema-y-pantalla-de-bloqueo)
- [Arquitectura y estructura del proyecto](#arquitectura-y-estructura-del-proyecto)
- [Tecnologías y servicios externos](#tecnologías-y-servicios-externos)
- [Datos, ajustes y variables de entorno](#datos-ajustes-y-variables-de-entorno)
- [Versión para Windows](#versión-para-windows)
- [Versión para Android](#versión-para-android)
- [Solución de problemas](#solución-de-problemas)

## Resumen
GlassPlayer es un reproductor de música de escritorio que combina tu biblioteca de MP3 con canciones de YouTube, y que se integra con el sistema (dock, barra superior, panel multimedia y pantalla de bloqueo de GNOME) para obtener musica de calidad sin anuncios. Principales características:

- **0 anuncios** Es un software de uso libre creado para poder disfrutar de música en todo momento sin interrupción.
- **Biblioteca local** de MP3 con etiquetas ID3 y portadas, favoritos, listas propias y cola de reproducción.
- **YouTube** como fuente de canciones (búsqueda y reproducción con `yt-dlp`) y **descarga a MP3** etiquetados.
- **Novedades** por géneros musicales, a partir de las listas de tendencias de Deezer mediante su conexion gracias a una api-key.
- **Modo concentración**: pantalla completa con reloj, portada, controles basicos, efectos animados en la pantalla y **letra sincronizada** palabra a palabra.
- **Estilo personalizable**: paletas, colores a medida, fondo propio, desenfoque y transparencia.
- **Segundo plano**: la música sigue al cerrar la ventana y se controla desde la barra superior, el dock, el panel del sistema o las teclas multimedia.
- **Reproducción sin cortes**: las canciones de YouTube se descargan enteras a una caché temporal antes de sonar, y la siguiente se precarga. Tiene capacidad de 30 canciones predescargas que puede ser ampliado en el código, asi como la capacidad de descargar de forma permanente en el dispositivo las canciones que se quieran.
- **Multiplataforma**: se puede empaquetar para Windows y existe un prototipo para Android.

## Instalar y ejecutar
```bash
cd desktop && ./install.sh
glassplayer
```
El instalador también deja GlassPlayer **fijado en la barra de tareas** (dock). Clic derecho sobre su icono: Reproducir/Pausa, Siguiente, Anterior y Salir. Si cierras la ventana (la X) mientras suena, la música sigue en segundo plano y se controla desde la barra superior, el panel del sistema o la pantalla de bloqueo (la primera vez avisa con una notificación). Se vuelve a abrir desde el dock o desde el icono de la barra superior. **Para salir del todo** (y detener la música): botón **Salir** de la barra superior de la app, **Ctrl+Q**, o «Salir» en el icono. Con la música en pausa, la X sí cierra la app.

Sin instalar: instala las dependencias de `install.sh` con apt y ejecuta `python3 -m glassplayer` dentro de `desktop/`.

### Qué hace `install.sh`
1. Instala con apt las dependencias del sistema: PyGObject, GTK4, GStreamer (base, good, ugly, libav), `python3-mutagen`, `curl`, `nodejs`, `fonts-inter`, `ffmpeg`, `python3-venv`, GTK3 y AyatanaAppIndicator (este último para el icono de la barra superior).
2. Copia la aplicación y `convertidor.py` a `~/.local/share/glassplayer/app`.
3. Descarga el último `yt-dlp` en `~/.local/bin` (el paquete de apt suele estar desactualizado y YouTube cambia a menudo).
4. Crea un entorno virtual propio en `~/.local/share/glassplayer/venv` con `flask` y `yt-dlp` (no toca el Python del sistema).
5. Instala el icono, el lanzador `~/.local/bin/glassplayer` y el `.desktop` con sus acciones (Reproducir/Pausa, Siguiente, Anterior, Salir).
6. Fija la app en el dock de GNOME con `gsettings`.

## Uso
- **Canciones**: tus MP3 (botón **+** de la barra superior). **Favoritos**: pulsa el corazón de cualquier fila.
- **Listas**: escribe un nombre en "Nueva lista…" (barra lateral). Dentro de cada lista creada hay un botón **＋ Añadir canciones**: abre un selector con tu biblioteca (con filtro y casillas) para meter varias de golpe, y **Desde archivos MP3…** para añadir MP3 del equipo directamente a esa lista. Menú **⋯** de cada fila: añadir a una lista, quitar, eliminar.
- **Recientes**: las últimas 50 canciones reproducidas.
- **YouTube**: pincha el buscador superior (o pulsa **Ctrl+F**, o empieza a escribir) desde cualquier lista y la app pasa sola a la lista YouTube; escribe y pulsa Intro para ver los resultados. Se reproduce en streaming, sin guardar audio, y la miniatura del vídeo se usa como portada. Con **⋯ → Añadir a la biblioteca** (o con el corazón) se guarda el enlace.
- **Cola de canciones**: en **⋯** de cualquier canción: **Añadir a la cola** (al final) o **Reproducir a continuación** (la primera). Se ve en **Cola** (barra lateral o botón de lista junto al volumen, con el contador): *Sonando ahora*, *En cola* (se quitan con ✕ o «Vaciar cola») y *A continuación* (lo que queda de la lista que sonaba). Las canciones de la cola suenan primero y después la lista sigue por donde iba, aunque cambies de lista; pinchar una fila de la cola la reproduce al instante. Si no suena nada, «Añadir a la cola» empieza por esa canción.
- **Aleatorio**: botón de mezcla en la barra de reproducción y en el modo concentración.
- **Portada**: haz clic en la portada de la barra inferior para elegir una imagen. Las portadas se recortan en cuadrado (máx. 800 px) y se guardan como JPEG.

### Atajos de teclado
| Atajo | Acción |
|---|---|
| **Ctrl+F** | Ir al buscador (YouTube) |
| **Ctrl+Q** | Salir del todo (detiene la música) |
| **Escape** | Salir del modo concentración |
| Teclas multimedia | Reproducir/Pausa, Siguiente, Anterior (vía MPRIS) |

## Personalizar estilo
Botón **paleta** de la barra superior. Los cambios se ven al instante y se guardan en `settings.json`:
- **Paletas** predefinidas (Rosa cristal, Océano, Esmeralda, Ámbar y Lavanda) y 4 colores a medida (acento, fondo arriba, fondo abajo, texto).
- **Fondo**: elige una imagen de tu equipo (se copia y reduce a ≤1920 px); «Quitar imagen» vuelve a la portada desenfocada. El **desenfoque** del fondo propio se regula de 0 (nítido) a 100 (muy desenfocado).
- **Tipografía de la letra**: 25 fuentes incluidas en la app (ver [Letras sincronizadas](#letras-sincronizadas)).
- **Transparencia** (0–85 %): con 0 % la ventana se ve igual que siempre; al subirla se ve lo que hay detrás (otras ventanas, escritorio) a través del fondo y las capas. Nunca llega al 100 %: queda siempre un mínimo del 15 % de fondo, y se añade un tinte oscuro y un filo claro suaves para que el texto siga legible. El texto no se vuelve transparente. Necesita un escritorio con composición (GNOME y KDE lo traen de serie, también en Ubuntu).
- **Restablecer** devuelve el estilo original.

Los ajustes se validan al cargar: si un valor falta o es erróneo se usa el de fábrica, así que un `settings.json` dañado nunca impide arrancar. GTK no soporta `backdrop-filter`, por lo que el efecto cristal se consigue con la portada borrosa de fondo y capas translúcidas con brillo superior (inset). El CSS es una plantilla que se rellena con la paleta y la transparencia elegidas.

## Modo concentración
Pulsa el botón **Modo concentración** de la barra superior para mostrar una pantalla completa en la misma ventana, con la portada actual desenfocada de fondo, reloj, portada y controles (aleatorio, anterior, reproducir/pausa, siguiente y cola). Pulsa **Escape** para volver a la ventana normal. En este modo se usa el fondo de la portada; al salir vuelve el fondo personalizado, si configuraste uno. La música no se interrumpe al cambiar de modo.

### Efecto de manchas de luz (`bubble.py`)
Sobre el fondo desenfocado se dibuja una aura luminosa orgánica: varias manchas suaves ("orbs") que cruzan lentamente la pantalla, cambian de tamaño, "respiran" y revelan la portada nítida a su paso, detrás de la letra. Se dibuja con GSK/Graphene usando degradados radiales amplios de baja opacidad (caída suave `(1 − x²)³`, sin bordes marcados) y una máscara alfa sobre la textura de la portada. Si el sistema no dispone de Gsk/Graphene, la app funciona igual pero sin este efecto.

Cómo ajustar su aspecto (todo en `desktop/glassplayer/bubble.py`):

| Qué quieres | Dónde | Valor por defecto |
|---|---|---|
| Número de manchas | `on_tick`: `range(3)` | 3 |
| Tamaño | `Orb.__init__`: `self.r0 = short * random.uniform(0.28, 0.48)` | 0,28–0,48 |
| Duración de cada recorrido (velocidad) | `Orb.__init__`: `self.dur = random.uniform(10, 15)` | 10–15 s |
| Intensidad | `Orb.__init__`: `self.alpha_peak = (0.34, 0.24, 0.18)[idx % 3]` | 0,34 / 0,24 / 0,18 |
| Reparto inicial en el tiempo | `Orb.__init__`: `self.t0 = now - random.uniform(0, 8)` | 0–8 s |
| Suavidad de entrada y salida | `Orb.state`: `math.sin(math.pi * s) ** 0.65` | exponente 0,65 |

Para que el efecto esté presente casi todo el tiempo (varias manchas grandes a la vez) una combinación que funciona bien es: `range(5)`, `r0` entre 0,35 y 0,55, `dur` entre 8 y 12 s, `t0 = now - random.uniform(0, self.dur)`, `alpha_peak = (0.40, 0.30, 0.24)` y exponente de entrada/salida 0,35. Si la letra pierde contraste, reduce `alpha_peak` o el número de manchas. Tras editar, sal y vuelve a entrar en el modo concentración (o reinicia la app) para que se regeneren.

## Letras sincronizadas
En el modo concentración la letra aparece **palabra a palabra**, grande y con transición fluida al ritmo de la canción (`lyrics.py` y `lyrics_view.py`):
- Las letras se obtienen de **LRCLIB** (formato LRC) y se guardan en disco (`~/.local/share/glassplayer/lyrics`) para no pedirlas de nuevo.
- El título y el artista se limpian antes de buscar: se quitan etiquetas como «[Official Video]», «(Lyric Video)», «feat.», «- Topic» o «VEVO», y un título del estilo «Artista - Canción» se separa en sus dos partes.
- LRCLIB da el tiempo por línea, así que el de cada palabra se **estima según su longitud**, con un espaciado mínimo para evitar ráfagas bruscas. Las pausas se desvanecen suavemente.
- Se muestran la palabra actual y las tres anteriores, con tamaño, opacidad y desplazamiento decrecientes.
- **Tipografías**: 25 fuentes incluidas en `glassplayer/fonts/` (con sus licencias en `fonts/licencias/`), de modo que se ven igual en cualquier equipo sin instalar nada: Montserrat, Poppins, Raleway, Oswald, Comfortaa, Fredoka, Playfair Display, Lora, Cinzel, Abril Fatface, Bebas Neue, Anton, Archivo Black, Righteous, Bungee, Orbitron, Monoton, Press Start 2P, Special Elite, Permanent Marker, Caveat, Dancing Script, Pacifico, Lobster y Great Vibes. Cada una lleva una escala propia que encoge las muy anchas y agranda las muy pequeñas. Se elige en el panel de estilo.

**NO OBSTANTE** no se garantiza la sincronización perfecta de las letras o la correspondencia de la letra a la canción que esta sonando, es susceptible a fallos o fallos de sincronización entre audio y letra.


## Descargar canciones
Las canciones de YouTube tienen un botón **⬇** en su fila (y en la barra inferior si suena una); la cabecera tiene **Descargar** para toda la lista que estés viendo.
Todo ocurre en segundo plano y con tus permisos de usuario: la app toma el enlace de la canción, arranca `convertidor.py` (servidor local solo en `127.0.0.1`, en un puerto libre, dentro del entorno virtual `~/.local/share/glassplayer/venv`) y este genera el MP3 con yt-dlp + ffmpeg. El MP3 se guarda con título, artista y portada en **`~/Música/GlassPlayer/`** y se añade a la lista **DescargadasSinConexion** (se crea sola y no se puede borrar). Una canción ya descargada no se descarga dos veces.
- Calidad del MP3: 192 kbps por defecto (el convertidor admite 128, 192 y 320).
- `convertidor.py` solo acepta enlaces de YouTube (`youtube.com`, `m.youtube.com`, `music.youtube.com` y `youtu.be`) y limpia los nombres de archivo. Si lo ejecutas a mano (`python convertidor.py`) ofrece una pequeña página en `http://127.0.0.1:5000`.
- Si falla: `~/.local/share/glassplayer/venv/bin/pip install -U yt-dlp` y revisa `convertidor.log` en `~/.local/share/glassplayer/`.
- «Eliminar de la biblioteca» no borra el archivo MP3 del disco.

## Barra de tareas y barra superior
- **Icono fijado en el dock**: clic derecho → Reproducir/Pausa, Siguiente, Anterior, Salir.
- **Barra superior estilo Spotify** (junto al reloj): el **nombre de la canción** y, a su lado, tres botones de **un solo clic**: ⏮ Anterior · ⏯ Pausa/Reproducir (el icono cambia solo) · ⏭ Siguiente. No hace falta abrir ningún menú. El nombre también tiene menú (Abrir, Salir) y el clic central pausa/reanuda. Al pasar el ratón por un botón se ve la canción actual.
- **Título de la ventana** = «Canción — Artista» (como Spotify): se ve en el dock, en Actividades y en Alt+Tab.
- Lo lanza la app sola (`tray.py`, proceso aparte) y desaparece al cerrarla. Va en un proceso aparte porque AppIndicator usa GTK3 y la app usa GTK4, que no pueden convivir en el mismo proceso; se comunica con la app por MPRIS (D-Bus). En Ubuntu funciona de serie; en GNOME "puro" hace falta la extensión *AppIndicator and KStatusNotifierItem Support*. GNOME coloca cada icono nuevo a la izquierda del anterior; si en tu equipo el orden sale distinto, no afecta al funcionamiento. Para desactivar solo los botones: `GLASSPLAYER_NO_TRAY_BUTTONS=1 glassplayer`; todo el icono: `GLASSPLAYER_NO_TRAY=1 glassplayer`.
- El dock de GNOME no permite mostrar texto ni botones propios en el icono; por eso el título y los botones viven en la barra superior (y también en el menú del sistema y la pantalla de bloqueo, vía MPRIS).

## Novedades
En BIBLIOTECA → Novedades hay cajas de géneros musicales. Marca con la ★ los que te gusten (pasan arriba, a «Tus géneros»). Al abrir una caja salen las canciones en tendencia de ese género según Deezer (`api.deezer.com/chart/<género>/tracks`, público, sin API key); GlassPlayer las busca en YouTube y se van añadiendo a la lista según se encuentran (la lógica está en `news.py`). Se guardan de forma temporal en `news.json` (se refrescan cada 6 h y caducan a los 3 días); solo pasan a tu biblioteca si pulsas su corazón o las añades a una lista.

## Reproducción sin cortes
Al pulsar una canción de YouTube se descarga entera (se ve el porcentaje) y suena desde disco, así una conexión lenta no la corta a medias. Mientras suena se descarga ya la siguiente y se siguen cargando las novedades. Los audios son temporales (`~/.local/share/glassplayer/audio`, se conservan los últimos 40). Las descargas en segundo plano corren con la mínima prioridad de CPU (`nice -n 19`) para no afectar a la reproducción, y una descarga atascada se aborta a los 300 s. Si cambias de canción mientras otra se está descargando, esa descarga se cancela.

## YouTube
Usa `yt-dlp`. Si deja de funcionar: `yt-dlp -U`. Las versiones recientes pueden pedir un runtime de JavaScript (deno o nodejs; el instalador pone nodejs); consulta la documentación de yt-dlp si te lo indica. Úsalo con contenido que tengas derecho a reproducir (p. ej. tu propio canal).

## Panel multimedia del sistema y pantalla de bloqueo
La canción se publica por MPRIS: GNOME muestra **una sola tarjeta con la canción que suena** (título, artista, portada y botones Anterior / Pausa / Siguiente) en el menú del sistema y al bloquear, y responde a las teclas multimedia.
- Los botones Anterior/Siguiente están siempre disponibles mientras suena algo (con una sola canción en la lista la reinician); antes GNOME los ocultaba.
- La portada es la de la canción; si es de YouTube y aún no tiene portada guardada se usa su miniatura, y si no hay ninguna, el icono de la app.
- La pista tiene un identificador estable (ya no depende de su posición en la lista) y la app nunca publica la lista de canciones, solo la actual.
Esa pantalla la dibuja GNOME Shell, así que su aspecto lo decide el sistema.

## Arquitectura y estructura del proyecto
```
Music-deskop9/
├── desktop/                    Aplicación de escritorio (Python, GTK4)
│   ├── install.sh              Instalador para Ubuntu
│   ├── requirements.txt        flask + yt-dlp (para el entorno virtual)
│   ├── data/                   Icono de la app (SVG)
│   └── glassplayer/
│       ├── app.py              Interfaz, reproducción, cola, estilo y modo concentración
│       ├── bubble.py           Manchas de luz del modo concentración (GSK/Graphene)
│       ├── lyrics.py           Letras LRC desde LRCLIB, con caché en disco
│       ├── lyrics_view.py      Vista de la letra palabra a palabra
│       ├── typography.py       Carga de las 25 tipografías incluidas
│       ├── fonts/              Fuentes .ttf y sus licencias
│       ├── library.py          Etiquetas MP3, portadas, listas y favoritos
│       ├── library_apply_blur.py  Desenfoque progresivo de imágenes
│       ├── settings.py         Ajustes de estilo (paletas, validación, settings.json)
│       ├── style.py            Plantilla CSS de GTK4 (estilo cristal)
│       ├── youtube.py          Búsqueda y streaming con yt-dlp
│       ├── audiocache.py       Caché de audio para reproducir sin cortes
│       ├── downloader.py       Descargas a MP3 (lanza convertidor.py)
│       ├── news.py             Novedades por género (Deezer + YouTube)
│       ├── mpris.py            MPRIS2 por D-Bus (panel del sistema, teclas multimedia)
│       └── tray.py             Icono y botones en la barra superior (proceso aparte)
├── convertidor.py              Servidor Flask local: YouTube → MP3 (yt-dlp + ffmpeg)
├── app/                        Versión Android (Kotlin + Jetpack Compose)
├── build.py, patch_compat.py, windows_runtime.py, windows-build.yml   Versión Windows
├── .github/workflows/build-apk.yml                                   Compilación del APK
└── *.patch, deskopV2.bundle    Historial de cambios incrementales
```

### Decisiones de diseño
- **Sin bloqueos**: todo lo lento (red, descargas, miniaturas, búsquedas) se hace en hilos (`ThreadPoolExecutor`, `threading`) y no congela la interfaz.
- **Capas**: el modo concentración es un `Gtk.Overlay` que apila fondo, manchas de luz, sombra y contenido/letra.
- **Procesos separados**: la bandeja (GTK3) y el convertidor (Flask) corren como procesos hijo; la bandeja habla con la app por D-Bus.
- **Degradación elegante**: sin Gsk/Graphene no hay manchas de luz pero la app funciona; sin AppIndicator no hay icono superior; sin `yt-dlp` se desactiva YouTube.
- **Seguridad**: el convertidor escucha solo en `127.0.0.1`, valida que los enlaces sean de YouTube, sanea los nombres de archivo y la app no usa proxies para hablar con él.
- **Datos temporales vs. permanentes**: novedades, audios en caché y letras son temporales o regenerables; tu biblioteca y tus descargas solo cambian cuando tú lo decides.

## Tecnologías y servicios externos
| Área | Herramientas |
|---|---|
| Lenguajes | Python 3, Kotlin, Bash |
| Interfaz de escritorio | GTK4 con PyGObject, GSK y Graphene, CSS propio |
| Audio | GStreamer (escritorio), ExoPlayer/Media3 (Android) |
| Metadatos | `mutagen` (ID3) |
| Descarga y conversión | `yt-dlp`, `ffmpeg`, `Flask`, `nodejs` (runtime JS para yt-dlp) |
| Integración con el sistema | D-Bus (MPRIS2), StatusNotifier/AppIndicator, `gsettings`, `.desktop` |
| Servicios externos | Deezer (tendencias y portadas, sin clave), LRCLIB (letras), miniaturas de YouTube |
| Empaquetado y CI | MSYS2, PyInstaller, GitHub Actions, Gradle |

## Datos, ajustes y variables de entorno
Datos en `~/.local/share/glassplayer/`:

| Ruta | Contenido |
|---|---|
| `library.json` | Biblioteca, listas y favoritos |
| `covers/`, `backgrounds/` | Portadas y fondos propios |
| `lyrics/` | Letras guardadas |
| `audio/` | Caché temporal de audio (últimos 40) |
| `venv/` | Entorno virtual del convertidor |
| `convertidor.log` | Registro del convertidor |
| `app/` | Copia instalada de la aplicación |

Ajustes de estilo en `~/.config/glassplayer/settings.json`. Descargas en `~/Música/GlassPlayer/` (si no hay carpeta Música configurada, `~/Music/GlassPlayer/`).

| Variable | Efecto |
|---|---|
| `GLASSPLAYER_NO_TRAY=1` | Desactiva todo el icono de la barra superior |
| `GLASSPLAYER_NO_TRAY_BUTTONS=1` | Desactiva solo los botones de la barra superior |
| `CONVERTIDOR_PORT` | Puerto del convertidor (lo fija la app automáticamente) |

## Versión para Windows
No es una reescritura: se genera a partir del mismo código de escritorio.
1. `patch_compat.py` aplica cambios mínimos: desactiva MPRIS y la bandeja (son solo de Linux), arranca `windows_runtime` antes de importar GTK, usa el `yt-dlp.exe` empaquetado y descarga directamente con `yt-dlp -x --audio-format mp3`, sin el servidor Flask.
2. El flujo de GitHub Actions `windows-build.yml` monta **MSYS2 UCRT64** con GTK4, GStreamer, gdk-pixbuf y ffmpeg.
3. `build.py` empaqueta con **PyInstaller** y copia junto al `.exe` las DLL del runtime, los typelibs, los plugins de GStreamer, los loaders de imagen, los iconos y los esquemas de GLib, además de `ffmpeg.exe` y `yt-dlp.exe`.
4. `windows_runtime.py` fija `GI_TYPELIB_PATH`, `GST_PLUGIN_PATH` y `GDK_PIXBUF_MODULE_FILE` antes de importar GTK y genera la caché de loaders en `%LOCALAPPDATA%\glassplayer`.

El resultado es una carpeta portable (`dist-windows/GlassPlayer/`) que arranca sin instalar nada. Los scripts esperan estar en una carpeta `windows/` dentro del repositorio (`windows/patch_compat.py`, `windows/build.py`). Hasta ahora en Windows no hay integración con el panel multimedia del sistema.

## Versión para Android
Prototipo más sencillo, en `app/`:
- Interfaz con **Jetpack Compose** (Material 3) y audio con **Media3** (`ExoPlayer` + `MediaSessionService`), lo que da reproducción en segundo plano, notificación y controles en la pantalla de bloqueo.
- Lista de MP3 locales guardada en `SharedPreferences`; etiquetas leídas con `MediaMetadataRetriever`.
- Portadas desde la galería, desde la portada incrustada del MP3 o desde Deezer (la API pública solo ofrece portadas y previews de 30 s, no canciones completas).
- Widget de pantalla de inicio con fondo de cristal y botones anterior, play y siguiente.
- Requisitos: `minSdk 26`, Java 17, Kotlin 2.0.20, Gradle 8.9. Cada push a `main` ejecuta GitHub Actions: **Actions → Build APK → último run → Artifacts → GlassPlayer-debug-apk**. También se puede compilar con Android Studio (*Build > Build APK(s)*).



## Solución de problemas

La mayoria de los problemas pueden ser solucionados actualizando la app mediante el comando ./install.sh que actualiza el dispositivos y el repositorio con sus dependencias a su versión mas actual.

- **YouTube no reproduce o no busca**: actualiza `yt-dlp` (`yt-dlp -U`) y comprueba que `nodejs` está instalado.
- **La descarga a MP3 falla**: `~/.local/share/glassplayer/venv/bin/pip install -U yt-dlp` y revisa `convertidor.log`. Comprueba que `ffmpeg` está instalado.
- **No aparece el icono de la barra superior**: en GNOME puro instala la extensión *AppIndicator and KStatusNotifierItem Support*; comprueba también el paquete `gir1.2-ayatanaappindicator3-0.1`.
- **No se ven las manchas de luz del modo concentración**: falta Gsk/Graphene en el sistema; la app funciona igual sin ellas.
- **La transparencia no se nota**: necesita un escritorio con composición (GNOME y KDE la traen de serie).
- **Las letras no aparecen**: no todas las canciones tienen letra sincronizada en LRCLIB, y para YouTube depende de que el título se pueda interpretar como «Artista - Canción» o no lo detecte, una posible solucion es probar con la cancion oficial, no obstante no se garantiza que funcione.
