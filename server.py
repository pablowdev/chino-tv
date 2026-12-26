"""
Addon de Stremio para aprender mandarin: subtitulos 中文 / pinyin / espanol.

- Busca subtitulos en chino del video en OpenSubtitles (addon publico de Stremio).
- Los pasa a chino simplificado y genera el pinyin con tonos, agrupado por palabras
  y con un color por tono.
- Traduccion (espanol o, si se prefiere, ingles), de mejor a peor:
    1. subtitulos hechos por personas, alineados por tiempo con el chino;
    2. traduccion con inteligencia artificial en la propia PC (traductor.py), que tarda unos minutos;
    3. mientras tanto, una traduccion rapida (Argos Translate, tambien local, sin cuentas ni claves).
- Para cualquier pelicula o serie, aunque no sea china: un subtitulo que va a tiempo con lo que se oye (arreglo.py).
- Cuatro modos, cada uno es un addon aparte en Stremio (mismo servidor):
    /manifest.json          中文+Pinyin+Español
    /pinyin/manifest.json   中文+Pinyin
    /espanol/manifest.json  中文+Español
    /hanzi/manifest.json    中文 solo
- Por cada episodio que miras, agrega a Anki las palabras que todavia no estudiaste
  (lo hace anki_helper.py con el Python del propio Anki, solo con Anki cerrado).

Uso:  venv\\Scripts\\python.exe server.py [--public URL] [--sin-tareas]     (escucha en 127.0.0.1:7010)
Pagina con los enlaces de instalacion:  <URL>/instalar
"""
import collections
import contextlib
import functools
import gc
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests

import arreglo
import traductor
import web_app

HERE = os.path.dirname(os.path.abspath(__file__))
# En uso, todo vive junto a server.py. "equipo.cmd probar" los separa para probar otra copia sin tocar nada:
#   CHINOTV_DATOS     donde se escribe (cache, videos, anki, ajustes, registro)
#   CHINOTV_RECURSOS  de donde se leen los modelos (son varios GB: no se copian)
DATOS = os.environ.get("CHINOTV_DATOS") or HERE
RECURSOS = os.environ.get("CHINOTV_RECURSOS") or HERE
CACHE = os.path.join(DATOS, "cache")
DATA = os.path.join(HERE, "data")
ANKI_DIR = os.path.join(DATOS, "anki")
for _d in (CACHE, DATA, ANKI_DIR):
    os.makedirs(_d, exist_ok=True)

PORT = int(os.environ.get("PORT", "7010"))
PUBLIC_URL = os.environ.get("PUBLIC_URL", "").rstrip("/")
OS_ADDON = "https://opensubtitles-v3.strem.io"
CINEMETA = "https://v3-cinemeta.strem.io"
VERSION = "2.15.0"
DATA_VERSION = 3  # cambiarlo invalida la cache de subtitulos procesados
LANG = "zho"  # codigo ISO real: la tele lo muestra dentro del grupo "Chino / 中文"

ZH_CODES = {"zho", "chi", "zh", "zht", "zhs", "ze", "zh-cn", "zh-tw", "cmn"}
ES_CODES = {"spa", "spn", "spl", "ea", "es", "esp", "es-es", "es-mx", "es-419", "es-la"}
EN_CODES = {"eng", "en"}

MODES = {
    "completo": {
        "id": "org.local.triplesubs.zh",
        "name": "中文+Pinyin+Español",
        "description": "Chino, pinyin (con un color por tono) y español al mismo tiempo, para aprender mandarín.",
        "py": True, "es": True,
    },
    "pinyin": {
        "id": "org.local.triplesubs.zh.pinyin",
        "name": "中文+Pinyin",
        "description": "Chino y pinyin (con un color por tono), sin español.",
        "py": True, "es": False,
    },
    "espanol": {
        "id": "org.local.triplesubs.zh.espanol",
        "name": "中文+Español",
        "description": "Chino y español, sin pinyin.",
        "py": False, "es": True,
    },
    "hanzi": {
        "id": "org.local.triplesubs.zh.hanzi",
        "name": "中文 solo",
        "description": "Solo los caracteres chinos (simplificados).",
        "py": False, "es": False,
    },
}

DEFAULT_CONFIG = {
    "colores_tono": True,
    # idioma de la traduccion en la tele y en las tarjetas de Anki: "es" o "en"
    "idioma_traduccion": "es",
    # traducir con inteligencia artificial en esta PC (la primera vez baja el modelo; ver traductor.py)
    "traductor_ia": True,
    # idiomas que deja pasar el reemplazo filtrado de OpenSubtitles (/opensubs/manifest.json)
    "opensubtitles_idiomas": ["spa", "eng"],
    # playlist de YouTube (publica u oculta) cuyos videos se agregan solos a "YouTube 中文"
    "youtube_playlist": "",
    # carpeta de la PC donde dejar videos bajados por tu cuenta ("" = la de siempre, carpeta_por_defecto())
    "carpeta_videos": "",
    "anki": {
        "activo": True,
        "perfil": "User 1",
        "mazo": "Chino - Stremio",
        "palabras_por_episodio": 15,
        "hsk_max": 6,
    },
    # clave personal opcional para proteger el acceso remoto (sin Tailscale / Cloudflare Tunnel)
    "seguridad": {
        "activa": False,
        "pedir_en_local": False,
        "pedir_en_tailscale": False,
        "clave_hash": "",
        "clave_salt": "",
        "secreto_sesion": "",
        "token_stremio": "",
    },
    # preferencia de navegador para el descargador local (la usa descargador/servidor_movil.py)
    "descargador": {
        "cookie_mode": "Firefox (sesión del navegador)",
    },
}


def log(*args):
    line = " ".join(str(a) for a in (time.strftime("%Y-%m-%d %H:%M:%S"),) + args)
    try:
        print(line, flush=True)
    except UnicodeEncodeError:  # consola de Windows sin UTF-8
        print(line.encode("ascii", "replace").decode(), flush=True)


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def write_json(path, obj):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(path + ".tmp", path)


_cfg = {"mtime": -1.0, "val": None}


def cfg():
    """config.json (se crea con los valores por defecto; se relee si cambia)."""
    path = os.path.join(DATOS, "config.json")
    if not os.path.exists(path):
        write_json(path, DEFAULT_CONFIG)
    mtime = os.path.getmtime(path)
    if _cfg["val"] is None or mtime != _cfg["mtime"]:
        val = json.loads(json.dumps(DEFAULT_CONFIG))
        user = read_json(path)
        if isinstance(user, dict):
            for k, v in user.items():
                if isinstance(v, dict) and isinstance(val.get(k), dict):
                    val[k].update(v)
                else:
                    val[k] = v
        else:
            log("config.json no se pudo leer: uso los valores por defecto")
        if os.environ.get("ANKI_OFF"):
            val["anki"]["activo"] = False
        _cfg.update(mtime=mtime, val=val)
    return _cfg["val"]


def idioma():
    return "en" if cfg().get("idioma_traduccion") == "en" else "es"


def mode_name(key):
    return MODES[key]["name"].replace("Español", "English") if idioma() == "en" else MODES[key]["name"]


def srt_query(key):
    """Va en la direccion del subtitulo: si cambia, la tele lo pide de nuevo en vez de usar el que tenia guardado."""
    return f"v={VERSION}" + ("&t=en" if MODES[key]["es"] and idioma() == "en" else "")


def guardar_ajustes(cambios):
    import web_app  # ahi esta la forma segura de escribir config.json

    web_app.save_settings(DATOS, cambios)
    if cambios.get("traductor_ia") is False:
        ia.cerrar()
    _ia_wake.set()


_klocks = {}
_klocks_guard = threading.Lock()


def klock(key):
    with _klocks_guard:
        return _klocks.setdefault(key, threading.Lock())


# ---------------------------------------------------------------- traduccion, pinyin
ARGOS_DIR = os.path.join(os.path.expanduser("~"), ".local", "share", "argos-translate", "packages")


class Model:
    """Un modelo de Argos (ctranslate2 + sentencepiece) usado directamente,
    sin el paso de separacion de oraciones (cada subtitulo ya es una linea corta)."""

    def __init__(self, src, dst):
        import ctranslate2
        import sentencepiece

        for name in os.listdir(ARGOS_DIR):
            folder = os.path.join(ARGOS_DIR, name)
            meta = read_json(os.path.join(folder, "metadata.json")) or {}
            if (meta.get("from_code"), meta.get("to_code")) == (src, dst):
                break
        else:
            raise RuntimeError(f"falta el modelo {src}->{dst}")
        self.sp = sentencepiece.SentencePieceProcessor(model_file=os.path.join(folder, "sentencepiece.model"))
        threads = max(1, (os.cpu_count() or 2) - 1)
        self.folder = os.path.join(folder, "model")
        self.tr = ctranslate2.Translator(self.folder, device="cpu", inter_threads=1, intra_threads=threads)

    def translate(self, texts, beam=2):
        if not texts:
            return []
        toks = [self.sp.encode(t, out_type=str) for t in texts]
        with placa_libre() if len(toks) >= GPU_MIN_LINES else contextlib.nullcontext():
            res = gpu_translate(self.folder, toks) if len(toks) >= GPU_MIN_LINES else None
            if res is None:
                res = [r.hypotheses[0] for r in self.tr.translate_batch(toks, beam_size=beam, max_batch_size=32, replace_unknowns=True)]
        return [" ".join(self.sp.decode(r).replace("\u2581", " ").split()) for r in res]  # la marca de espacio queda en las palabras que no conoce

    def score(self, pairs):
        """Que tan creible es cada traduccion: [(texto, traduccion)] -> logaritmo de la probabilidad (0 es lo mas creible)."""
        if not pairs:
            return []
        src, dst = ([self.sp.encode(p[k], out_type=str) for p in pairs] for k in (0, 1))
        return [sum(r.log_probs) for r in self.tr.score_batch(src, dst, max_batch_size=32)]


GPU_MIN_LINES = 150  # con menos, el procesador termina antes
_gpu = {"no_hasta": 0.0}


def gpu_translate(folder, toks):
    """Una pelicula entera (2.200 lineas) tarda 87 s en el procesador y 1,4 s en la placa NVIDIA. Cloudflare corta a los 100 s,
    asi que por la direccion fija la diferencia importa. Va en un programa aparte: al terminar libera la placa, y si falla no
    arrastra al addon. Devuelve None si no se pudo, y entonces traduce el procesador."""
    if time.time() < _gpu["no_hasta"]:
        return None
    try:
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--traducir-en-placa", folder], input=json.dumps(toks).encode("ascii"),
                           capture_output=True, timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if p.returncode == 0:
            res = json.loads(p.stdout)
            if len(res) == len(toks):
                return res
        motivo = (p.stderr.decode("utf-8", "replace").strip().splitlines() or [f"codigo {p.returncode}"])[-1]
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        motivo = repr(e)
    _gpu["no_hasta"] = time.time() + 1800
    log("Traducción: no pude usar la placa de video, uso el procesador:", motivo[:200])
    return None


def gpu_translate_main(folder):
    """El programa aparte: lee las lineas por la entrada y las devuelve traducidas por la salida."""
    _cuda_dlls()
    import ctranslate2

    tr = ctranslate2.Translator(folder, device="cuda", compute_type="int8_float16")
    res = tr.translate_batch(json.loads(sys.stdin.buffer.read()), beam_size=2, max_batch_size=512, replace_unknowns=True)
    sys.stdout.buffer.write(json.dumps([r.hypotheses[0] for r in res]).encode("ascii"))
    sys.stdout.buffer.flush()


_tools = {}
_tools_lock = threading.Lock()


def tools():
    """Carga perezosa de jieba, el conversor tradicional->simplificado, pinyin y traductores."""
    with _tools_lock:
        if not _tools:
            import jieba
            import opencc
            from pypinyin import Style, pinyin

            jieba.setLogLevel(60)
            jieba.initialize()
            _tools["jieba"] = jieba
            _tools["t2s"] = opencc.OpenCC("t2s")
            _tools["py_mark"] = lambda w: [x[0] for x in pinyin(w, style=Style.TONE)]
            _tools["py_num"] = lambda w: [x[0] for x in pinyin(w, style=Style.TONE3, neutral_tone_with_five=True)]
            _tools["zh_en"] = Model("zh", "en")
            _tools["en_es"] = Model("en", "es")
        return _tools


HAN = re.compile(r"[㐀-鿿]")
HAN_WORD = re.compile(r"[㐀-鿿]+")
LATIN2 = re.compile(r"[A-Za-z]{2,}")
PUNCT = str.maketrans({
    "，": ",", "。": ".", "！": "!", "？": "?", "：": ":", "；": ";", "、": ",",
    "“": '"', "”": '"', "‘": "'", "’": "'", "（": "(", "）": ")", "《": '"', "》": '"',
    "【": "[", "】": "]", "～": "~", "　": " ",
})
OPENERS = set("“‘（《【「『([")
CLOSERS = re.compile(r"[,.!?:;…)\]\"'~”’）》】」』，。！？：；、]+")

# colores por tono (como Pleco): 1 rojo, 2 verde, 3 azul, 4 violeta, neutro gris
TV_COLORS = {"1": "#FF6B6B", "2": "#7CE07C", "3": "#6CB8FF", "4": "#D59BFF", "5": "#C8C8C8"}


def tone_of(num):
    return num[-1] if num and num[-1] in "12345" else ""


def syl_plain(mark, num):
    return mark


def syl_font(mark, num):
    t = tone_of(num)
    return f'<font color="{TV_COLORS[t]}">{mark}</font>' if t else mark


def syl_span(mark, num):
    t = tone_of(num)
    return f'<span class="t{t}">{mark}</span>' if t else mark


def pinyin_parts(text):
    """Separa en palabras (jieba) y devuelve [{'syl': [(marca, numero)]} | {'text', 'glue'}].
    glue: 'prev' = signo que va pegado a la palabra anterior, 'next' = pegado a la siguiente."""
    t = tools()
    parts = []
    for word in t["jieba"].cut(text):
        if HAN.search(word):
            parts.append({"syl": list(zip(t["py_mark"](word), t["py_num"](word)))})
            continue
        raw = word.strip()
        w = raw.translate(PUNCT).strip()
        if not w:
            continue
        if raw and all(ch in OPENERS for ch in raw):
            glue = "next"
        elif raw == '"' and sum(1 for p in parts if p.get("text") == '"') % 2 == 0:
            glue = "next"  # comilla recta de apertura
        else:
            glue = "prev" if CLOSERS.fullmatch(raw) else ""
        parts.append({"text": w, "glue": glue})
    return parts


def _apos(k, mark):
    # apostrofo antes de una silaba que empieza con a/o/e dentro de una palabra: jī'è, Xī'ān
    return "'" if k and mark[:1].lower() in "aāáǎàoōóǒòeēéěè" else ""


def render_pinyin(parts, fmt_syl):
    out, pending = [], ""
    for p in parts:
        if "syl" in p:
            out.append(pending + "".join(_apos(k, m) + fmt_syl(m, n) for k, (m, n) in enumerate(p["syl"])))
            pending = ""
        elif p["glue"] == "next":
            pending += p["text"]
        elif p["glue"] == "prev" and out:
            out[-1] += p["text"]
        else:
            out.append(pending + p["text"])
            pending = ""
    if pending:
        out.append(pending)
    return " ".join(out)


SPLIT_ZH = re.compile(r"(?<=[。！？!?；;…，,])\s*|\s+")
SPLIT_EN = re.compile(r"(?<=[.!?;…])\s+")


def mt_lines(lines, src, dst="es"):
    """La traduccion rapida, frase por frase (el modelo descarta la 2a oracion si recibe varias).
    src='zh': chino -> ingles (-> espanol);  src='en': ingles -> espanol."""
    t = tools()
    split = SPLIT_ZH if src == "zh" else SPLIT_EN
    pieces, owner = [], []
    for i, line in enumerate(lines):
        for p in split.split(line or ""):
            if p and p.strip():
                pieces.append(p.strip())
                owner.append(i)
    signs = [p.isupper() and len(p) > 3 for p in pieces]  # "GIRLS' DORMITORY": el modelo no entiende todo en mayusculas
    pieces = [p.capitalize() if s else p for p, s in zip(pieces, signs)]
    try:
        res = t["zh_en"].translate(pieces) if src == "zh" else pieces
        res = [x.upper() if s else x for x, s in zip(t["en_es"].translate(res) if dst == "es" else res, signs)]
    except Exception as e:  # nunca romper el subtitulo por la traduccion
        log("traduccion fallo:", repr(e))
        res = [""] * len(pieces)
    out = [[] for _ in lines]
    prev_owner, prev_piece = None, ""
    for i, s, p in zip(owner, res, pieces):
        if s:
            after_comma = dst == "es" and i == prev_owner and prev_piece[-1:] in "，,、" and out[i] and out[i][-1][-1:] not in ".!?…"
            if after_comma and s[:1].isupper():
                s = s[:1].lower() + s[1:]  # despues de una coma sigue en minuscula
            out[i].append(s)
        prev_owner, prev_piece = i, p
    return [" ".join(x) for x in out]


# ---------------------------------------------------------------- SRT
TIME = re.compile(r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})")
TAGS = re.compile(r"<[^>]+>|\{\\[^}]*\}")


def to_ms(h, m, s, f):
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(f.ljust(3, "0")[:3])


def fmt_time(ms):
    ms = max(0, int(round(ms)))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def parse_srt(raw):
    raw = raw.replace("\r\n", "\n").replace("\r", "\n").lstrip("﻿")
    cues = []
    for block in re.split(r"\n\s*\n", raw):
        lines = [l for l in block.split("\n") if l.strip()]
        times = [(i, m) for i, m in enumerate(map(TIME.search, lines)) if m]  # mas de uno si falta el renglon en blanco
        for (i, m), (end, _) in zip(times, times[1:] + [(len(lines), None)]):
            if end < len(lines) and end - 1 > i and lines[end - 1].strip().isdigit():
                end -= 1  # el numero de la linea siguiente
            text = [html.unescape(TAGS.sub("", x)).strip() for x in lines[i + 1:end]]
            text = [x for x in text if x]
            if text:
                g = m.groups()
                cues.append({"a": to_ms(*g[:4]), "b": to_ms(*g[4:]), "lines": text})
    cues.sort(key=lambda c: c["a"])
    return cues


def han_ratio(cues):
    return sum(1 for c in cues if any(HAN.search(l) for l in c["lines"])) / max(1, len(cues))


# ---------------------------------------------------------------- alineacion por tiempo
# Subtitulos de otra version del video pueden estar corridos o a otra velocidad (23.976 / 24 / 25 fps).
SCALES = (1.0, 1.001001, 1 / 1.001001, 25 / 23.976, 23.976 / 25, 25 / 24, 24 / 25)
MIN_SCORE = 0.5  # fraccion de lineas chinas que empiezan junto con una linea del otro idioma


def _start_match(zs, ts, tol=500.0):
    import numpy as np

    idx = np.searchsorted(ts, zs)
    left = np.abs(zs - ts[np.clip(idx - 1, 0, len(ts) - 1)])
    right = np.abs(ts[np.clip(idx, 0, len(ts) - 1)] - zs)
    return float(np.mean(np.minimum(left, right) <= tol))


def align(zh, tgt):
    """Busca escala y desfase tal que  t_chino = escala * t_otro + desfase.  Devuelve (puntaje, escala, desfase)."""
    import numpy as np

    zs = np.array([c["a"] for c in zh], float)
    ts = np.array([c["a"] for c in tgt], float)
    best = (0.0, 1.0, 0.0)
    if not len(zs) or not len(ts):
        return best
    for sc in SCALES:
        st = ts * sc
        d = (zs[:, None] - st[None, :]).ravel()
        d = d[np.abs(d) < 120000]
        if not d.size:
            continue
        hist, edges = np.histogram(d, bins=np.arange(-120000, 120001, 250))
        b0 = edges[int(hist.argmax())] + 125
        score, off = max((_start_match(zs, st + o), -abs(o - b0), o) for o in np.arange(b0 - 400, b0 + 401, 25))[0::2]
        # ajuste fino: mediana de la diferencia entre comienzos que coinciden
        sto = st + off
        idx = np.clip(np.searchsorted(sto, zs), 1, len(sto) - 1)
        near = np.where(np.abs(zs - sto[idx - 1]) < np.abs(zs - sto[idx]), sto[idx - 1], sto[idx])
        diff = zs - near
        diff = diff[np.abs(diff) <= 500]
        if diff.size:
            off += float(np.median(diff))
            score = _start_match(zs, st + off)
        if score > best[0]:
            best = (score, sc, float(off))
    return best


def assign(zh, tgt, sc=1.0, off=0.0):
    """Para cada linea china, el texto de las lineas del otro idioma que se superponen con ella
    (al menos la mitad de la mas corta de las dos)."""
    import numpy as np

    za = np.array([c["a"] for c in zh], float)
    zb = np.array([c["b"] for c in zh], float)
    ta = np.array([c["a"] for c in tgt], float) * sc + off
    tb = np.array([c["b"] for c in tgt], float) * sc + off
    texts = [" ".join(c["lines"]) for c in tgt]
    out = []
    for i in range(len(zh)):
        ov = np.minimum(zb[i], tb) - np.maximum(za[i], ta)
        shortest = np.minimum(zb[i] - za[i], tb - ta).clip(min=1)
        js = np.nonzero(ov >= 0.5 * shortest)[0]
        out.append(" ".join(texts[j] for j in js))
    return out


# ---------------------------------------------------------------- huecos
# En muchos subtitulos chinos hay momentos sin nada mientras los otros idiomas siguen: juntan dos frases en una linea, que
# se va antes de que digan la segunda, y no traen los carteles. El ingles dice en que momento va cada cosa.
GAPS_VERSION = 1  # cambiarlo vuelve a armar peliculas y series (cambiar DATA_VERSION obliga a transcribir de nuevo los videos)
GAP_MAX = 25000  # ms que puede haber entre la linea que junta dos frases y el momento en que se dice la segunda
GAP_GAIN = 7.5  # cuanto mas creible (en logaritmo) tiene que ser la linea separada que como estaba: las que juntan dos frases
# dieron de 9 a 29 y las otras no pasaron de 6 (medido con 7 peliculas y series)
CUT_ZH = re.compile(r"\s+|(?<=[。！？!?；;…，,])(?=[^\W\d])")
CUT_ES = re.compile(r"(?<=[.!?…])\s+")
WORDS = re.compile(r"\w")
NOISE = re.compile(r"\[[^\]]*\]|\([^)]*\)|[♪♫]")  # "[musica]", "(rie)": lo que agregan los subtitulos para sordos
FILLER = re.compile(r"(?:\W*\b(?:m+h*m*|h+m+|[aeou]+h*|u+[fgp]+h?|h+u*h+|h[aeu]+h*|a+y+|o+y+|u+y+|ts+k*|s+h+|p+s+t+|p+f+|(?:ja)+|(?:ha)+|(?:je)+|(?:he)+)\b)+\W*",
                    re.I)  # "Mmm", "Ah", "Ja, ja": solas no hacen falta
CREDITS = re.compile(r"字幕|翻译|翻譯|校对|校對|时间轴|時間軸|压制|壓制|微信|微博|公众号|仅供|請勿|www\.|\.(?:com|net|org|tv)\b|https?:|@"
                     r"|subtitl|subbed|\bsubs?\b|translat|\bsync|\btiming\b|encoded|ripped|subt[ií]tul|traducid|traducci[oó]n|sincroniz"
                     r"|correcci[oó]n (?:por|de)|coordinaci[oó]n|fansub|\bteam\b", re.I)


def cue_text(c):
    return " ".join(c["lines"])


def uncovered(cues, base, limit=0.15):
    """Las lineas que caen donde base no tiene (casi) nada, y que tampoco van con ninguna de sus lineas (ver assign)."""
    import numpy as np

    a = np.array([c["a"] for c in base], float)
    b = np.array([c["b"] for c in base], float)
    out = []
    for c in cues:
        size = max(1, c["b"] - c["a"])
        over = (np.minimum(b, c["b"]) - np.maximum(a, c["a"])).clip(min=0)
        if over.sum() < limit * size and not (over >= 0.5 * np.minimum(b - a, size).clip(min=1)).any():
            out.append(c)
    return out


def spoken(cues):
    """Solo lo que se dice o se lee: sin descripciones de sonidos ni creditos de los subtitulos."""
    out = []
    for c in cues:
        text = " ".join(NOISE.sub(" ", cue_text(c)).split())
        if LATIN2.search(text) and not CREDITS.search(text) and not FILLER.fullmatch(text):
            out.append({"a": c["a"], "b": c["b"], "lines": [text]})
    return out


def _room(cues, a, b):
    """El lugar libre para una linea nueva, sin pisar la de antes ni la de despues. None si no entra."""
    a = max([a] + [c["b"] for c in cues if c["a"] <= a])
    b = min([max(b, a + 1200)] + [c["a"] for c in cues if c["a"] > a])
    return (a, b) if b - a >= 400 else None


def unmerge(cues, ref, cut, score):
    """Separa las lineas que juntan dos frases y pone la segunda en el momento en que se dice.
    ref: el ingles, con los tiempos de este subtitulo.  Devuelve (lineas, separadas)."""
    import bisect

    cues, seen, done = sorted(cues, key=lambda c: c["a"]), set(), []
    for _ in range(10):  # una linea puede juntar mas de dos frases
        starts = [c["a"] for c in cues]
        jobs, busy = [], set()
        for e in uncovered(ref, cues):
            k = bisect.bisect_left(starts, e["a"]) - 1
            if k < 0 or k in busy or (starts[k], e["a"]) in seen or e["a"] - cues[k]["b"] > GAP_MAX:
                continue
            seen.add((starts[k], e["a"]))
            host, text = cues[k], cue_text(cues[k])
            cuts = [(text[:m.end()].strip().rstrip("，,"), text[m.end():].strip()) for m in cut.finditer(text)]
            cuts = [c for c in cuts if WORDS.search(c[0]) and WORDS.search(c[1])]
            if not cuts:
                continue
            busy.add(k)
            heard = [cue_text(r) for r in ref if r is not e and min(r["b"], host["b"]) - max(r["a"], host["a"])
                     >= 0.5 * min(r["b"] - r["a"], host["b"] - host["a"])]
            jobs.append({"k": k, "text": text, "cuts": cuts, "heard": " ".join(heard), "said": cue_text(e), "e": e})
        if not jobs:
            break
        new = []
        for job, gains in zip(jobs, score(jobs, cues)):
            best = max(gains)
            if best < GAP_GAIN:
                continue
            # sin ingles para la primera parte no se sabe bien donde cortar: llevarse lo menos posible
            n = gains.index(best) if job["heard"] else max(i for i, g in enumerate(gains) if g >= best - 4)
            host, e = cues[job["k"]], job["e"]
            short = {**host, "b": min(host["b"], e["a"]), "lines": [job["cuts"][n][0]]}
            room = _room([c for c in cues if c is not host] + [short], e["a"], e["b"])
            if room:
                cues[job["k"]] = short
                new.append({**host, "a": room[0], "b": room[1], "lines": [job["cuts"][n][1]]})
                done.append({"a": room[0], "gana": round(best, 1), "queda": job["cuts"][n][0], "pasa": job["cuts"][n][1], "en": job["said"]})
        cues = sorted(cues + new, key=lambda c: c["a"])
    return cues, done


def merged_zh(jobs, cues):
    """Cuanto mas creible es cada corte que la linea entera, segun el traductor chino -> ingles."""
    t = tools()
    pairs, plan = {}, []

    def ask(zh, en):
        return pairs.setdefault((t["t2s"].convert(zh), en), len(pairs))

    for j in jobs:
        others = [cue_text(cues[k]) for k in (j["k"] - 9, j["k"] - 6, j["k"] + 6, j["k"] + 9) if 0 <= k < len(cues)]
        by_chance = lambda en: [ask(zh, en) for zh in others]  # ese ingles, a partir de un chino que no tiene nada que ver
        if j["heard"]:
            plan.append((by_chance(j["said"]), ask(j["text"], j["heard"]), by_chance(j["heard"]),
                         [(ask(left, j["heard"]), ask(right, j["said"])) for left, right in j["cuts"]]))
        else:
            plan.append((by_chance(j["said"]), ask(j["text"], j["said"]), None, [(None, ask(right, j["said"])) for _left, right in j["cuts"]]))
    p = t["zh_en"].score(list(pairs))
    mean = lambda ks: sum(p[k] for k in ks) / len(ks)
    out = []
    for said, whole, heard, cuts in plan:
        if not said:
            out.append([float("-inf")] * len(cuts))
        elif heard:  # y ademas lo que se dice primero tiene que salir de la primera parte: si no, el ingles esta corrido
            out.append([p[left] + p[right] - p[whole] - mean(said) if p[left] - mean(heard) >= 3 else float("-inf") for left, right in cuts])
        else:  # sin ingles para la primera parte, puede ser que toda la linea sea eso, un poco corrida
            out.append([min(p[right] - mean(said), GAP_GAIN + p[right] - p[whole]) for _left, right in cuts])
    return out


def merged_es(jobs, cues):
    """Lo mismo con un subtitulo en espanol, segun el traductor ingles -> espanol."""
    pairs, plan = {}, []

    def ask(en, es):
        return pairs.setdefault((en, es), len(pairs))

    for j in jobs:
        plan.append((ask(j["heard"], j["text"]), [(ask(j["heard"], left), ask(j["said"], right)) for left, right in j["cuts"]]) if j["heard"] else None)
    p = tools()["en_es"].score(list(pairs))
    out = []
    for j, x in zip(jobs, plan):
        out.append([p[left] + p[right] - p[x[0]] for left, right in x[1]] if x else [float("-inf")] * len(j["cuts"]))
    return out


def add_missing(cues, other):
    """Suma lo que otro subtitulo chino trae donde este no tiene nada (carteles, frases salteadas).  Devuelve (lineas, sumadas)."""
    han = lambda x: set(HAN.findall(tools()["t2s"].convert(x)))
    cues, done = sorted(cues, key=lambda c: c["a"]), []
    for o in uncovered(other, cues):
        text = cue_text(o)
        mine = han(text)
        sign = re.fullmatch(r"[（(【\[「《].*[）)】\]」》]", text)
        near = [c for c in cues if c["b"] > o["a"] - 8000 and c["a"] < o["b"] + 8000]
        if not mine or CREDITS.search(text) or (not sign and any(len(mine & han(cue_text(c))) >= 0.6 * len(mine) for c in near)):
            continue  # la misma frase, dicha un poco antes o despues
        room = _room(cues, o["a"], o["b"])
        if room:
            done.append({"a": room[0], "b": room[1], "lines": o["lines"]})
            cues = sorted(cues + done[-1:], key=lambda c: c["a"])
    return cues, done


# ---------------------------------------------------------------- OpenSubtitles
_os_cache = {}


def os_list(kind, vid):
    """Todos los subtitulos de OpenSubtitles para el video (en memoria 1 h, para que el orden no cambie)."""
    key = (kind, vid)
    with klock(("os",) + key):
        hit = _os_cache.get(key)
        if hit and time.time() - hit[0] < 3600:
            return hit[1]
        url = f"{OS_ADDON}/subtitles/{kind}/{urllib.parse.quote(vid)}.json"
        subs = requests.get(url, timeout=20).json().get("subtitles", [])
        _os_cache[key] = (time.time(), subs)
        return subs


def is_forced(s):
    return "forced" in f"{s.get('subtitleFileName', '')} {s.get('releaseGroup', '')}".lower()


def zh_entries(kind, vid):
    return [s for s in os_list(kind, vid) if str(s.get("lang", "")).lower() in ZH_CODES and not is_forced(s)]


def candidates(kind, vid, codes, ref):
    """Subtitulos de otro idioma, primero los de la misma version del video que el chino."""
    subs = [s for s in os_list(kind, vid) if str(s.get("lang", "")).lower() in codes and not is_forced(s)]

    def rank(s):
        name = f"{s.get('subtitleFileName', '')}".lower()
        return (
            not (s.get("movieReleaseName") and s.get("movieReleaseName") == ref.get("movieReleaseName")),
            not (s.get("fpsMilli") and s.get("fpsMilli") == ref.get("fpsMilli")),
            "lat" not in name,  # preferir espanol latinoamericano
        )

    return sorted(subs, key=rank)


BROKEN = re.compile(r"[ÃÂ][\x80-\xbf]|â[€™\x80-\x99]")  # "MamÃ¡", "â™ª": un archivo que alguien paso dos veces a UTF-8


@functools.lru_cache(maxsize=16)  # el ingles se usa para el chino y para el espanol
def download(url):
    for espera in (1, 3, 8, 0):
        r = requests.get(url, timeout=30)
        if r.status_code != 429 or not espera:  # "demasiados pedidos seguidos"
            break
        time.sleep(espera)
    r.raise_for_status()
    text = r.content.decode("utf-8", "replace")
    if len(BROKEN.findall(text)) >= 5:
        text = "\n".join(_unbreak(l) for l in text.split("\n"))
    return text


def _unbreak(line):
    def byte(ch):
        try:
            return ch.encode("cp1252")
        except UnicodeError:
            return ch.encode("latin-1")

    try:
        return b"".join(map(byte, line)).decode("utf-8")
    except UnicodeError:
        return line


# ---------------------------------------------------------------- procesamiento
PINYIN_MARKS = re.compile(r"[āēīōūǖǎěǐǒǔǚàèìòùǜ]")  # el espanol nunca usa estas tildes


def stage1_cues(parsed):
    """Chino simplificado + pinyin (rapido)."""
    t = tools()
    cues = []
    for c in parsed:
        # las lineas de pinyin que traen algunos subtitulos se descartan (el pinyin lo generamos nosotros)
        lines = [l for l in c["lines"] if HAN.search(l) or not PINYIN_MARKS.search(l)] or c["lines"]
        zh_l = [l for l in lines if HAN.search(l) or not LATIN2.search(l)]
        en_l = [l for l in lines if not HAN.search(l) and LATIN2.search(l)]
        if any(HAN.search(l) for l in zh_l):
            zh = t["t2s"].convert(" ".join(zh_l))
            parts = pinyin_parts(zh)
            py, pyc, en = render_pinyin(parts, syl_plain), render_pinyin(parts, syl_font), " ".join(en_l)
        else:  # linea sin chino (creditos, musica...)
            zh, py, pyc, en = " ".join(c["lines"]), "", "", ""
        cues.append({"a": c["a"], "b": c["b"], "zh": zh, "py": py, "pyc": pyc, "en": en, "en_src": "en" if en else "", "es": "", "es_src": ""})
    return {"v": DATA_VERSION, "cues": cues}


def _aligned(cues, sources, label=None, chinese=False):
    """sources: [(nombre, funcion que devuelve las lineas ya parseadas)].  Devuelve (lineas con los tiempos del chino, info)
    del primero que alinea con el chino."""
    for name, load in sources:
        try:
            tgt = load()
        except Exception as e:
            log(f"  no pude bajar {label} {name}: {e!r}")
            continue
        if len(tgt) < 3 or (han_ratio(tgt) < 0.5 if chinese else han_ratio(tgt) > 0.2):
            continue
        score, sc, off = align(cues, tgt)
        if label:
            log(f"  {label} {name}: coincide {score:.0%} (escala {sc:.4f}, desfase {off / 1000:+.2f}s)")
        if score >= MIN_SCORE:
            info = {"archivo": name, "coincidencia": round(score, 3), "escala": sc, "desfase_ms": round(off)}
            return [{**c, "a": c["a"] * sc + off, "b": c["b"] * sc + off} for c in tgt], info
    return None, None


def _first_aligned(cues, sources, label):
    """Lo mismo, pero devuelve el texto que le toca a cada linea china."""
    tgt, info = _aligned(cues, sources, label)
    return (assign(cues, tgt), info) if tgt else (None, None)


def _os_sources(kind, vid, codes, ref, tries):
    return [(c.get("subtitleFileName") or c.get("id"), lambda c=c: parse_srt(download(c["url"])))
            for c in candidates(kind, vid, codes, ref)[:tries]]


def english_times(cues, kind, vid, ref):
    """El ingles con los tiempos del chino, para saber cuando se dice cada cosa.  [] si no hay."""
    return spoken(_aligned(cues, _os_sources(kind, vid, EN_CODES, ref, 2))[0] or [])


def fill_gaps(cues, kind, vid, i):
    """Completa los momentos en que este subtitulo chino no tiene nada.  Devuelve (lineas, cuantas separo y cuantas sumo)."""
    entries, info = zh_entries(kind, vid), {"separadas": 0, "sumadas": 0}
    try:
        both = sum(han_ratio([c]) and any(LATIN2.search(l) and not HAN.search(l) for l in c["lines"]) for c in cues)
        if both < 0.3 * len(cues):  # los que ya traen el ingles al lado van linea por linea
            cues, done = unmerge(cues, english_times(cues, kind, vid, entries[i]), CUT_ZH, merged_zh)
            info["separadas"] = len(done)
        others = [e for k, e in enumerate(entries) if k != i][:3]
        for e in others:
            other, _ = _aligned(cues, [(e.get("subtitleFileName") or e.get("id"), lambda: parse_srt(download(e["url"])))], chinese=True)
            if other:
                cues, done = add_missing(cues, other)
                info["sumadas"] += len(done)
    except Exception as e:  # sin esto se ve igual que antes
        log("huecos: no pude completarlos:", repr(e))
    return cues, info


def stage2(d, kind, vid, ref, lang="es"):
    """Agrega la traduccion a cada linea (subtitulos de OpenSubtitles)."""
    times, en = english_times(d["cues"], kind, vid, ref), lambda: _os_sources(kind, vid, EN_CODES, ref, 2)
    if lang == "en":
        fill_english(d, en, times)
    else:
        fill_spanish(d, _os_sources(kind, vid, ES_CODES, ref, 3), en, times)


def human_english(d, sources):
    """Anota el ingles hecho por personas, si hay: ayuda a traducir mejor y es lo que se muestra a quien lo prefiere al espanol.
    sources: funcion que devuelve los subtitulos en ingles (se piden solo si hacen falta)."""
    if "ingles" in d:
        return
    texts, inf = _first_aligned(d["cues"], sources(), "inglés")
    for c, txt in zip(d["cues"], texts or [""] * len(d["cues"])):
        c["en"] = c["en"] or txt
        c["en_src"] = "en" if c["en"] else ""
    d["ingles"] = inf or {}


def add_alone(d, alone, lang, src, texts):
    """Donde el chino no tiene nada y los otros idiomas si, al menos la traduccion.  alone: lineas de esos otros subtitulos."""
    n = len(d["cues"])
    for c, txt in zip(alone, texts):
        room = _room(d["cues"], c["a"], c["b"])
        if txt and room:
            new = {"a": room[0], "b": room[1], "zh": "", "py": "", "pyc": "", "en": "", "en_src": "", "es": "", "es_src": ""}
            if src == "en":
                new.update(en=cue_text(c), en_src="en")
            d["cues"] = sorted(d["cues"] + [{**new, lang: txt, lang + "_src": src}], key=lambda x: x["a"])
    return len(d["cues"]) - n


def fill_english(d, sources, times=None):
    """El ingles de cada linea, para quien lo prefiere al espanol: hecho por personas o, si no hay, traducido del chino."""
    human_english(d, sources)
    todo = [c for c in d["cues"] if not c["en"] and c["py"]]
    for c, txt in zip(todo, mt_lines([c["zh"] for c in todo], "zh", "en")):
        c["en"], c["en_src"] = txt, "zh"
    alone = uncovered(times or [], d["cues"])
    add_alone(d, alone, "en", "en", [cue_text(c) for c in alone])
    d["en_done"] = True


def fill_spanish(d, es_sources, en_sources, times=None):
    """es_sources: subtitulos en espanol hechos por personas; en_sources: ver human_english.  times (peliculas y series): ver
    english_times; con eso se separa lo que el espanol trae junto, y donde el chino no tiene nada queda al menos el espanol."""
    cues = d["cues"]
    n = len(cues)
    es, src = [""] * n, [""] * n
    info = {}
    # 1) espanol hecho por personas
    human, inf = _aligned(cues, es_sources, "español")
    if human:
        if times:
            human, _ = unmerge(human, times, CUT_ES, merged_es)
        info["espanol_humano"] = inf
        for i, txt in enumerate(assign(cues, human)):
            if txt:
                es[i], src[i] = txt, "es"
    # 2) ingles hecho por personas, traducido al espanol
    if any(not es[i] and cues[i]["py"] and not cues[i]["en"] for i in range(n)):
        human_english(d, en_sources)
        info["ingles_humano"] = d["ingles"]
    todo = [i for i in range(n) if not es[i] and cues[i]["en"] and (cues[i]["py"] or not cues[i]["zh"])]
    for i, txt in zip(todo, mt_lines([cues[i]["en"] for i in todo], "en")):
        if txt:
            es[i], src[i] = txt, "en"
    # 3) traduccion rapida desde el chino
    todo = [i for i in range(n) if not es[i] and cues[i]["py"]]
    for i, txt in zip(todo, mt_lines([cues[i]["zh"] for i in todo], "zh")):
        es[i], src[i] = txt, "zh"
    for c, e, s in zip(cues, es, src):
        c["es"], c["es_src"] = e, s
    info["lineas"] = {"espanol_humano": src.count("es"), "desde_ingles": src.count("en"), "desde_chino": src.count("zh")}
    if times is not None:
        alone = uncovered(spoken(human) if human else times, cues)
        texts = [cue_text(c) for c in alone]
        info["lineas"]["solo_espanol"] = add_alone(d, alone, "es", "es" if human else "en", texts if human else mt_lines(texts, "en"))
    d["es_info"] = info
    d["es_done"] = True


def data_path(src):
    if src.startswith("arreglo:"):
        return arreglos.texto(src[len("arreglo:"):])
    return os.path.join(CACHE, hashlib.sha1(src.encode()).hexdigest() + ".json")


def get_data(kind, vid, i, lang=None):
    """Subtitulo chino numero i del video, procesado (y guardado en cache).  lang: con la traduccion a ese idioma."""
    if kind == "arreglo":  # lo que arreglo.py le pidio traducir a la IA
        return read_json(arreglos.texto(vid))
    if vid.startswith(YT_PREFIX):
        return (yt_english if lang == "en" else yt_get_data)(vid[len(YT_PREFIX):])
    entries = zh_entries(kind, vid)
    if i >= len(entries):
        return None
    ref = entries[i]
    src = ref["url"]
    path = data_path(src)
    with klock(src):
        d = read_json(path)
        if not d or d.get("v") != DATA_VERSION or d.get("huecos_v") != GAPS_VERSION:
            t0 = time.time()
            cues, gaps = fill_gaps(parse_srt(download(src)), kind, vid, i)
            d = stage1_cues(cues)
            d.update(src=src, archivo=ref.get("subtitleFileName"), huecos_v=GAPS_VERSION, huecos=gaps)
            write_json(path, d)
            log(f"chino+pinyin listo: {vid} #{i} ({len(d['cues'])} lineas, {gaps}, {time.time() - t0:.0f}s)")
        if lang and not d.get(lang + "_done"):
            t0 = time.time()
            stage2(d, kind, vid, ref, lang)
            write_json(path, d)
            log(f"traducción rápida ({lang}) lista: {vid} #{i} ({time.time() - t0:.0f}s)")
    return d


def render(d, mode, lang="es", notice=""):
    colors = cfg().get("colores_tono", True)
    blocks = []
    free = min([c["a"] for c in d["cues"]] + [7000])  # el aviso va al principio, si todavia nadie habla
    if notice and free >= 3000:
        blocks.append(f"1\n{fmt_time(0)} --> {fmt_time(free - 200)}\n{notice}\n")
    for c in d["cues"]:
        lines = [c["zh"]] if c["zh"] else []
        if mode["py"] and c["py"]:
            lines.append(c["pyc"] if colors else f"<i>{c['py']}</i>")
        if mode["es"] and c.get(lang):
            lines.append(c[lang])
        if lines:  # donde el chino no tiene nada solo hay traduccion, y no va en los modos sin traduccion
            blocks.append(f"{len(blocks) + 1}\n{fmt_time(c['a'])} --> {fmt_time(c['b'])}\n" + "\n".join(lines) + "\n")
    return "\n".join(blocks)


_prewarmed = {}


TRAD_HINT = re.compile(r"cht|big5|繁|zh[-_]?tw|zh[-_]?hk|traditional", re.I)


def best_index(kind, vid):
    """Cual de los subtitulos chinos ofrecer (uno solo por modo, si no la tele muestra opciones repetidas
    con el mismo nombre): el primero de OpenSubtitles, prefiriendo los que ya vienen en simplificado."""
    if vid.startswith(YT_PREFIX):
        return 0 if vid[len(YT_PREFIX):] in yt_db() else None
    entries = zh_entries(kind, vid)
    if not entries:
        return None

    def rank(k):
        s = entries[k]
        trad = str(s.get("lang", "")).lower() == "zht" or bool(TRAD_HINT.search(s.get("subtitleFileName") or ""))
        return (trad, k)

    return min(range(len(entries)), key=rank)


def prepare(kind, vid, i, priority):
    """Deja lista la traduccion rapida y anota el subtitulo para que la IA la mejore."""
    d = get_data(kind, vid, i, idioma())
    if d and ia_falta(d, idioma()):
        ia_pedir(kind, vid, i, idioma(), priority)
    return d


def prewarm(kind, vid):
    """Prepara el subtitulo apenas se abre el video, y despues el del episodio siguiente."""
    if time.time() - _prewarmed.get((kind, vid), 0) < 600:
        return
    _prewarmed[(kind, vid)] = time.time()

    def run():
        try:
            prepare(kind, vid, best_index(kind, vid), 0)
            m = re.fullmatch(r"(tt\d+):(\d+):(\d+)", vid)
            if kind == "series" and m:
                nxt = f"{m[1]}:{m[2]}:{int(m[3]) + 1}"
                i = best_index(kind, nxt)
                if i is not None:
                    prepare(kind, nxt, i, 1)
        except Exception as e:
            log("preparacion fallo:", repr(e))

    threading.Thread(target=run, daemon=True).start()


# ---------------------------------------------------------------- traduccion con IA
# La version rapida esta en segundos y es la que se entrega primero: la tele espera 8 segundos y se rinde. Despues, de fondo, la IA
# (traductor.py) rehace lo que no tradujo una persona y lo guarda en el mismo lugar. docs/PROYECTO.md, "Traduccion con IA".
IA_VERSION = 2  # cambiarlo hace que la IA traduzca todo de nuevo
IA_SAVE_S = 20  # cada cuanto guarda lo que lleva hecho
IA_LINES_S = {"grande": 3.5, "chico": 1.5}  # renglones por segundo, hasta medirlo en esta PC
ia = traductor.Traductor(os.path.join(RECURSOS, "models", "traductor"), log)
_ia_lock = threading.Lock()
_ia_wake = threading.Event()
_ia_asked = {}  # peliculas y series abiertas: (kind, vid, i, idioma) -> (prioridad, cuando). Los videos propios se buscan solos
_ia_now = {"estado": "", "titulo": "", "falta": 0, "ritmo": 0.0}
_gpu_use = {"apuro": 0, "ia": False}
arreglos = arreglo.Arreglos(sys.modules[__name__])  # los subtitulos a tiempo de cualquier pelicula o serie


@contextlib.contextmanager
def placa_libre():
    """Para lo que no puede esperar (transcribir, la traduccion rapida): la IA suelta la placa de video y sigue cuando termina."""
    with _ia_lock:
        _gpu_use["apuro"] += 1
    try:
        ia.cerrar()
        while _gpu_use["ia"]:  # puede estar justo prendiendolo
            time.sleep(0.1)
            ia.cerrar()
        yield
    finally:
        with _ia_lock:
            _gpu_use["apuro"] -= 1


def ia_activa():
    return cfg().get("traductor_ia", True) is not False


def ia_falta(d, lang):
    """Que lineas le quedan a la IA: las que no tradujo una persona ni ella."""
    done = (d.get("ia") or {}).get(lang)
    if done == IA_VERSION:
        return []
    good = (lang,) if done else (lang, "ia")  # hecho con otra version: todo de nuevo
    return [k for k, c in enumerate(d["cues"]) if (c["py"] or (c["en"] and not c["zh"])) and c.get(lang + "_src") not in good]


def ia_pedir(kind, vid, i, lang, priority):
    """priority: 0 = lo que se esta por ver, 1 = el capitulo que sigue."""
    if ia_activa():
        with _ia_lock:
            _ia_asked[(kind, vid, i, lang)] = (min(priority, _ia_asked.get((kind, vid, i, lang), (9, 0))[0]), time.time())
        _ia_wake.set()


def ia_siguiente():
    """Lo proximo: lo que se esta por ver, el capitulo que sigue y, si no hay nada de eso y la PC esta enchufada, los videos propios
    desde el mas nuevo."""
    with _ia_lock:
        asked = sorted(_ia_asked, key=lambda x: (_ia_asked[x][0], -_ia_asked[x][1]))
    if asked:
        return asked[0]
    if traductor.con_bateria():
        return None
    vids = sorted((e for e in yt_db().values() if e.get("estado") == "listo" and not e.get("borrado")),
                  key=lambda e: e.get("agregado", ""), reverse=True)
    for lang in (idioma(), "es" if idioma() == "en" else "en"):
        for e in vids:
            d = read_json(yt_data_path(e["id"])) or {}
            asked = d.get(lang + "_done") or lang == idioma()  # el otro idioma, solo si alguna vez alguien lo miro
            if d.get("v") == DATA_VERSION and asked and (not d.get(lang + "_done") or "maquina" not in d or ia_falta(d, lang)):
                return "movie", YT_PREFIX + e["id"], 0, lang
    return None


def ia_nombres(texts):
    """Los nombres de persona que se repiten (apellido y nombre: tres caracteres), los mas usados primero."""
    import jieba.posseg

    tools()  # deja listo el diccionario de jieba
    n = collections.Counter(p.word for t in texts for p in jieba.posseg.cut(t) if p.flag.startswith("nr") and len(p.word) == 3)
    return [w for w, k in n.most_common() if k > 1 or w in traductor.CONFUNDE]


def ia_traducir(kind, vid, i, lang):
    """Rehace con la IA lo que no tradujo una persona y lo va guardando.  Devuelve False si lo dejo por la mitad."""
    job, own = (kind, vid, i, lang), vid.startswith(YT_PREFIX)
    d = get_data(kind, vid, i, lang)
    yt = yt_db().get(vid[len(YT_PREFIX):]) or {} if own else {}
    path, lock = (yt_data_path(yt["id"]), klock(("yt", yt["id"]))) if own else (data_path(d["src"]), klock(d["src"]))
    title = yt.get("titulo") if own else " ".join(video_title(kind, vid)).strip()
    while True:  # sin el candado: si la tele pide este subtitulo mientras tanto, no puede esperar
        stamp = os.stat(path).st_mtime_ns
        d = read_json(path)
        if own:
            human_english(d, lambda: side_sources(entry_subs(yt), "en"))
            unmask_machine(d)
        else:
            human_english(d, lambda: _os_sources(kind, vid, EN_CODES, zh_entries(kind, vid)[i], 2))
        with lock:
            if os.stat(path).st_mtime_ns == stamp:
                write_json(path, d)
                break
    cues, todo = d["cues"], ia_falta(d, lang)
    texts = [c["zh"] or c["en"] for c in cues]
    help_en = [c["en"] if lang != "en" and c["zh"] and c.get("en_src") == "en" else "" for c in cues]
    ready = {k: c[lang] for k, c in enumerate(cues) if c.get(lang) and c.get(lang + "_src") in (lang, "ia")}
    new, saved, cut, whole, t0, chosen = {}, [time.time()], [], False, time.time(), idioma()

    def save(end=False):
        now = read_json(path)
        if not now or [c["zh"] for c in now["cues"]] != [c["zh"] for c in cues]:
            raise RuntimeError("el subtitulo cambio mientras lo traducia")
        for k, txt in list(new.items()):
            now["cues"][k].update({lang: txt, lang + "_src": "ia"})
        if end:
            now["ia"] = {**(now.get("ia") or {}), lang: IA_VERSION}
        write_json(path, now)
        saved[0] = time.time()

    def done(k, txt):
        new[k] = txt
        _ia_now["falta"] = len(todo) - len(new)

    def go_on():
        if time.time() - saved[0] > IA_SAVE_S and lock.acquire(blocking=False):  # sin esperar: el que lo tiene puede querer la placa
            try:
                save()
            finally:
                lock.release()
        with _ia_lock:
            mine = _ia_asked.get(job, (5, 0))[0]
            urgent = _gpu_use["apuro"] or any(p[0] < mine for p in _ia_asked.values())
        if urgent or not ia_activa() or idioma() != chosen:  # si acaban de elegir el otro idioma, ese va primero
            cut.append(1)
        return not cut

    with _ia_lock:
        if _gpu_use["apuro"]:
            return False
        _gpu_use["ia"] = True
    _ia_now.update(titulo=title or vid, falta=len(todo))
    try:
        if todo:
            names = [] if any(help_en) else ia_nombres(texts)  # con subtitulos en ingles de una persona, los nombres salen de ahi
            ia.traducir(texts, lang, title or "", help_en, todo, ready, done, go_on, names)
        whole = not cut
    except traductor.Pausa:
        pass
    finally:
        _gpu_use["ia"] = False
        _ia_now.update(titulo="", falta=0)
        if new or whole:  # si fallo, queda lo que alcanzo a hacer y se sigue otro dia
            with lock:
                save(end=whole)
    if len(new) >= 45:
        _ia_now["ritmo"] = len(new) / (time.time() - t0)
    log(f"IA ({lang}): {title or vid}: {len(new)} de {len(todo)} lineas en {time.time() - t0:.0f}s" + ("" if whole else " (sigue despues)"))
    return whole


def ia_preparar():
    """True si se puede traducir ahora.  La primera vez baja el modelo solo, sin molestar: si la conexion es de uso medido o falta
    lugar en el disco no lo baja, y mientras se mira un video espera."""
    state = lambda x: _ia_now.update(estado=x)
    if not ia_activa():
        return state("apagada")
    if not ia.modelo:
        return state("basica")
    if ia.bajado():
        state("lista" if ia.listo() else "error")
        return ia.listo()
    if ia.falta_lugar():
        return state("lugar")
    if traductor.conexion_medida():
        return state("medida")
    if traductor.con_bateria():
        return state("bateria")
    state("bajando")
    if not ia.preparar(lambda: ia_activa() and not watching()):
        return state("espera")
    log(f"IA: {ia.modelo['nombre']} bajado")
    state("lista")
    return True


def ia_worker():
    fails = {}
    while True:
        job, pause = None, 600
        try:
            if ia_preparar():
                job = ia_siguiente()
                if job and not _gpu_use["apuro"]:
                    if ia_traducir(*job):
                        with _ia_lock:
                            _ia_asked.pop(job, None)
                    fails.pop(job, None)
                    continue
                pause = 1 if job else 600
            elif _ia_now["estado"] in ("espera", "bateria", "medida"):
                pause = 60
        except traductor.NoArranca as e:
            log("IA: el motor no arranca:", e)
            pause = 5
        except Exception as e:
            log("IA: no pude seguir:", repr(e))
            if job is None:  # la bajada: sin internet, por ejemplo
                _ia_now["estado"] = "espera"
            else:
                fails[job] = fails.get(job, 0) + 1
                if fails[job] >= 3:
                    ia_skip(job)
                pause = 20
        ia.cerrar()
        _ia_wake.wait(pause)
        _ia_wake.clear()


def ia_skip(job):
    """Algo de este subtitulo no anda: queda la traduccion rapida y se sigue con los demas."""
    kind, vid, i, lang = job
    with _ia_lock:
        _ia_asked.pop(job, None)
    if vid.startswith(YT_PREFIX):
        path = yt_data_path(vid[len(YT_PREFIX):])
        d = read_json(path)
        if d:
            d["ia"] = {**(d.get("ia") or {}), lang: IA_VERSION}
            write_json(path, d)


def ia_minutes(n):
    speed = _ia_now["ritmo"] or IA_LINES_S.get(ia._modelo, 2)
    return max(1, round(n / speed / 60 + 0.5))


def ia_notice(d, lang):
    """Lo que dice el subtitulo en los primeros segundos mientras la IA no termino.  "" si no hace falta."""
    n = len(ia_falta(d, lang))
    if n < 0.1 * len(d["cues"]) or not ia_activa() or not ia.listo():
        return ""
    m = ia_minutes(n)
    if lang == "en":
        return f"Zimu Subtitler: in about {f'{m} minutes' if m > 1 else 'a minute'} the translation will be better: go back a little or choose this subtitle again."
    return f"Zimu Subtitler: en {f'unos {m} minutos' if m > 1 else 'un minuto'} va a estar mejor traducido: retrocedé un poco o volvé a elegir este subtítulo."


def ia_estado():
    """Para mostrar en el Panel y en la web."""
    got, m, st = ia.bajada, ia.modelo or {}, _ia_now["estado"] if ia_activa() else "apagada"
    gb = lambda n: f"{n / 1024 ** 3:.1f}".replace(".", ",")
    size = gb(m.get("bytes", 0))
    if st == "bajando" and got:
        st_es, st_en = (f"Bajando el traductor: {gb(got['hecho'])} de {size} GB. Es una sola vez.",
                        f"Downloading the translator: {gb(got['hecho'])} of {size} GB. Just this once.")
    elif _ia_now["titulo"] and st != "apagada":
        n, name = ia_minutes(_ia_now["falta"]), re.sub(r"(.{40}).+", r"\1…", _ia_now["titulo"])
        st_es, st_en = f"Traduciendo «{name}»: faltan unos {n} min.", f"Translating “{name}”: about {n} min left."
    else:
        st_es, st_en = {
            "lista": ("Lista. Traduce en esta PC, gratis y sin mandar nada a internet.", "Ready. It translates on this PC, for free, and nothing is sent online."),
            "apagada": ("Apagada: se usa la traducción básica.", "Off: the basic translation is used."),
            "basica": ("Esta PC no tiene memoria suficiente: se usa la traducción básica.", "This PC doesn't have enough memory: the basic translation is used."),
            "lugar": (f"Falta lugar en el disco para bajar el traductor ({size} GB).", f"Not enough disk space to download the translator ({size} GB)."),
            "bateria": (f"Cuando la PC esté enchufada baja el traductor ({size} GB).", f"The translator ({size} GB) will download once the PC is plugged in."),
            "medida": (f"Espera una conexión sin límite de datos para bajar el traductor ({size} GB).", f"Waiting for an unmetered connection to download the translator ({size} GB)."),
            "error": ("No pudo arrancar en esta PC: se usa la traducción básica.", "It couldn't start on this PC: the basic translation is used."),
        }.get(st, (f"Va a bajar el traductor ({size} GB) en un rato.", f"The translator ({size} GB) will download shortly."))
    return {"activa": ia_activa(), "estado": st, "trabajando": bool(_ia_now["titulo"]), "texto": {"es": st_es, "en": st_en}}


def unmask_machine(d):
    """El descargador completa los .es.srt y .en.srt que YouTube no trae con la traduccion rapida, y no se distinguen de los hechos
    por una persona. Se reconocen traduciendo de nuevo unas pocas lineas: si sale lo mismo, los hizo el, y la IA los puede mejorar."""
    if "maquina" in d:
        return
    d["maquina"], plain, t = [], lambda x: re.sub(r"\W+", "", x).lower(), tools()
    for lang in ("es", "en"):
        some = [c for c in d["cues"] if c.get(lang + "_src") == lang and len(HAN.findall(c["zh"])) >= 4]
        some = some[::max(1, len(some) // 24)][:24]
        if len(some) < 3:
            continue
        en = t["zh_en"].translate([c["zh"] for c in some], beam=1)
        tries = [en] if lang == "en" else [t["en_es"].translate(en, beam=1), t["en_es"].translate([c["en"] or "-" for c in some], beam=1)]
        if any(sum(plain(a) == plain(c[lang]) for a, c in zip(x, some)) >= len(some) / 2 for x in tries):
            d["maquina"].append(lang)
    for lang in d["maquina"]:
        for c in d["cues"]:
            if c.get(lang + "_src") == lang:
                c[lang + "_src"] = "zh"


# ---------------------------------------------------------------- Anki
ANKI_PY = os.path.join(os.environ.get("LOCALAPPDATA", ""), "AnkiProgramFiles", ".venv", "Scripts", "python.exe")
PENDING = os.path.join(ANKI_DIR, "pendientes.json")
DONE = os.path.join(ANKI_DIR, "hechos.json")
_anki_lock = threading.Lock()
_anki_wake = threading.Event()
_hsk = {}


def anki_collection(conf):
    return os.environ.get("ANKI_COL") or os.path.join(os.environ.get("APPDATA", ""), "Anki2", conf["perfil"], "collection.anki2")


def hsk_table():
    """Palabra -> {nivel, q (frecuencia, menor = mas comun), formas} de la lista HSK (data/hsk_complete.min.json)."""
    if not _hsk:
        for e in read_json(os.path.join(DATA, "hsk_complete.min.json")) or []:
            levels = e.get("l", [])
            for prefix in ("t", "n", "o"):  # t: HSK 2025 (como el mazo de Anki), n: HSK 3.0, o: HSK 2.0
                nums = [int(x[1:]) for x in levels if x[:1] == prefix and x[1:].isdigit()]
                if nums:
                    break
            if nums:
                _hsk[e["s"]] = {"nivel": min(nums), "q": e.get("q", 10 ** 6), "f": e.get("f", [])}
    return _hsk


def _norm_num(s):
    return re.sub(r"\s+", "", s.lower().replace("u:", "v").replace("ü", "v"))


# acepciones cortas que la traduccion automatica suele errar
GLOSS_FIX = {
    "i": "yo", "me": "me, mí", "my": "mi", "mine": "mío", "you": "tú, usted", "you (plural)": "ustedes, vosotros",
    "your": "tu, su", "he": "él", "him": "él", "his": "su (de él)", "she": "ella", "her": "ella, su (de ella)",
    "it": "eso, ello", "we": "nosotros", "us": "nosotros", "our": "nuestro", "they": "ellos", "them": "ellos",
    "their": "su (de ellos)", "this": "esto, este", "that": "eso, ese", "these": "estos", "those": "esos",
    "o'clock": "en punto (hora)", "dot": "punto", "a little": "un poco", "of": "de", "and": "y", "or": "o",
    "but": "pero", "not": "no", "no": "no", "yes": "sí", "very": "muy", "also": "también", "too": "también; demasiado",
}
CLITIC = re.compile(r"^(\w+?(?:ar|er|ir|ír))(?:me|te|se|lo|la|le|nos|os|los|las|les)$")


def translate_glosses(glosses):
    """Acepciones en ingles (lista por palabra) -> espanol.  Los verbos ("to love") se traducen dentro de
    una frase ("I want to love." -> "Quiero amar."); el resto, todas las acepciones de la palabra juntas."""
    t = tools()
    res = [[GLOSS_FIX.get(g.lower()) for g in gs] for gs in glosses]
    verbs = [(wi, gi, g[3:]) for wi, gs in enumerate(glosses) for gi, g in enumerate(gs)
             if res[wi][gi] is None and g.lower().startswith("to ")]
    rest = []
    for wi, gs in enumerate(glosses):
        idx = [gi for gi, g in enumerate(gs) if res[wi][gi] is None and not g.lower().startswith("to ")]
        if idx:
            rest.append((wi, idx, "; ".join(gs[gi] for gi in idx)))
    try:
        vt = t["en_es"].translate([f"I want to {v}." for _, _, v in verbs])
        rt = t["en_es"].translate([s for _, _, s in rest])
    except Exception as e:
        log("traduccion de significados fallo:", repr(e))
        vt, rt = [""] * len(verbs), [""] * len(rest)
    for (wi, gi, _v), r in zip(verbs, vt):
        m = re.match(r"^\s*Quiero\s+(.+?)[.!]?\s*$", r)
        if m:
            ws = m.group(1).split()
            ws[0] = CLITIC.sub(r"\1", ws[0])
            res[wi][gi] = " ".join(ws)
    for (wi, idx, _s), r in zip(rest, rt):
        parts = [p.strip() for p in r.split(";")]
        if len(parts) == len(idx):
            for gi, p in zip(idx, parts):
                res[wi][gi] = p
        else:
            res[wi][idx[0]] = r.strip()
    out = []
    for gs, rs in zip(glosses, res):
        clean = []
        for g, r in zip(gs, rs):
            r = re.sub(r"^para\s+", "", (r or "").strip().rstrip(".")) if g.lower().startswith("to ") else (r or "").strip().rstrip(".")
            if r and r.lower() != g.lower() and r.lower() not in (c.lower() for c in clean):
                clean.append(r)
        out.append(clean)
    return out


def video_title(kind, vid):
    if kind == "arreglo":
        return arreglos.titulo(vid)
    imdb, _, rest = vid.partition(":")
    name = imdb
    try:
        meta = requests.get(f"{CINEMETA}/meta/{kind}/{imdb}.json", timeout=15).json().get("meta") or {}
        name = meta.get("name") or imdb
    except Exception:
        pass
    ep = ""
    m = re.fullmatch(r"(\d+):(\d+)", rest)
    if m:
        ep = f"T{int(m[1])}E{int(m[2])}"
    return name, ep


def anki_enqueue(kind, vid, i):
    if not cfg()["anki"]["activo"]:
        return
    with _anki_lock:
        pend = read_json(PENDING) or {}
        done = read_json(DONE) or {}
        if vid in pend or vid in done:
            return
        pend[vid] = {"kind": kind, "i": i, "visto": time.strftime("%Y-%m-%d %H:%M")}
        write_json(PENDING, pend)
    log(f"Anki: anoto {vid} para agregar sus palabras")
    _anki_wake.set()


def build_job(kind, vid, i, conf):
    """Palabras candidatas del episodio, ordenadas por utilidad (nivel HSK, frecuencia)."""
    lang = idioma()
    d = get_data(kind, vid, i, lang)
    if not d:
        return None
    t = tools()
    hsk = hsk_table()
    counts, where = {}, {}
    for ci, c in enumerate(d["cues"]):
        if not c["py"]:
            continue
        for w in t["jieba"].cut(c["zh"]):
            if HAN_WORD.fullmatch(w):
                counts[w] = counts.get(w, 0) + 1
                where.setdefault(w, []).append(ci)
    ranked = sorted(
        (hsk[w]["nivel"], hsk[w]["q"], -n, w)
        for w, n in counts.items()
        if w in hsk and hsk[w]["nivel"] <= conf["hsk_max"]
    )[: conf["palabras_por_episodio"] * 6]  # anki_helper descarta las que ya sabes
    if vid.startswith(YT_PREFIX):  # videos de YouTube: un mazo por canal
        e = yt_db().get(vid[len(YT_PREFIX):], {})
        name, ep = e.get("titulo") or vid, ""
        deck = "YouTube::" + (e.get("canal") or "YouTube").replace("::", ":")
    else:
        name, ep = video_title(kind, vid)
        deck = name.replace("::", ":")
    words, glosses = [], []
    for level, _q, _n, w in ranked:
        e = hsk[w]
        ours = _norm_num("".join(t["py_num"](w)))
        form = next((f for f in e["f"] if _norm_num(f.get("i", {}).get("n", "")) == ours), (e["f"] or [{}])[0])
        meanings = []  # cada elemento de la lista puede traer varias acepciones separadas por ";"
        for m in form.get("m", []):
            for g in m.split(";"):
                g = g.strip()
                if g and "variant of" not in g and not g.startswith("CL:") and g not in meanings:
                    meanings.append(g)
        meanings = meanings[:4]
        # la frase de ejemplo: preferir la traduccion humana y frases ni muy cortas ni muy largas (~12 caracteres)
        def ex_rank(k):
            c = d["cues"][k]
            n = sum(1 for ch in c["zh"] if HAN.match(ch))  # cantidad de caracteres chinos
            return (c.get(lang + "_src") != lang, not 5 <= n <= 25, abs(n - 12), k)

        ci = min(where[w], key=ex_rank)
        c = d["cues"][ci]
        ctx = html.escape(c["zh"]).replace(w, f"<b>{w}</b>", 1)
        es_ctx = html.escape(c[lang])
        if c.get(lang + "_src") != lang:
            es_ctx += f' <span class="mt">({"machine translation" if lang == "en" else "traducción automática"})</span>'
        mm, ss = divmod(c["a"] // 1000, 60)
        hh, mm = divmod(mm, 60)
        stamp = f"{hh}:{mm:02d}:{ss:02d}" if hh else f"{mm}:{ss:02d}"
        words.append({
            "Hanzi": w,
            "Pinyin": render_pinyin(pinyin_parts(w), syl_span),
            "en": "; ".join(meanings),
            "nivel": level,
            "Contexto": ctx,
            "ContextoPinyin": render_pinyin(pinyin_parts(c["zh"]), syl_span),
            "ContextoEs": es_ctx,
            "Fuente": html.escape(" · ".join(x for x in (name, ep, stamp) if x)),
        })
        glosses.append(meanings)
    # significados al espanol; el ingles original queda debajo, mas chico
    for wd, es_list in zip(words, translate_glosses(glosses) if lang == "es" else glosses):
        en = html.escape(wd.pop("en"))
        wd["Significado"] = html.escape("; ".join(es_list)) + (f'<div class="en">{en}</div>' if en and lang == "es" else "")
    slug = re.sub(r"[^0-9a-z]+", "_", deck.lower()).strip("_") or "video"
    return {
        "coleccion": anki_collection(conf),
        "respaldo": os.path.join(ANKI_DIR, "coleccion-antes-de-stremio.anki2"),
        "mazo": f"{conf['mazo']}::{deck}",
        "max": conf["palabras_por_episodio"],
        "etiquetas": ["stremio", f"stremio::{slug}"],
        "titulo": " ".join(x for x in (name, ep) if x),
        "palabras": words,
    }


def anki_open():
    """True si Anki esta abierto (en ese caso no se toca la coleccion)."""
    ps = ("Get-Process | Where-Object { $_.Path -like '*AnkiProgramFiles*' -or $_.Path -like '*\\Programs\\Anki\\*' }"
          " | Measure-Object | Select-Object -ExpandProperty Count")
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True,
                             timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()
        return out not in ("", "0")
    except Exception:
        return True  # ante la duda, no tocar


def run_helper(job):
    path = os.path.join(ANKI_DIR, "trabajo.json")
    write_json(path, job)
    p = subprocess.run([ANKI_PY, os.path.join(HERE, "anki_helper.py"), path], capture_output=True,
                       timeout=300, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    out = p.stdout.decode("utf-8", "replace").strip().splitlines()
    try:
        return json.loads(out[-1])
    except (IndexError, ValueError):
        err = p.stderr.decode("utf-8", "replace").strip().splitlines()
        return {"error": (err or ["sin salida"])[-1]}


def anki_waits(vid, it):
    """Si la IA todavia esta mejorando la traduccion, las tarjetas la esperan (a lo sumo 3 horas)."""
    try:
        old = time.time() - time.mktime(time.strptime(it["visto"], "%Y-%m-%d %H:%M")) > 3 * 3600
        return not old and ia_activa() and ia.listo() and bool(ia_falta(get_data(it["kind"], vid, it["i"], idioma()), idioma()))
    except (KeyError, TypeError, ValueError):
        return False


def anki_run():
    conf = cfg()["anki"]
    if not conf["activo"]:
        return
    if not os.path.exists(ANKI_PY):
        log("Anki: no encuentro el Python de Anki en", ANKI_PY)
        return
    with _anki_lock:
        pend = read_json(PENDING) or {}
    if not pend:
        return
    if anki_open():
        log(f"Anki: está abierto; agrego las palabras de {len(pend)} video(s) cuando lo cierres")
        return
    for vid, it in list(pend.items()):
        if anki_waits(vid, it):
            continue
        job = build_job(it["kind"], vid, it["i"], conf)
        res = run_helper(job) if job else {"agregadas": []}
        if res.get("error") == "bloqueada":
            log("Anki: la colección está en uso; reintento más tarde")
            return
        if "error" in res:
            it["fallos"] = it.get("fallos", 0) + 1
            log(f"Anki: error con {vid} (intento {it['fallos']}): {res['error']}")
            if it["fallos"] < 3:
                with _anki_lock:
                    p = read_json(PENDING) or {}
                    if vid in p:
                        p[vid]["fallos"] = it["fallos"]
                        write_json(PENDING, p)
                continue
        with _anki_lock:
            p = read_json(PENDING) or {}
            dn = read_json(DONE) or {}
            p.pop(vid, None)
            dn[vid] = {"visto": it.get("visto"), "titulo": (job or {}).get("titulo"), "agregadas": res.get("agregadas", []),
                       "error": res.get("error"), "fecha": time.strftime("%Y-%m-%d %H:%M")}
            write_json(PENDING, p)
            write_json(DONE, dn)
        log(f"Anki: {len(res.get('agregadas', []))} palabras nuevas de {(job or {}).get('titulo', vid)}: {' '.join(res.get('agregadas', []))}")


def anki_worker():
    while True:
        _anki_wake.wait(600)  # al anotar un episodio, o cada 10 min (por si Anki estaba abierto)
        _anki_wake.clear()
        try:
            anki_run()
        except Exception as e:
            log("Anki fallo:", repr(e))


# ---------------------------------------------------------------- OpenSubtitles filtrado
OPENSUBS = {
    "id": "org.local.opensubs.filtrado",
    "name": "Subtítulos ES+EN (OpenSubtitles)",
    "description": "Los subtítulos de OpenSubtitles, pero solo en español e inglés. Reemplaza al addon "
                   "OpenSubtitles v3 para no ver los demás idiomas (por ejemplo, el chino tradicional).",
}


def opensubs_langs():
    out = set()
    for code in cfg().get("opensubtitles_idiomas", ["spa", "eng"]):
        code = str(code).lower()
        if code in ES_CODES:
            out |= ES_CODES  # todas las variantes de espanol
        elif code in EN_CODES:
            out |= EN_CODES
        elif code == "zho":
            out |= ZH_CODES - {"zht"}  # chino, sin el tradicional
        else:
            out.add(code)
    return out


def opensubs_list(rest):
    """La respuesta de OpenSubtitles para esta ruta (con el hash del video, si Stremio lo manda), filtrada por idioma."""
    try:
        subs = requests.get(OS_ADDON + rest, timeout=20).json().get("subtitles", [])
    except Exception as e:
        log("OpenSubtitles filtrado fallo:", repr(e))
        subs = []
    langs = opensubs_langs()
    return [s for s in subs if str(s.get("lang", "")).lower() in langs]


# ---------------------------------------------------------------- YouTube
# Los videos aparecen en Stremio con ids "ttyt:<id>". Empiezan con "tt" a proposito: asi los cuatro addons de
# subtitulos ya instalados (que atienden ids "tt...") tambien les dan subtitulos, sin tener que reinstalarlos.
YT_PREFIX = "ttyt:"
YT_DIR = os.path.join(DATOS, "youtube")
YT_VIDEOS = os.path.join(YT_DIR, "videos")
YT_DB = os.path.join(YT_DIR, "videos.json")
os.makedirs(YT_VIDEOS, exist_ok=True)
YT_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
YT_URL_ID = re.compile(r"(?:v=|youtu\.be/|/shorts/|/live/|/embed/)([A-Za-z0-9_-]{11})")
YT_ZH_KEYS = ("zh-Hans", "zh-CN", "zh", "zh-SG", "zh-Hant", "zh-TW", "zh-HK")
YT_MAX_GB = 40  # si los videos bajados ocupan mas, se borran los mas viejos
YT_FORMAT = "bv*[vcodec^=avc1][height<=1080]+ba[ext=m4a]/b[ext=mp4][height<=1080]/bv*[height<=1080]+ba/b"
BILI_FORMAT = {"format": "bv*[vcodec^=avc1]+ba/bv*+ba/b", "format_sort": ["res:1080"]}  # "res" es el lado corto: sirve tambien para los parados
YT_STATES = {"en cola": "En cola", "descargando": "Bajando el video", "subtitulos": "Preparando subtítulos",
             "listo": "Listo", "error": "Error"}
YOUTUBE_ADDON = {
    "id": "org.local.youtube.chino",
    "name": "YouTube 中文",
    "description": "Videos de YouTube en chino para practicar. Se agregan desde el celular (o con una playlist) "
                   "y se ven con los subtítulos 中文+Pinyin+Español.",
}
_yt_lock = threading.Lock()
_yt_wake = threading.Event()
_whisper_lock = threading.Lock()
# frases que Whisper suele inventar en silencios o con musica (vienen de los subtitulos con que fue entrenado)
WHISPER_JUNK = re.compile(r"明镜|点点栏目|点赞|订阅|打赏|字幕(由|提供|制作|志愿|组)|志愿者|感谢观看|謝謝觀看|请不吝")


def yt_db():
    return read_json(YT_DB) or {}


def en_youtube(e):
    """Los de tu carpeta y los de Bilibili van en la misma lista, pero no estan en YouTube."""
    return not e.get("url") and not (e.get("local") and e.get("origen") == "carpeta")


def yt_url(e):
    """La pagina del video ("" si es un archivo tuyo)."""
    return e.get("url") or (f"https://www.youtube.com/watch?v={e['id']}" if en_youtube(e) else "")


def yt_update(vid, **fields):
    with _yt_lock:
        db = yt_db()
        if vid in db:
            db[vid].update(fields)
            write_json(YT_DB, db)


def yt_parse_ids(text):
    ids = []
    for m in YT_URL_ID.finditer(text or ""):
        if m.group(1) not in ids:
            ids.append(m.group(1))
    if not ids:
        ids = [w for w in (text or "").split() if YT_ID.match(w)]
    return ids


# ---- Bilibili. Sus videos van en la misma lista, con un id del mismo largo que los de YouTube: asi les sirven las direcciones
# de siempre, la app del celular y la tele. Su enlace queda en "url". Sin cuenta bajan hasta en 1080p, pero sin subtitulos.
BILI_VIDEO = re.compile(r"bilibili\.com/(?:video/|\S*?[?&]bvid=)(BV1[1-9A-HJ-NP-Za-km-z]{9})(?:\S*?[?&]p=(\d{1,4})\b)?")
BILI_CORTO = re.compile(r"https?://(?:b23\.tv|bili2233\.cn)/[A-Za-z0-9]+")


def bili_enlaces(text):
    """Los videos de Bilibili que haya en un texto (un enlace, o lo que manda la app al compartir), escritos siempre igual."""
    text = text or ""
    for corto in dict.fromkeys(BILI_CORTO.findall(text)):  # solo dicen a donde llevan
        try:
            text += " " + (requests.get(corto, allow_redirects=False, timeout=15).headers.get("Location") or "")
        except requests.RequestException as e:
            log("Bilibili: no pude abrir", corto, repr(e))
    return list(dict.fromkeys(f"https://www.bilibili.com/video/{m[1]}" + (f"?p={int(m[2])}" if int(m[2] or 1) > 1 else "")
                              for m in BILI_VIDEO.finditer(text)))


def bili_id(url):
    import base64

    return base64.urlsafe_b64encode(hashlib.sha1(url.encode("utf-8")).digest()).decode()[:11]


def agregar_enlaces(text, origen="web"):
    """Agrega los videos de YouTube y de Bilibili que haya en un texto. Devuelve (los ids que encontro, los que son nuevos)."""
    videos = {**{v: None for v in yt_parse_ids(text)}, **{bili_id(u): u for u in bili_enlaces(text)}}
    return list(videos), [v for v, url in videos.items() if yt_add(v, origen, url)]


def bili_tapa(vid, url):
    """Guarda la foto del video: Bilibili no la muestra dentro de otras paginas."""
    try:
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        ff = shutil.which("ffmpeg") or "ffmpeg"
        out = os.path.join(YT_THUMBS, f"{vid}.jpg")
        subprocess.run([ff, "-nostdin", "-v", "error", "-y", "-i", "-", "-frames:v", "1", "-vf", "scale=640:-2", out], input=r.content,
                       capture_output=True, timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return os.path.exists(out)
    except Exception as e:
        log("Bilibili: no pude guardar la foto de", vid, repr(e))
        return False


def yt_add(vid, origen="web", url=None):
    """Agrega un video a la lista. Los que borraste no vuelven por la playlist (si los pegas a mano, si)."""
    with _yt_lock:
        db = yt_db()
        old = db.get(vid)
        if old and old.get("estado") == "error" and origen != "playlist":  # pegarlo de nuevo = reintentar
            old.update(estado="en cola", error=None)
            write_json(YT_DB, db)
            _yt_wake.set()
            return True
        if old and (not old.get("borrado") or origen == "playlist"):
            return False
        db[vid] = {"id": vid, "titulo": f"Bilibili {url.split('/')[-1]}" if url else vid, "agregado": time.strftime("%Y-%m-%d %H:%M"),
                   "origen": origen, "estado": "en cola", **({"url": url} if url else {})}
        write_json(YT_DB, db)
    log(f"{'Bilibili' if url else 'YouTube'}: agrego {url or vid} ({origen})")
    _yt_wake.set()
    return True


def yt_delete(vid):
    # solo se borran archivos propios del addon: los videos de tu carpeta nunca se tocan
    own = ([os.path.join(YT_VIDEOS, f"{vid}.{ext}") for ext in ("mp4", "mkv", "webm")]
           + [yt_data_path(vid), os.path.join(YT_THUMBS, f"{vid}.jpg")])
    with _yt_lock:
        db = yt_db()
        if vid in db:
            # se recuerda el archivo para que la carpeta no lo vuelva a agregar
            db[vid] = {"id": vid, "titulo": db[vid].get("titulo"), "borrado": True, "archivo": db[vid].get("archivo"),
                       "copias": db[vid].get("copias") or []}
            write_json(YT_DB, db)
    for p in own:
        if p and os.path.exists(p):
            try:
                os.remove(p)
            except OSError as e:
                log("YouTube: no pude borrar", p, repr(e))


def ydl(extra=None):
    import yt_dlp

    opts = {"quiet": True, "no_warnings": True, "noprogress": True, "js_runtimes": {"node": {}}}
    ff = shutil.which("ffmpeg")
    if ff:
        opts["ffmpeg_location"] = os.path.dirname(ff)
    opts.update(extra or {})
    return yt_dlp.YoutubeDL(opts)


def yt_video_path(vid):
    e = yt_db().get(vid) or {}
    paths = [os.path.join(YT_VIDEOS, f"{vid}.{ext}") for ext in ("mp4", "mkv", "webm")]
    paths.insert(0 if e.get("local") else 3, e.get("archivo"))  # "archivo": el video de tu carpeta
    return next((p for p in paths if p and os.path.exists(p)), None)


# ---------------------------------------------------------------- videos de tu carpeta
# Los videos que haya en la carpeta (por defecto Videos\Zimu Subtitler) o en sus subcarpetas aparecen en "YouTube 中文"
# con los tres subtitulos. Es el punto de encuentro con el descargador (acuerdo en docs/PROYECTO.md):
#   Zimu Subtitler\<titulo>\<titulo>.mp4  +  <titulo>.zh-Hans.srt / .es.srt / .en.srt   (los .srt son opcionales)
# Si hay .srt en chino se usa; si no, se transcribe el audio. Si los .srt llegan o cambian despues, se rehace.
# Si el nombre coincide con un video de YouTube de la lista que no se pudo bajar, se usa ese archivo.
# Si es otra copia de uno que ya esta (mismo titulo y misma duracion), se usa la que se ve mejor, con los mismos subtitulos.
LOCAL_TYPES = {".mp4": "video/mp4", ".m4v": "video/mp4", ".mov": "video/quicktime", ".mkv": "video/x-matroska",
               ".webm": "video/webm"}
YT_THUMBS = os.path.join(YT_DIR, "miniaturas")
os.makedirs(YT_THUMBS, exist_ok=True)
_seen_files = {}
# descargas a medio hacer de yt-dlp: titulo.f137.mp4 (solo imagen), titulo.temp.mp4 (uniendo audio y video)
PARTIAL = re.compile(r"\.(?:f\d{2,4}(?:-\w+)?|temp|part)\.\w{3,4}$")
SUB_LANGS = {"zh": "zh", "zho": "zh", "chi": "zh", "cmn": "zh", "es": "es", "spa": "es", "en": "en", "eng": "en"}


def carpeta_por_defecto():
    """Quien ya tenia videos en Videos\\Chino TV, el nombre anterior de la app, los sigue teniendo ahi."""
    vieja, nueva = (os.path.join(os.path.expanduser("~"), "Videos", n) for n in ("Chino TV", "Zimu Subtitler"))
    return vieja if os.path.isdir(vieja) else nueva


def local_folder():
    return cfg().get("carpeta_videos") or carpeta_por_defecto()


def _norm_title(s):
    return re.sub(r"[^0-9a-z\u3400-\u9fff]+", "", (s or "").lower())


def local_match(stem, db):
    """Video de YouTube de la lista al que corresponde el archivo (por id en el nombre o por titulo parecido)."""
    import difflib

    for tok in re.findall(r"[A-Za-z0-9_-]{11}", stem):
        if tok in db and not db[tok].get("borrado"):
            return tok
    n = _norm_title(stem)
    best, score = None, 0.0
    for v, e in db.items():
        t = _norm_title(e.get("titulo"))
        if e.get("borrado") or e.get("local") or not t or not n:
            continue
        r = 0.95 if (n in t or t in n) and min(len(n), len(t)) >= 6 else difflib.SequenceMatcher(None, n, t).ratio()
        if r > score:
            best, score = v, r
    return best if score >= 0.8 else None


def local_id(path):
    import base64

    digest = hashlib.sha1(os.path.normcase(os.path.abspath(path)).encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest).decode()[:11]


QUALITY_TAG = r"(?<![a-z0-9])(?:\d{3,4}p\d*|[248]k|u?f?hd|\d+ ?fps|h\.?26[45]|avc|aac|vp0?9|av1)(?![a-z0-9])"
QUALITY_TAGS = re.compile(rf"[\[(（][^\])）]*{QUALITY_TAG}[^\])）]*[\])）]|{QUALITY_TAG}", re.I)  # "(1080p_30fps_H264)"


def local_twin(path, db):
    """El video de la lista del que este archivo es otra copia: el mismo titulo (o el codigo de YouTube en el nombre) y la
    misma duracion.  El titulo tiene que ser igual, no parecido: "Cap 1" y "Cap 2" de una serie pueden durar lo mismo."""
    stem = lambda p: os.path.splitext(os.path.basename(p or ""))[0]
    title = lambda s: _norm_title(QUALITY_TAGS.sub(" ", (s or "").replace("_", " ")))
    cut = lambda a, b: min(len(a), len(b)) >= 40 and (a.startswith(b) or b.startswith(a))  # un nombre largo cortado
    name, dur = title(stem(path)), None
    for vid, e in db.items():
        if e.get("borrado") or e.get("estado") != "listo" or not yt_video_path(vid):
            continue
        titles = [t for t in (title(e.get("titulo")), title(stem(e.get("archivo")))) if t]
        if vid in stem(path) or (name and any(name == t or cut(name, t) for t in titles)):
            dur = probe_duration(path) if dur is None else dur
            if dur and abs(dur - int(e.get("duracion") or 0)) <= 2:
                return vid
    return None


def local_copy(vid, path):
    """Otra copia de un video que ya esta en la lista: queda la que se ve mejor, con los subtitulos que ya tenia."""
    with _yt_lock:
        db = yt_db()
        e, old = db[vid], yt_video_path(vid)
        new_q, old_q = probe_quality(path), probe_quality(old)
        spare = [p for p in e.get("copias") or [] if p != path]
        if new_q > old_q:
            if os.path.dirname(old) != YT_VIDEOS:
                spare.append(old)
            e.update(local=True, archivo=path, tamano=os.path.getsize(path), calidad=new_q, subs_archivo=sidecar_signature(path))
        else:
            spare.append(path)
        e["copias"] = spare
        write_json(YT_DB, db)
    log(f"Carpeta: otra copia de {e.get('titulo')} en {new_q}p, " + (f"la uso en lugar de la de {old_q}p" if new_q > old_q else f"sigo con la de {old_q}p"))


def local_replaced(vid, e, path):
    """Bajaron el video de nuevo en el mismo lugar: si dura lo mismo (otra calidad), los subtitulos siguen sirviendo."""
    if abs(probe_duration(path) - int(e.get("duracion") or 0)) <= 2:
        q = probe_quality(path)
        log(f"Carpeta: {e.get('titulo')} ahora esta en {q}p")
        yt_update(vid, tamano=os.path.getsize(path), calidad=q)
    else:
        log(f"Carpeta: cambio el video de {e.get('titulo')}, rehago los subtítulos")
        local_redo(vid)
    _yt_wake.set()


def local_redo(vid):
    try:
        os.remove(yt_data_path(vid))
    except FileNotFoundError:
        pass
    yt_update(vid, estado="en cola")
    _yt_wake.set()


def entry_subs(e):
    """Los .srt del video: los del archivo que se usa o, si no tiene en chino, los de otra copia."""
    found = [sidecar_subs(p) for p in (e.get("archivo"), *(e.get("copias") or [])) if p]
    return next((s for s in found if s.get("zh")), found[0] if found else {})


def local_add(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    twin = local_twin(path, yt_db())
    if twin:
        return local_copy(twin, path)
    with _yt_lock:
        db = yt_db()
        vid = local_match(stem, db)
        if vid and db[vid].get("estado") == "listo" and not db[vid].get("local"):
            log(f"Carpeta: {stem} ya estaba bajado como {vid}, lo ignoro")
            db.setdefault(local_id(path), {"id": local_id(path), "titulo": stem, "borrado": True, "archivo": path})
        elif vid:
            db[vid].update(local=True, archivo=path, estado="en cola", error=None)
            log(f"Carpeta: {stem} es el video de YouTube {vid}")
        else:
            vid = local_id(path)
            db[vid] = {"id": vid, "titulo": stem, "canal": "Video de tu carpeta", "agregado": time.strftime("%Y-%m-%d %H:%M"),
                       "origen": "carpeta", "estado": "en cola", "local": True, "archivo": path}
            log(f"Carpeta: agrego {stem} ({vid})")
        write_json(YT_DB, db)
    _yt_wake.set()


def folder_videos(folder):
    """Videos de la carpeta y de sus subcarpetas (dos niveles). No mira las que empiezan con "_" o "." (ahi se
    puede bajar tranquilo y mover la carpeta terminada) ni las descargas a medio hacer."""
    out = []
    for root, dirs, files in os.walk(folder):
        level = 0 if root == folder else os.path.relpath(root, folder).count(os.sep) + 1
        dirs[:] = [] if level >= 2 else sorted(d for d in dirs if d[0] not in "_.")
        out += [os.path.join(root, f) for f in sorted(files)
                if os.path.splitext(f)[1].lower() in LOCAL_TYPES and not PARTIAL.search(f)]
    return out


def sidecar_subs(path):
    """Los .srt que estan al lado del video, por idioma y en orden de preferencia:
    {"zh": [(etiqueta, archivo)], "es": [...], "en": [...]}   (titulo.zh-Hans.srt, titulo.es.srt...)"""
    folder, stem = os.path.dirname(path), os.path.splitext(os.path.basename(path))[0]
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return {}
    out = {"zh": [], "es": [], "en": []}
    for name in names:
        if name.lower().startswith(stem.lower() + ".") and name.lower().endswith(".srt"):
            tag = name[len(stem) + 1:-4]
            lang = SUB_LANGS.get(tag.split("-")[0].lower())
            if lang:
                out[lang].append((tag, os.path.join(folder, name)))
    rank = {k.lower(): i for i, k in enumerate(YT_ZH_KEYS)}
    out["zh"].sort(key=lambda x: rank.get(x[0].lower(), 99))
    return out


def sidecar_signature(path):
    """Cambia cuando aparece, cambia o se borra un .srt del video."""
    sig = []
    for subs in sidecar_subs(path).values():
        for _tag, p in subs:
            try:
                sig.append([os.path.basename(p), os.path.getsize(p), int(os.path.getmtime(p))])
            except OSError:
                pass
    return sorted(sig)


def read_srt_file(path):
    with open(path, "rb") as f:
        raw = f.read()
    for enc in ("utf-8-sig", "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "gb18030", "cp1252"):
        try:
            return parse_srt(raw.decode(enc))
        except UnicodeDecodeError:
            continue
    return []


def usable_zh(cues):
    """Sirve como chino: tiene chino de verdad y no es el automatico de YouTube (repite cada linea al avanzar)."""
    if len(cues) < 3 or han_ratio(cues) < 0.5:
        return False
    texts = [" ".join(c["lines"]) for c in cues]
    return sum(1 for a, b in zip(texts, texts[1:]) if len(b) > 1 and (b.startswith(a) or a.endswith(b))) < 0.3 * len(cues)


def local_relocate(path):
    """Si el archivo es uno de la lista que cambio de lugar, lo sigue (conserva el video y sus subtitulos)."""
    name, size = os.path.normcase(os.path.basename(path)), os.path.getsize(path)
    with _yt_lock:
        db = yt_db()
        for vid, e in db.items():
            old = e.get("archivo")
            if not old or os.path.exists(old) or (os.path.normcase(os.path.basename(old)) != name and e.get("tamano") != size):
                continue
            e["archivo"] = path
            if e.get("estado") == "error":
                e.update(estado="en cola", error=None)
            write_json(YT_DB, db)
            log(f"Carpeta: {vid} ahora esta en {path}")
            _yt_wake.set()
            return True
    return False


def scan_local_folder():
    folder = local_folder()
    os.makedirs(folder, exist_ok=True)
    for vid, e in yt_db().items():  # sacado de la lista y sin archivo: si lo volves a bajar, tiene que aparecer
        spare = [p for p in e.get("copias") or [] if os.path.exists(p)]
        if e.get("borrado") and e.get("archivo") and not os.path.exists(e["archivo"]):
            yt_update(vid, archivo=None, copias=spare)
        elif e.get("local") and spare and not os.path.exists(e.get("archivo") or ""):  # borraste la que se usaba: queda otra
            yt_update(vid, archivo=spare[0], copias=spare[1:], tamano=os.path.getsize(spare[0]), calidad=probe_quality(spare[0]),
                      subs_archivo=sidecar_signature(spare[0]))
    known = {os.path.normcase(e["archivo"]): (v, e) for v, e in yt_db().items() if e.get("archivo")}
    spares = {os.path.normcase(p) for e in yt_db().values() for p in e.get("copias") or []}
    for path in folder_videos(folder):
        vid, e = known.get(os.path.normcase(path), (None, None))
        try:
            st = os.stat(path)
            subs = sidecar_signature(path)
        except OSError:  # lo movieron o lo borraron recien
            continue
        now = [st.st_size, st.st_mtime, subs]
        prev, _seen_files[path] = _seen_files.get(path), now
        # se espera a que el video y sus .srt dejen de cambiar (que terminen de bajarse o copiarse)
        newest = max([st.st_mtime] + [s[2] for s in subs])
        if prev != now or time.time() - newest <= 20 or not st.st_size:
            continue
        if not e:
            if os.path.normcase(path) not in spares:
                local_relocate(path) or local_add(path)
        elif e.get("estado") in ("listo", "error") and e.get("local") and e.get("subs_archivo", []) != subs:
            log(f"Carpeta: cambiaron los .srt de {e.get('titulo')}, rehago los subtítulos")
            local_redo(vid)
        elif e.get("estado") == "listo" and e.get("local") and e.get("tamano") not in (None, st.st_size):
            local_replaced(vid, e, path)


def local_scanner():
    while True:
        try:
            scan_local_folder()
        except Exception as e:
            log("Carpeta: no pude revisarla:", repr(e))
        time.sleep(30)


def _ffprobe(path, *what):
    fp = shutil.which("ffprobe")
    if not fp or not path:
        return ""
    return subprocess.run([fp, "-v", "error", *what, "-of", "csv=p=0", path], capture_output=True, text=True, timeout=120,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()


def probe_duration(path):
    try:
        return int(float(_ffprobe(path, "-show_entries", "format=duration")))
    except ValueError:
        return 0


def probe_quality(path):
    """360, 720, 1080...: el alto que tendria la imagen en 16:9 (una pelicula de 1920x800 es 1080).  0 si no se sabe."""
    m = re.match(r"(\d+),(\d+)", _ffprobe(path, "-select_streams", "V:0", "-show_entries", "stream=width,height"))
    if not m:
        return 0
    w, h = int(m[1]), int(m[2])
    return max(min(w, h), round(max(w, h) * 9 / 16))


def make_thumbnail(path, vid, dur):
    out = os.path.join(YT_THUMBS, f"{vid}.jpg")
    ff = shutil.which("ffmpeg") or "ffmpeg"
    subprocess.run([ff, "-nostdin", "-v", "error", "-y", "-ss", str(max(1, dur // 10)), "-i", path, "-frames:v", "1",
                    "-vf", "scale=640:-2", out], capture_output=True, timeout=120,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return os.path.exists(out)


def yt_process_local(vid):
    """Video de tu carpeta: no se le pregunta nada a YouTube; el chino sale de los .srt o de transcribir el audio."""
    with klock(("yt", vid)):
        e = yt_db().get(vid)
        if not e or e.get("borrado"):
            return
        path = e.get("archivo")
        if not path or not os.path.exists(path):
            yt_update(vid, estado="error", error="No encuentro el archivo. Si lo moviste dentro de la carpeta, lo busco solo.")
            return
        data = read_json(yt_data_path(vid))
        if e.get("estado") == "listo" and data and data.get("v") == DATA_VERSION:
            return
        dur = probe_duration(path)
        subs = sidecar_signature(path)
        upd = {"duracion": dur, "estado": "subtitulos", "error": None, "tamano": os.path.getsize(path), "subs_archivo": subs,
               "calidad": probe_quality(path)}
        if not e.get("miniatura") and make_thumbnail(path, vid, dur):
            upd["miniatura_local"] = True
        yt_update(vid, **upd)
        data = yt_build_data(vid, {}, entry_subs(e))
        yt_update(vid, estado="listo", origen_chino=data.get("origen_chino"), lineas_es=data["es_info"]["lineas"])


def yt_data_path(vid):
    return os.path.join(CACHE, f"yt_{vid}.json")


def parse_json3(text):
    """Subtitulos de YouTube en formato json3 -> [{a, b, lines}]."""
    cues = []
    for e in json.loads(text).get("events", []):
        segs = e.get("segs")
        if not segs:
            continue
        lines = [html.unescape(TAGS.sub("", l)).strip() for l in "".join(s.get("utf8", "") for s in segs).split("\n")]
        lines = [l for l in lines if l]
        if lines:
            a = int(e.get("tStartMs", 0))
            cues.append({"a": a, "b": a + int(e.get("dDurationMs") or 2000), "lines": lines})
    cues.sort(key=lambda c: c["a"])
    return cues


def yt_fetch_track(info, key):
    url = next((f["url"] for f in (info.get("subtitles") or {}).get(key, []) if f.get("ext") == "json3"), None)
    if not url:
        raise RuntimeError(f"sin json3 para {key}")
    with ydl() as y:
        return parse_json3(y.urlopen(url).read().decode("utf-8", "replace"))


def _cuda_dlls():
    """Las DLL de CUDA vienen en los paquetes nvidia-* de pip: hay que avisarle a Windows donde estan."""
    import importlib.util

    for pkg in ("nvidia.cublas", "nvidia.cudnn"):
        spec = importlib.util.find_spec(pkg)
        for base in (spec.submodule_search_locations if spec else None) or []:
            b = os.path.join(base, "bin")
            if os.path.isdir(b) and b not in os.environ.get("PATH", ""):
                os.add_dll_directory(b)
                os.environ["PATH"] = b + os.pathsep + os.environ.get("PATH", "")


HALF2FULL = {",": "，", "?": "？", "!": "！", ":": "：", ";": "；"}


def _zh_punct(text):
    """Whisper usa comas y signos occidentales: junto a caracteres chinos van los chinos."""
    return re.sub(r"(?<=[㐀-鿿])[,?!:;]|[,?!:;](?=[㐀-鿿])", lambda m: HALF2FULL[m.group(0)], text)


def _words_to_cues(segments):
    """Arma lineas de subtitulo cortas a partir de las palabras con tiempo que da Whisper."""
    cues, cur, a, b = [], "", None, None

    def flush():
        nonlocal cur, a, b
        txt = _zh_punct(cur.strip())
        if txt and not WHISPER_JUNK.search(txt):
            cues.append({"a": int(a * 1000), "b": int(max(b, a + 0.7) * 1000), "lines": [txt]})
        cur, a, b = "", None, None

    for seg in segments:
        words = seg.words or []
        if not words:
            flush()
            cur, a, b = seg.text, seg.start, seg.end
            flush()
            continue
        for k, w in enumerate(words):
            if a is not None and w.start - b > 0.8:  # pausa larga: linea nueva
                flush()
            token = w.word
            # a veces el punto viene pegado a la palabra siguiente ("。刷"): se corta ahi
            cut = max(token.rfind(ch) for ch in "。！？!?")
            if 0 <= cut < len(token.strip()) - 1 and cur:
                head, tail = token[:cut + 1], token[cut + 1:]
                cur += head
                b = w.start
                flush()
                token = tail
            if a is None:
                a = w.start
            cur += token
            b = w.end
            n = len(HAN.findall(cur))
            last = token.strip()[-1:]
            rest = sum(len(HAN.findall(x.word)) for x in words[k + 1:])  # no dejar un pedacito suelto ("天。")
            if (last in "。！？!?…" and n >= 2) or (rest > 3 and ((last in "，,、；;：:" and n >= 12) or n >= 24 or b - a >= 7)):
                flush()
        flush()
    return cues


def load_audio(path):
    """Audio del video en mono 16 kHz (lo que espera Whisper), leido con ffmpeg."""
    import numpy as np

    ff = shutil.which("ffmpeg") or "ffmpeg"
    p = subprocess.run([ff, "-nostdin", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                       capture_output=True, timeout=1800, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if p.returncode != 0:
        raise RuntimeError("ffmpeg no pudo leer el audio: " + p.stderr.decode("utf-8", "replace")[-300:])
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def abrir_whisper():
    """El modelo que pasa la voz a palabras, para escuchar un video en su idioma (arreglo.py): el grande en la placa NVIDIA, si ya esta
    bajado; si no, uno chico, que tambien anda en el procesador (la primera vez baja 480 MB)."""
    import numpy as np

    _cuda_dlls()
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    import ctranslate2
    from faster_whisper import WhisperModel

    root = os.path.join(RECURSOS, "models")
    for name, local in (("large-v3", True), ("small", False)) if ctranslate2.get_cuda_device_count() else ():
        try:
            model = WhisperModel(name, device="cuda", compute_type="int8_float16", download_root=root, local_files_only=local)
            list(model.transcribe(np.zeros(16000, np.float32), language="en")[0])  # si faltan las DLL de NVIDIA, falla recien aca
            return model
        except Exception as e:
            log(f"Whisper: {name} no anda en la placa de video:", repr(e)[:160])
    return WhisperModel("small", device="cpu", compute_type="int8", download_root=root, cpu_threads=max(4, (os.cpu_count() or 4) // 2))


def whisper_transcribe(path):
    """Transcribe el audio en chino con Whisper large-v3 en la placa NVIDIA (o en el procesador si no hay)."""
    with _whisper_lock, placa_libre():
        _cuda_dlls()
        os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
        from faster_whisper import WhisperModel

        root = os.path.join(RECURSOS, "models")
        try:
            model = WhisperModel("large-v3", device="cuda", compute_type="float16", download_root=root)
        except Exception as e:
            log("Whisper: no pude usar la placa de video, uso el procesador:", repr(e))
            model = WhisperModel("large-v3", device="cpu", compute_type="int8", download_root=root)
        t0 = time.time()
        try:
            segments, _info = model.transcribe(load_audio(path), language="zh", vad_filter=True, word_timestamps=True,
                                               condition_on_previous_text=False,
                                               initial_prompt="以下是普通话的句子，请使用简体中文和标点符号。")
            cues = _words_to_cues(segments)
        finally:
            del model
            gc.collect()
        log(f"Whisper: {len(cues)} lineas en {time.time() - t0:.0f}s")
        return cues


def side_sources(files, lang):
    return [(f"archivo .{tag}.srt", lambda p=p: read_srt_file(p)) for tag, p in files.get(lang, [])]


def yt_build_data(vid, info, files=None):
    """Chino (subtitulos del autor, .srt de al lado del video o transcripcion del audio) + pinyin + espanol."""
    subs = info.get("subtitles") or {}
    files = files or {}
    zk = next((k for k in YT_ZH_KEYS if k in subs), None) or next((k for k in subs if k.lower().startswith("zh")), None)
    t0 = time.time()
    parsed = None
    for tag, p in files.get("zh", []):
        cues = read_srt_file(p)
        if usable_zh(cues):
            parsed, origen = cues, f"archivo .{tag}.srt"
            break
        log(f"YouTube {vid}: el archivo .{tag}.srt no sirve como chino, sigo sin él")
    if parsed:
        pass
    elif zk:
        parsed, origen = yt_fetch_track(info, zk), f"subtítulos del video ({zk})"
    else:
        path = yt_video_path(vid)
        if not path:
            raise RuntimeError("no hay subtitulos en chino ni video para transcribir")
        parsed, origen = whisper_transcribe(path), "transcripción del audio (Whisper)"
    d = stage1_cues(parsed)
    d.update(src=f"youtube:{vid}", origen_chino=origen)
    tracks = lambda lang: side_sources(files, lang) + [(f"YouTube {k}", lambda k=k: yt_fetch_track(info, k))
                                                       for k in subs if k.lower().startswith(lang)]
    human_english(d, lambda: tracks("en"))  # aunque ya haya espanol: despues no se le vuelve a preguntar a YouTube
    fill_spanish(d, tracks("es"), lambda: [])
    unmask_machine(d)
    write_json(yt_data_path(vid), d)
    _ia_wake.set()
    log(f"YouTube {vid}: chino de {origen}, español {d['es_info']['lineas']} ({time.time() - t0:.0f}s)")
    return d


_avance = {}  # {id: por ciento que lleva bajado}


def avance(vid):
    """La imagen y el sonido bajan por separado: se cuentan juntos."""
    done, last = {}, [0]

    def hook(d):
        done[d.get("filename")] = d.get("downloaded_bytes") or 0
        parts = (d.get("info_dict") or {}).get("requested_formats") or [d.get("info_dict") or {}]
        total = sum(f.get("filesize") or f.get("filesize_approx") or 0 for f in parts) or d.get("total_bytes") or d.get("total_bytes_estimate")
        if total:
            last[0] = max(last[0], min(99, int(100 * sum(done.values()) / total)))
            _avance[vid] = last[0]

    return hook


def yt_oembed(vid):
    try:
        r = requests.get("https://www.youtube.com/oembed", timeout=15,
                         params={"url": f"https://www.youtube.com/watch?v={vid}", "format": "json"})
        if r.ok:
            d = r.json()
            return {k: v for k, v in (("titulo", d.get("title")), ("canal", d.get("author_name")),
                                      ("miniatura", d.get("thumbnail_url"))) if v}
    except Exception:
        pass
    return {}


def yt_process(vid):
    """Datos del video, descarga (para verlo en la tele) y subtitulos."""
    with klock(("yt", vid)):
        e = yt_db().get(vid)
        if not e or e.get("borrado"):
            return
        data = read_json(yt_data_path(vid))
        if e.get("estado") == "listo" and yt_video_path(vid) and data and data.get("v") == DATA_VERSION:
            return
        url, bili = yt_url(e), e.get("url")
        if e.get("titulo") in (None, vid):  # titulo y canal por la consulta publica (funciona aunque bloqueen la descarga)
            yt_update(vid, **yt_oembed(vid))
        with ydl({"skip_download": True, "noplaylist": True}) as y:
            info = y.extract_info(url, download=False)
        if bili:  # lo unico que da sin cuenta son los comentarios que pasan volando
            info["subtitles"] = {}
        photo = {"miniatura_local": True} if bili and bili_tapa(vid, info.get("thumbnail") or "") else {
            "miniatura": info.get("thumbnail") or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"}
        yt_update(vid, titulo=info.get("title") or vid, canal=info.get("channel") or info.get("uploader") or "",
                  duracion=int(info.get("duration") or 0), fecha=info.get("upload_date") or "", **photo,
                  descripcion=(info.get("description") or "")[:600], subs_youtube=sorted(info.get("subtitles") or {}),
                  estado="descargando", error=None)
        if not yt_video_path(vid):
            t0 = time.time()
            with ydl({**(BILI_FORMAT if bili else {"format": YT_FORMAT}), "merge_output_format": "mp4", "noplaylist": True,
                      "outtmpl": os.path.join(YT_VIDEOS, f"{vid}.%(ext)s"), "progress_hooks": [avance(vid)]}) as y:
                y.download([url])
            if not yt_video_path(vid):
                raise RuntimeError("no se pudo bajar el video")
            yt_update(vid, calidad=probe_quality(yt_video_path(vid)))
            log(f"YouTube {vid}: video bajado ({time.time() - t0:.0f}s)")
        if not (data and data.get("v") == DATA_VERSION):
            yt_update(vid, estado="subtitulos")
            data = yt_build_data(vid, info)
        yt_update(vid, estado="listo", origen_chino=data.get("origen_chino"), lineas_es=data["es_info"]["lineas"])


def yt_get_data(vid):
    d = read_json(yt_data_path(vid))
    if d and d.get("v") == DATA_VERSION:
        return d
    e = yt_db().get(vid)
    if not e:
        return None
    (yt_process_local if e.get("local") else yt_process)(vid)
    return read_json(yt_data_path(vid))


def yt_english(vid):
    """Los datos del video, tambien en ingles (se arma la primera vez que alguien lo pide)."""
    d = yt_get_data(vid)
    if d and not d.get("en_done"):
        with klock(("yt", vid)):
            d = read_json(yt_data_path(vid))
            if not d.get("en_done"):
                fill_english(d, lambda: side_sources(entry_subs(yt_db().get(vid) or {}), "en"))
                write_json(yt_data_path(vid), d)
                _ia_wake.set()
    return d


def yt_sync_playlist():
    m = re.search(r"[?&]list=([A-Za-z0-9_-]+)", cfg().get("youtube_playlist") or "")
    if not m:
        return
    with ydl({"extract_flat": "in_playlist", "skip_download": True}) as y:
        info = y.extract_info(f"https://www.youtube.com/playlist?list={m.group(1)}", download=False)
    for e in info.get("entries") or []:
        if e and YT_ID.match(str(e.get("id", ""))):
            yt_add(e["id"], origen="playlist")


def yt_cleanup():
    db = yt_db()
    for vid, e in db.items():
        if e.get("estado") == "listo" and not e.get("borrado") and "calidad" not in e and yt_video_path(vid):
            yt_update(vid, calidad=probe_quality(yt_video_path(vid)))  # los de antes de la v2.11.3
    for f in os.listdir(YT_VIDEOS):  # lo que habia bajado el addon y en tu carpeta ya esta en mejor calidad
        e = db.get(f.split(".")[0]) or {}
        if e.get("local") and os.path.exists(e.get("archivo") or ""):
            try:
                os.remove(os.path.join(YT_VIDEOS, f))
            except OSError:  # lo estan mirando
                pass
    files = sorted((os.path.join(YT_VIDEOS, f) for f in os.listdir(YT_VIDEOS)), key=os.path.getmtime)
    total = sum(os.path.getsize(f) for f in files)
    while files and total > YT_MAX_GB * 1024 ** 3:
        f = files.pop(0)
        total -= os.path.getsize(f)
        vid = os.path.splitext(os.path.basename(f))[0]
        log("YouTube: falta espacio, borro el video", vid)
        os.remove(f)
        yt_update(vid, estado="en cola")  # si lo volves a abrir, se baja de nuevo


def yt_worker():
    while True:
        _yt_wake.wait(600)  # al agregar un video, o cada 10 min para revisar la playlist
        _yt_wake.clear()
        try:
            yt_sync_playlist()
        except Exception as e:
            log("YouTube: no pude leer la playlist:", repr(e))
        pending = [v for v, e in yt_db().items() if not e.get("borrado") and (
            e.get("estado") not in ("listo", "error")
            or (e.get("estado") == "listo" and (read_json(yt_data_path(v)) or {}).get("v") != DATA_VERSION)
            or yt_retry_due(e))]
        for vid in pending:
            e = yt_db().get(vid) or {}
            if e.get("estado") == "error":
                yt_update(vid, reintentos=e.get("reintentos", 0) + 1)
            try:
                (yt_process_local if e.get("local") else yt_process)(vid)
            except Exception as ex:
                if e.get("local") and (yt_db().get(vid) or {}).get("archivo") != e.get("archivo"):
                    yt_update(vid, estado="en cola", error=None)  # lo movieron mientras se procesaba y ya se encontro
                    _yt_wake.set()
                    continue
                if e.get("local") and not os.path.exists(e.get("archivo") or ""):
                    ex = RuntimeError("El archivo cambió de lugar mientras lo procesaba. Si sigue en la carpeta, lo busco solo.")
                log(f"YouTube {vid}: error {ex!r}")
                yt_update(vid, estado="error", error=str(ex)[:300], ultimo_intento=time.time())
        try:
            yt_cleanup()
        except Exception as e:
            log("YouTube: limpieza fallo:", repr(e))


YT_BLOCKED = r"not a bot"
BILI_BLOCKED = r"\b(412|352|401)\b|rate limit|initial state"
YT_RETRY_EVERY = 6 * 3600
YT_RETRY_MAX = 8  # dos dias


def frenado(e):
    """Si la pagina freno la descarga: YouTube con "confirma que no sos un bot", Bilibili por demasiados pedidos."""
    return bool(re.search(BILI_BLOCKED if e.get("url") else YT_BLOCKED, e.get("error") or "", re.I))


def yt_retry_due(e):
    """Lo que freno la pagina se vuelve a intentar mas tarde, como un pedido normal (sin esquivar el control): cada 6 horas,
    hasta 8 veces."""
    return (e.get("estado") == "error" and not e.get("local") and frenado(e)
            and e.get("reintentos", 0) < YT_RETRY_MAX
            and time.time() - e.get("ultimo_intento", 0) > YT_RETRY_EVERY)


def yt_error_text(e):
    err = e.get("error") or ""
    if frenado(e):
        left = YT_RETRY_MAX - e.get("reintentos", 0)
        return (f"{'Bilibili' if e.get('url') else 'YouTube'} está bloqueando las descargas desde esta conexión por ahora. "
                + (f"Lo vuelvo a intentar solo cada 6 horas ({left} intentos más)." if left > 0 else
                   "Ya no lo reintento solo: pegá el enlace de nuevo más adelante."))
    if e.get("url"):
        return next((t for k, t in BILI_AVISOS if re.search(k, err, re.I)), err)
    return err


BILI_AVISOS = (
    (r"geo.?restrict|deleted", "Bilibili no deja ver este video desde acá: puede estar borrado o ser solo para China."),
    (r"premium|supporter|logged in|log in|login", "Este video es solo para cuentas de Bilibili que pagan o que iniciaron sesión."),
)


def yt_thumb(e, base=""):
    vid = e["id"]
    if e.get("miniatura_local"):
        return f"{base}/youtube/miniatura/{vid}.jpg"
    return e.get("miniatura") or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"


def yt_meta(e, full=False, base=""):
    vid = e["id"]
    dur = int(e.get("duracion") or 0)
    state = YT_STATES.get(e.get("estado"), e.get("estado") or "")
    desc = " · ".join(x for x in (e.get("canal"), f"{dur // 60}:{dur % 60:02d}" if dur else "", state) if x)
    meta = {"id": YT_PREFIX + vid, "type": "movie", "name": e.get("titulo") or vid, "posterShape": "landscape",
            "poster": yt_thumb(e, base), "description": desc, "releaseInfo": (e.get("fecha") or "")[:4]}
    if full:
        meta.update(background=f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg" if en_youtube(e) else yt_thumb(e, base),
                    runtime=f"{max(1, dur // 60)} min" if dur else None,
                    description=desc + ("\n\n" + e["descripcion"] if e.get("descripcion") else ""))
        if yt_url(e):
            meta["website"] = yt_url(e)
    return meta


def yt_page(base, msg=""):
    db = yt_db()
    vids = sorted((e for e in db.values() if not e.get("borrado")), key=lambda e: e.get("agregado", ""), reverse=True)
    busy = any(e.get("estado") not in ("listo", "error") for e in vids)
    rows = []
    for e in vids:
        vid = e["id"]
        dur = int(e.get("duracion") or 0)
        extra = e.get("origen_chino") or ""
        if e.get("estado") == "error":
            extra = yt_error_text(e)
        if e.get("local"):
            extra = f"Archivo: {os.path.basename(e.get('archivo') or '')}" + (f" · {extra}" if extra else "")
        rows.append(
            f'<li><img src="{html.escape(yt_thumb(e))}" alt=""><div><b>{html.escape(e.get("titulo") or vid)}</b>'
            f'<br><span>{html.escape(e.get("canal") or "")}{" · %d:%02d" % (dur // 60, dur % 60) if dur else ""}'
            f' · <i>{html.escape(YT_STATES.get(e.get("estado"), ""))}</i></span>'
            f'<br><small>{html.escape(extra)}</small>'
            f'<form method="post" action="/youtube/borrar"><input type="hidden" name="id" value="{vid}">'
            f'<button>Borrar</button></form></div></li>')
    addon = f"{base}/youtube/manifest.json"
    web = "https://web.stremio.com/#/addons?addon=" + urllib.parse.quote(addon, safe="")
    playlist = html.escape(cfg().get("youtube_playlist") or "")
    note = f'<p class="ok">{html.escape(msg)}</p>' if msg else ""
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Chino en la tele · YouTube</title>
<link rel="manifest" href="/youtube/app.webmanifest"><meta name="theme-color" content="#7b5bf5">
{'<meta http-equiv="refresh" content="20">' if busy else ''}
<style>body{{font-family:system-ui,sans-serif;max-width:680px;margin:20px auto;padding:0 14px;color:#1a1a1a;line-height:1.4}}
textarea,input[type=text]{{width:100%;box-sizing:border-box;font-size:16px;padding:8px;border:1px solid #bbb;border-radius:8px}}
button,.btn{{display:inline-block;margin-top:6px;padding:8px 14px;border:0;border-radius:8px;background:#7b5bf5;color:#fff;font-size:15px;text-decoration:none}}
ul{{list-style:none;padding:0}}li{{display:flex;gap:10px;margin:0 0 14px}}li img{{width:150px;height:84px;object-fit:cover;border-radius:6px}}
li button{{background:#999;padding:4px 10px;font-size:13px}}span{{color:#555}}small{{color:#888}}.ok{{background:#e8f5e9;padding:8px;border-radius:8px}}
details{{margin:14px 0}}</style></head><body>
<h1>YouTube 中文</h1>{note}
<form method="post" action="/youtube/agregar"><textarea name="enlaces" rows="2" placeholder="Pegá acá uno o más enlaces de YouTube o de Bilibili"></textarea>
<button>Agregar</button></form>
<p>Aparecen en Stremio, en la fila <b>YouTube 中文</b>. Si el video trae subtítulos en chino los uso; si no, transcribo el audio
con tu placa de video (tarda un par de minutos).</p>
<p>¿Bajaste un video por tu cuenta? Guardalo en la carpeta <b>{html.escape(local_folder())}</b> de la PC (suelto o en su propia
subcarpeta) y aparece solo. Si al lado hay subtítulos <b>.zh-Hans.srt</b>, <b>.es.srt</b> o <b>.en.srt</b>, los uso.</p>
<details><summary>Agregar desde la app de YouTube</summary>
<p>En el celular, en el menú de Chrome de esta página: <b>Agregar a la pantalla principal → Instalar</b>. Después, en YouTube,
<b>Compartir → Zimu Subtitler</b> agrega el video directo.</p>
<p>O usá una playlist (pública u oculta): todo lo que guardes ahí, incluso desde la app de YouTube de la tele, aparece solo.</p>
<form method="post" action="/youtube/playlist"><input type="text" name="playlist" value="{playlist}" placeholder="Enlace de la playlist">
<button>Guardar playlist</button></form></details>
<details><summary>Instalar en Stremio (una sola vez)</summary><p><a class="btn" href="{html.escape(web)}">Instalar YouTube 中文</a></p></details>
<h2>Videos ({len(vids)})</h2><ul>{"".join(rows) or "<li>Todavía no agregaste videos.</li>"}</ul>
<script>if("serviceWorker" in navigator)navigator.serviceWorker.register("/youtube/sw.js");</script></body></html>"""


YT_WEBMANIFEST = {
    "name": "Zimu Subtitler", "short_name": "Zimu Subtitler", "start_url": "/youtube/", "scope": "/youtube/",
    "display": "standalone", "background_color": "#ffffff", "theme_color": "#7b5bf5",
    "icons": [{"src": "/youtube/icono-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "/youtube/icono-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}],
    "share_target": {"action": "/youtube/compartir", "method": "GET",
                     "params": {"title": "title", "text": "text", "url": "url"}},
}
YT_SW = ("self.addEventListener('install',e=>self.skipWaiting());"
         "self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));"
         "self.addEventListener('fetch',()=>{});")


# ---------------------------------------------------------------- HTTP
def install_page(base):
    items = []
    for key, m in MODES.items():
        url = f"{base}/manifest.json" if key == "completo" else f"{base}/{key}/manifest.json"
        web = "https://web.stremio.com/#/addons?addon=" + urllib.parse.quote(url, safe="")
        items.append(f'<li><b>{html.escape(m["name"])}</b><br><span>{html.escape(m["description"])}</span><br>'
                     f'<a class="btn" href="{html.escape(web)}">Instalar en Stremio</a><code>{html.escape(url)}</code></li>')
    url = f"{base}/youtube/manifest.json"
    web = "https://web.stremio.com/#/addons?addon=" + urllib.parse.quote(url, safe="")
    items.append(f'<li><b>{html.escape(YOUTUBE_ADDON["name"])}</b><br><span>{html.escape(YOUTUBE_ADDON["description"])} '
                 f'Los videos se agregan en <a href="/youtube/">{html.escape(base)}/youtube</a>.</span><br>'
                 f'<a class="btn" href="{html.escape(web)}">Instalar en Stremio</a><code>{html.escape(url)}</code></li>')
    url = f"{base}/opensubs/manifest.json"
    web = "https://web.stremio.com/#/addons?addon=" + urllib.parse.quote(url, safe="")
    items.append(f'<li><b>{html.escape(OPENSUBS["name"])}</b> (opcional)<br><span>{html.escape(OPENSUBS["description"])} '
                 f'Después de instalarlo, desinstalá «OpenSubtitles v3» en Stremio &gt; Addons.</span><br>'
                 f'<a class="btn" href="{html.escape(web)}">Instalar en Stremio</a><code>{html.escape(url)}</code></li>')
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Subtítulos para aprender chino</title>
<style>body{{font-family:system-ui,sans-serif;max-width:640px;margin:24px auto;padding:0 16px;line-height:1.45;color:#1a1a1a}}
li{{margin:0 0 18px}}span{{color:#555}}code{{display:block;font-size:12px;color:#777;word-break:break-all}}
.btn{{display:inline-block;margin:6px 0 2px;padding:8px 14px;border-radius:8px;background:#7b5bf5;color:#fff;text-decoration:none}}
.t1{{color:#e53935}}.t2{{color:#2e9e44}}.t3{{color:#1e6fd9}}.t4{{color:#8e44ad}}.t5{{color:#888}}</style></head><body>
<h1>Subtítulos para aprender chino</h1>
<p><a class="btn" href="/app/">Abrir Zimu Subtitler Web (videos, subtítulos triples y tarjetas)</a></p>
<p>Abrí esta página en un navegador donde tengas la sesión de Stremio iniciada (la misma cuenta que la tele) y tocá
<b>Instalar</b> en cada modo que quieras. En la tele aparecen en los subtítulos, dentro de <b>Chino / 中文</b>.</p>
<ol>{"".join(items)}</ol>
<p>Colores del pinyin: <span class="t1">1º tono</span> · <span class="t2">2º tono</span> · <span class="t3">3º tono</span> ·
<span class="t4">4º tono</span> · <span class="t5">neutro</span></p></body></html>"""


STARTED = time.strftime("%Y-%m-%d %H:%M:%S")
_streams = {"abiertos": 0, "ultimo": 0.0}
_streams_lock = threading.Lock()


def watching():
    return _streams["abiertos"] > 0 or time.time() - _streams["ultimo"] < 120


def status():
    """Lo usa equipo.py antes de publicar: reiniciar el addon corta el video que se este viendo desde la PC."""
    vids = [e for e in yt_db().values() if not e.get("borrado")]
    return {"version": VERSION, "desde": STARTED,
            "procesando": [e.get("titulo") or e["id"] for e in vids if e.get("estado") in ("descargando", "subtitulos")]
            + [x for x in [arreglos.estado()["haciendo"]] if x],
            "en_cola": sum(e.get("estado") == "en cola" for e in vids),
            "viendo": watching(), "idioma": idioma(), "ia": ia_estado()}


# asi se presentan curl, Invoke-WebRequest y Python: alguien probando el addon, no la tele mirando un video
DE_PRUEBA = re.compile(r"curl|wget|powershell|python", re.I)


class H(BaseHTTPRequestHandler):
    def base(self):
        """La direccion por la que llego el pedido: los enlaces que se le contestan tienen que seguir por ahi."""
        prefix = getattr(self, "_token_prefix", "")
        if PUBLIC_URL and not web_app.is_cloudflare_request(self):
            return PUBLIC_URL + prefix
        host = self.headers.get("X-Forwarded-Host") or self.headers.get("Host", f"127.0.0.1:{PORT}")
        proto = self.headers.get("X-Forwarded-Proto") or ("http" if host.startswith(("127.", "localhost")) else "https")
        return f"{proto}://{host}{prefix}"

    head_only = False

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self._cors()
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if not self.head_only:
            self.wfile.write(data)

    def send_json(self, obj):
        return self.send(200, json.dumps(obj, ensure_ascii=False))

    def redirect(self, location):
        self.send_response(303)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def send_file(self, path, ctype):
        """Archivo con soporte de Range (para poder adelantar y atrasar el video en la tele)."""
        size = os.path.getsize(path)
        start, end, code = 0, size - 1, 200
        m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                start = int(m.group(1))
                end = min(int(m.group(2)), size - 1) if m.group(2) else size - 1
            else:
                start = max(0, size - int(m.group(2)))
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            code = 206
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        if code == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self._cors()
        self.end_headers()
        if self.head_only:
            return
        with open(path, "rb") as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(1 << 20, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    break
                left -= len(chunk)

    def do_OPTIONS(self):
        self.send(204, b"")

    def do_HEAD(self):
        self.head_only = True
        self.do_GET()

    def do_POST(self):
        path = self.path.split("?")[0]
        try:
            path = web_app.prepare_and_authorize(self, sys.modules[__name__], path)
            if path is None:
                return
            if web_app.handle_post(self, sys.modules[__name__], path):
                return
            n = int(self.headers.get("Content-Length") or 0)
            form = urllib.parse.parse_qs(self.rfile.read(min(n, 100000)).decode("utf-8", "replace"))
            field = lambda k: (form.get(k) or [""])[0]
            if path == "/youtube/agregar":
                ids, added = agregar_enlaces(field("enlaces"))
                msg = f"Agregado{'s' if len(added) != 1 else ''}: {len(added)} video{'s' if len(added) != 1 else ''}." if ids else "No encontré enlaces de YouTube ni de Bilibili."
                return self.redirect("/youtube/?ok=" + urllib.parse.quote(msg))
            if path == "/youtube/borrar":
                vid = field("id")
                if YT_ID.match(vid):
                    yt_delete(vid)
                return self.redirect("/youtube/?ok=" + urllib.parse.quote("Video borrado."))
            if path == "/youtube/playlist":
                url = field("playlist").strip()
                if url and not re.search(r"[?&]list=[A-Za-z0-9_-]+", url):
                    return self.redirect("/youtube/?ok=" + urllib.parse.quote("Ese enlace no parece una playlist de YouTube."))
                conf_path = os.path.join(DATOS, "config.json")
                conf = read_json(conf_path) or {}
                conf["youtube_playlist"] = url
                write_json(conf_path, conf)
                _yt_wake.set()
                return self.redirect("/youtube/?ok=" + urllib.parse.quote("Playlist guardada." if url else "Playlist quitada."))
            self.send(404, '{"error":"not found"}')
        except Exception as e:
            log("error POST:", repr(e))
            self.send(500, '{"error":"internal"}')

    def youtube_get(self, path):
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
        if path in ("/youtube", "/youtube/"):
            return self.send(200, yt_page(self.base(), (query.get("ok") or [""])[0]), "text/html; charset=utf-8")
        if path == "/youtube/manifest.json":
            return self.send_json({**YOUTUBE_ADDON, "version": VERSION, "resources": ["catalog", "meta", "stream"],
                                   "types": ["movie"], "idPrefixes": [YT_PREFIX], "logo": f"{self.base()}/youtube/icono-192.png",
                                   "catalogs": [{"type": "movie", "id": "youtube-chino", "name": "YouTube 中文"}]})
        if re.fullmatch(r"/youtube/catalog/movie/youtube-chino(?:/[^/]*)?\.json", path):
            vids = sorted((e for e in yt_db().values() if not e.get("borrado")),
                          key=lambda e: e.get("agregado", ""), reverse=True)
            return self.send_json({"metas": [yt_meta(e, base=self.base()) for e in vids], "cacheMaxAge": 30})
        m = re.fullmatch(r"/youtube/(meta|stream)/movie/([^/]+)\.json", path)
        if m:
            vid = urllib.parse.unquote(m.group(2))[len(YT_PREFIX):]
            e = yt_db().get(vid)
            if not e or e.get("borrado"):
                return self.send_json({"meta": None} if m.group(1) == "meta" else {"streams": []})
            if m.group(1) == "meta":
                return self.send_json({"meta": yt_meta(e, full=True, base=self.base()), "cacheMaxAge": 30})
            streams = []
            vp = yt_video_path(vid)
            if vp:
                ext = os.path.splitext(vp)[1].lower()
                streams.append({"url": f"{self.base()}/youtube/video/{vid}{ext}", "name": "PC",
                                "title": "Desde tu PC" + (f" · {e['calidad']}p" if e.get("calidad") else ""),
                                "behaviorHints": {"bingeGroup": "youtube-chino"}})
            else:
                _yt_wake.set()
            if en_youtube(e):
                streams.append({"ytId": vid, "name": "YouTube", "title": "Directo de YouTube"})
            return self.send_json({"streams": streams, "cacheMaxAge": 30})
        m = re.fullmatch(r"/youtube/video/([A-Za-z0-9_-]{11})(\.[a-z0-9]{3,4})", path)
        if m and yt_video_path(m.group(1)):
            vp = yt_video_path(m.group(1))
            with _streams_lock:
                _streams["abiertos"] += 1
            try:
                return self.send_file(vp, LOCAL_TYPES.get(os.path.splitext(vp)[1].lower(), "video/mp4"))
            finally:
                with _streams_lock:
                    _streams.update(abiertos=_streams["abiertos"] - 1, ultimo=time.time())
        m = re.fullmatch(r"/youtube/miniatura/([A-Za-z0-9_-]{11})\.jpg", path)
        if m and os.path.exists(os.path.join(YT_THUMBS, f"{m.group(1)}.jpg")):
            return self.send_file(os.path.join(YT_THUMBS, f"{m.group(1)}.jpg"), "image/jpeg")
        if path == "/youtube/app.webmanifest":
            return self.send(200, json.dumps(YT_WEBMANIFEST, ensure_ascii=False), "application/manifest+json")
        if path == "/youtube/sw.js":
            return self.send(200, YT_SW, "text/javascript")
        m = re.fullmatch(r"/youtube/(icono-(?:192|512)\.png)", path)
        if m and os.path.exists(os.path.join(HERE, "youtube", m.group(1))):
            return self.send_file(os.path.join(HERE, "youtube", m.group(1)), "image/png")
        if path == "/youtube/compartir":  # lo que llega con "Compartir" desde la app de YouTube
            return web_app.handle_share(self, sys.modules[__name__], query)
        return self.send(404, '{"error":"not found"}')

    def do_GET(self):
        path = self.path.split("?")[0]  # se compara sin decodificar: el nombre del archivo puede traer "%2F"
        try:
            path = web_app.prepare_and_authorize(self, sys.modules[__name__], path)
            if path is None:
                return
            if path == "/estado":
                return self.send_json(status())
            if web_app.handle_get(self, sys.modules[__name__], path):
                return
            if path == "/youtube" or path.startswith("/youtube/"):
                return self.youtube_get(path)
            m = re.fullmatch(r"(?:/(completo|pinyin|espanol|hanzi|opensubs))?(/.*)", path)
            key, rest = (m.group(1) or "completo"), m.group(2)
            if key == "opensubs":
                if rest == "/manifest.json":
                    man = dict(OPENSUBS, version=VERSION, resources=["subtitles"], types=["movie", "series"],
                               idPrefixes=["tt"], catalogs=[])
                    return self.send(200, json.dumps(man, ensure_ascii=False))
                if re.fullmatch(r"/subtitles/(movie|series)/[^/]+(?:/[^/]*)?\.json", rest):
                    body = {"subtitles": opensubs_list(rest), "cacheMaxAge": 3600}
                    return self.send(200, json.dumps(body, ensure_ascii=False))
                return self.send(404, '{"error":"not found"}')
            mode = MODES[key]
            if rest in ("/", "/instalar"):
                return self.send(200, install_page(self.base()), "text/html; charset=utf-8")
            if rest == "/manifest.json":
                man = {"id": mode["id"], "version": VERSION, "name": mode["name"], "description": mode["description"],
                       "resources": ["subtitles"], "types": ["movie", "series"], "idPrefixes": ["tt"], "catalogs": []}
                return self.send(200, json.dumps(man, ensure_ascii=False))
            m = re.fullmatch(r"/subtitles/(movie|series)/([^/]+?)(?:/[^/]*)?\.json", rest)
            if m:
                kind, vid = m.group(1), urllib.parse.unquote(m.group(2))
                i = best_index(kind, vid)
                subs = []
                if i is not None:
                    prewarm(kind, vid)
                    subs.append({
                        "id": key,
                        "url": f"{self.base()}/{key}/srt/{kind}/{urllib.parse.quote(vid)}/{i}.srt?{srt_query(key)}",
                        "lang": LANG,
                    })
                return self.send(200, json.dumps({"subtitles": subs, "cacheMaxAge": 600}, ensure_ascii=False))
            m = re.fullmatch(r"/srt/(movie|series)/([^/]+)/(\d+)\.srt", rest)
            if m:
                kind, vid, i, lang = m.group(1), urllib.parse.unquote(m.group(2)), int(m.group(3)), idioma()
                d = prepare(kind, vid, i, 0) if mode["es"] else get_data(kind, vid, i)
                if not d:
                    return self.send(404, "no hay subtitulos en chino", "text/plain; charset=utf-8")
                if not DE_PRUEBA.search(self.headers.get("User-Agent") or ""):
                    anki_enqueue(kind, vid, i)
                clave = (urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get("a") or [""])[0]
                if clave:  # si se pudo escuchar el video, el chino tambien va a tiempo
                    arreglos.eligio_chino(clave, web_app.de_donde_mira(self))
                    d = arreglos.acomodar_chino(clave, i, d)
                return self.send(200, render(d, mode, lang, ia_notice(d, lang) if mode["es"] else ""), "application/x-subrip; charset=utf-8")
            self.send(404, '{"error":"not found"}')
        except ConnectionError:
            pass  # la tele cerro la conexion antes de recibir la respuesta
        except Exception as e:
            log("error:", repr(e))
            self.send(500, '{"error":"internal"}')

    def log_message(self, fmt, *args):
        line = fmt % args
        # cada salto del video es un pedido: no ensuciar el registro
        if any(x in line for x in ("/youtube/video/", "/youtube/icono", "/youtube/miniatura", "GET /estado ", "GET /api/web/overview ", "GET /api/web/auth/status ", "GET /api/web/local/")):
            return
        line = re.sub(r"(/t/|[?&]k=)[A-Za-z0-9_-]{12,64}", r"\1***", line)  # la clave no queda escrita en el registro
        log(self.address_string(), line)


class Servidor(ThreadingHTTPServer):
    # con la opcion de fabrica, Windows deja que dos addons escuchen en el mismo puerto sin avisar
    allow_reuse_address = os.name != "nt"

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], ConnectionError):  # si cortaron la conexion, no es un error
            super().handle_error(request, client_address)


def abrir_servidor(espera=12):
    """Toma el puerto antes de arrancar las tareas: si ya hay un addon andando, este avisa y se va."""
    fin = time.time() + espera
    while True:
        try:
            return Servidor(("127.0.0.1", PORT), H)
        except OSError as e:
            if time.time() > fin:
                log(f"No arranco: ya hay un addon andando en el puerto {PORT} ({e}). Para probar cambios: .\\equipo.cmd probar")
                sys.exit(1)
            time.sleep(0.5)  # puede ser el anterior, que se esta cerrando


if __name__ == "__main__":
    if sys.argv[1:2] == ["--traducir-en-placa"]:
        gpu_translate_main(sys.argv[2])
        sys.exit(0)
    if "--public" in sys.argv:
        PUBLIC_URL = sys.argv[sys.argv.index("--public") + 1].rstrip("/")
    if sys.stdout is None:  # arrancado con pythonw (sin ventana): registrar en archivo
        _log = open(os.path.join(DATOS, "addon.log"), "a", encoding="utf-8", buffering=1)
        sys.stdout = sys.stderr = _log
    else:
        for _s in (sys.stdout, sys.stderr):
            try:
                _s.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    cfg()
    servidor = abrir_servidor()
    if "--sin-tareas" not in sys.argv:  # equipo.cmd probar: solo contestar, sin bajar, transcribir ni tocar Anki
        threading.Thread(target=tools, daemon=True).start()  # precarga
        threading.Thread(target=anki_worker, daemon=True).start()
        _anki_wake.set()  # revisar si quedaron episodios pendientes
        threading.Thread(target=yt_worker, daemon=True).start()
        _yt_wake.set()  # revisar videos de YouTube pendientes y la playlist
        threading.Thread(target=local_scanner, daemon=True).start()  # videos que pongas en tu carpeta
        threading.Thread(target=ia_worker, daemon=True).start()
    log(f"Addon v{VERSION} escuchando en http://127.0.0.1:{PORT}/manifest.json")
    servidor.serve_forever()
