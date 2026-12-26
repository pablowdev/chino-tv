"""
Zimu Subtitler Web: aplicacion web unificada (biblioteca, reproductor con 3 subtitulos,
desglose de palabras HSK, descargas MP4/SRT y tarjetas/mazos .apkg para Anki).

Se engancha a server.py con un punto minimo (server.py#web).
No maneja cookies ni sesiones de YouTube: si el descargador local (descargador/)
esta abierto en 127.0.0.1, delega los pedidos de descarga a ese proceso separado.
"""
import hashlib
import hmac
import html
import io
import json
import os
import re
import secrets
import socket
import sqlite3
import tempfile
import threading
import time
import urllib.parse
import zipfile
from http.cookies import SimpleCookie

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(HERE, "web")

# Colores por tono (mismo esquema Pleco que server.py y anki_helper.py)
COLOR_TO_TONE = {
    "#ff6b6b": "1",
    "#7ce07c": "2",
    "#6cb8ff": "3",
    "#d59bff": "4",
    "#c8c8c8": "5",
}
FONT_TAG_RE = re.compile(r'<font\s+color="([^"]+)">(.*?)</font>', re.I | re.S)

DOWNLOADER_PORTS = (8766,)  # el 8765 no: es de AnkiConnect, y ahi escuchaba el descargador viejo, abierto a toda la red
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1")
SESSION_COOKIE = "chinotv_session"
BILIBILI = re.compile(r"\b(?:bilibili\.com|b23\.tv|bili2233\.cn)/", re.I)
SESSION_REMEMBER_SEC = 30 * 24 * 3600
SESSION_SHORT_SEC = 12 * 3600
PUBLIC_PATHS = {
    "/", "/app", "/app/", "/youtube", "/youtube/", "/pair",
    "/app/styles.css", "/app/app.js", "/app/offline.js", "/app/mandarin-dict.json", "/app/sw.js",
    "/youtube/app.webmanifest", "/youtube/sw.js",
    "/youtube/icono-192.png", "/youtube/icono-512.png",
    "/api/web/auth/status", "/api/web/auth/login", "/api/web/auth/logout", "/api/web/pair",
}
TOKEN_PREFIX_RE = re.compile(r"^/t/([A-Za-z0-9_-]{12,64})(/.*)?$")
# Lo unico que abre la clave de la tele: el addon y lo que el addon muestra. No deja ver la biblioteca ni cambiar nada.
ADDON_PATHS_RE = re.compile(r"/stremio/.+|/(?:completo|pinyin|espanol|hanzi)/srt/.+|/youtube/(?:video|miniatura)/[^/]+|/youtube/icono-\d+\.png")
_claves_lock = threading.Lock()
_login_fails = {}
_login_lock = threading.Lock()
_gloss_cache = {}
_gloss_lock = threading.Lock()
_vocab_locks = {}
_vocab_locks_guard = threading.Lock()

APKG_FIELDS = ["Hanzi", "Pinyin", "Significado", "HSK", "Contexto", "ContextoPinyin", "ContextoEs", "Fuente"]
APKG_QFMT = """<div class="hanzi">{{Hanzi}}</div>
{{#Contexto}}<div class="ctx-zh">{{Contexto}}</div>{{/Contexto}}"""
APKG_AFMT = """{{FrontSide}}
<hr id="answer">
<div class="pinyin">{{Pinyin}}</div>
<div class="meaning">{{Significado}}</div>
<div class="hsk-badge">{{HSK}}</div>
{{#ContextoEs}}<div class="context"><div class="ctx-py">{{ContextoPinyin}}</div><div class="ctx-es">{{ContextoEs}}</div></div>{{/ContextoEs}}
<div class="source">{{Fuente}}</div>"""
APKG_CSS = """.card {
    font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    text-align: center;
    color: #1a1a1a;
    background-color: #fafafa;
    padding: 20px;
}
.hanzi { font-size: 54px; margin: 16px 0 8px; }
.ctx-zh { font-size: 22px; color: #333; margin: 8px auto; max-width: 640px; line-height: 1.5; }
.ctx-zh b { color: #c62828; }
.pinyin { font-size: 24px; margin: 8px 0; }
.meaning { font-size: 19px; color: #222; margin: 8px 0; }
.meaning .en { font-size: 14px; color: #888; margin-top: 4px; }
.hsk-badge {
    display: inline-block;
    background: #e8f0fe;
    color: #1a56db;
    font-size: 13px;
    padding: 3px 12px;
    border-radius: 12px;
    margin: 6px 0;
}
.context { margin: 14px auto 0; max-width: 640px; padding: 10px 14px; background: #eef0f3; border-radius: 10px; }
.ctx-py { font-size: 16px; }
.ctx-es { font-size: 16px; color: #333; margin-top: 6px; }
.mt { font-size: 12px; color: #999; }
.source { font-size: 12px; color: #999; margin-top: 12px; }
.t1 { color: #e53935; } .t2 { color: #2e9e44; } .t3 { color: #1e6fd9; } .t4 { color: #8e44ad; } .t5 { color: #888; }
.nightMode.card, .nightMode .card { background-color: #1e1e1e; color: #eee; }
.nightMode .ctx-zh, .nightMode .meaning, .nightMode .ctx-es { color: #ddd; }
.nightMode .context { background: #2b2d31; }
.nightMode .ctx-zh b { color: #ff7a7a; }
.nightMode .t1 { color: #ff6b6b; } .nightMode .t2 { color: #7ce07c; } .nightMode .t3 { color: #6cb8ff; }
.nightMode .t4 { color: #d59bff; } .nightMode .t5 { color: #aaa; }"""


def _vocab_lock(vid):
    with _vocab_locks_guard:
        return _vocab_locks.setdefault(vid, threading.Lock())


def english_lines(d):
    """(ingles de cada linea, de donde salio cada una), o (None, None) si todavia no se preparo."""
    if not d or not d.get("en_done"):
        return None, None
    return [c.get("en") or "" for c in d["cues"]], [c.get("en_src") or "" for c in d["cues"]]


def safe_filename(name, fallback="video", max_len=80):
    cleaned = re.sub(r'[\\/:*?"<>|\r\n]+', " ", (name or "").strip())
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    return (cleaned[:max_len].strip(" .") or fallback)


def content_disposition(filename):
    ascii_name = re.sub(r"[^A-Za-z0-9._ -]+", "_", filename).strip(" ._") or "descarga"
    utf8_name = urllib.parse.quote(filename, safe="")
    return f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{utf8_name}"


def pyc_to_span_html(pyc, fallback_py=""):
    """Convierte <font color="#...">silaba</font> a <span class="tN">silaba</span> escapando texto."""
    if not pyc:
        return html.escape(fallback_py or "")
    out = []
    pos = 0
    for m in FONT_TAG_RE.finditer(pyc):
        if m.start() > pos:
            out.append(html.escape(pyc[pos:m.start()]))
        color = m.group(1).strip().lower()
        tone = COLOR_TO_TONE.get(color)
        inner = html.escape(m.group(2))
        out.append(f'<span class="t{tone}">{inner}</span>' if tone else inner)
        pos = m.end()
    if pos < len(pyc):
        out.append(html.escape(pyc[pos:]))
    return "".join(out)


def fmt_mmss(ms):
    sec = max(0, int(ms) // 1000)
    mm, ss = divmod(sec, 60)
    hh, mm = divmod(mm, 60)
    return f"{hh}:{mm:02d}:{ss:02d}" if hh else f"{mm}:{ss:02d}"


# ---------------------------------------------------------------- seguridad (clave personal + token Stremio)
def hash_password(password, salt_hex=None):
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", (password or "").encode("utf-8"), salt, 120_000)
    return dk.hex(), salt.hex()


def verify_password(password, seg):
    expected = (seg or {}).get("clave_hash") or ""
    salt = (seg or {}).get("clave_salt") or ""
    if not expected or not salt or not password:
        return False
    got, _ = hash_password(password, salt)
    return hmac.compare_digest(got, expected)


def _read_config_file(datos_dir):
    """config.json del disco. Si existe pero no se puede leer, falla en vez de devolver {}: quien llama la vuelve a
    escribir, y se perderian los ajustes del usuario y cambiaria la clave sin que nadie lo pida."""
    path = os.path.join(datos_dir, "config.json")
    for intento in range(6):
        try:
            with open(path, encoding="utf-8-sig") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except FileNotFoundError:
            return {}
        except (OSError, ValueError):
            if intento == 5:
                raise
            time.sleep(0.05)  # otro programa la esta reemplazando justo ahora


def _write_config_file(datos_dir, obj):
    os.makedirs(datos_dir, exist_ok=True)
    path = os.path.join(datos_dir, "config.json")
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    for intento in range(6):
        try:
            os.replace(path + ".tmp", path)
            return
        except PermissionError:  # Windows no deja reemplazarla mientras otro la lee
            if intento == 5:
                raise
            time.sleep(0.05)


def set_access_password(datos_dir, password, active=True, pedir_en_local=None):
    """Guarda el hash PBKDF2 de la clave personal y asegura secreto de sesion + token de Stremio."""
    pwd = (password or "").strip()
    if len(pwd) < 4:
        raise ValueError("La clave tiene que tener al menos 4 caracteres.")
    conf = _read_config_file(datos_dir)
    seg = dict(conf.get("seguridad") or {})
    h, salt = hash_password(pwd)
    seg["clave_hash"] = h
    seg["clave_salt"] = salt
    seg["activa"] = bool(active)
    if pedir_en_local is not None:
        seg["pedir_en_local"] = bool(pedir_en_local)
    if not seg.get("secreto_sesion"):
        seg["secreto_sesion"] = secrets.token_hex(32)
    if not seg.get("token_stremio"):
        seg["token_stremio"] = secrets.token_urlsafe(18)
    conf["seguridad"] = seg
    _write_config_file(datos_dir, conf)
    return seg


def save_settings(datos_dir, cambios):
    """Cambia ajustes sueltos sin perder lo demas; si config.json no se puede leer, no lo toca."""
    with _claves_lock:
        _write_config_file(datos_dir, {**_read_config_file(datos_dir), **cambios})


def set_security_enabled(datos_dir, active):
    conf = _read_config_file(datos_dir)
    seg = dict(conf.get("seguridad") or {})
    if active and not seg.get("clave_hash"):
        raise ValueError("Primero configurá una clave personal.")
    seg["activa"] = bool(active)
    if not seg.get("secreto_sesion"):
        seg["secreto_sesion"] = secrets.token_hex(32)
    if not seg.get("token_stremio"):
        seg["token_stremio"] = secrets.token_urlsafe(18)
    conf["seguridad"] = seg
    _write_config_file(datos_dir, conf)
    return seg


def ensure_stremio_token(datos_dir):
    conf = _read_config_file(datos_dir)
    seg = dict(conf.get("seguridad") or {})
    if not seg.get("token_stremio"):
        seg["token_stremio"] = secrets.token_urlsafe(18)
        conf["seguridad"] = seg
        _write_config_file(datos_dir, conf)
    return seg["token_stremio"]


def ensure_auto_pairing_security(datos_dir, active=True):
    """Activa la proteccion automatica por token QR (sin obligar al usuario a inventar ni escribir claves)."""
    with _claves_lock:  # dos pedidos a la vez no pueden inventar dos claves distintas
        conf = _read_config_file(datos_dir)
        seg = dict(conf.get("seguridad") or {})
        changed = False
        if not seg.get("secreto_sesion"):
            seg["secreto_sesion"] = secrets.token_hex(32)
            changed = True
        for clave in ("token_stremio", "clave_tele"):  # la del QR y la que va en el enlace de Stremio
            if not seg.get(clave):
                seg[clave] = secrets.token_urlsafe(18)
                changed = True
        if bool(seg.get("activa")) != bool(active):
            seg["activa"] = bool(active)
            changed = True
        if changed:
            conf["seguridad"] = seg
            _write_config_file(datos_dir, conf)
        return seg


def renew_access_keys(datos_dir):
    """Cambia la clave del QR, cierra las sesiones y anula la clave escrita de versiones anteriores (ya no hay donde
    cambiarla): nada de lo que servia para entrar desde afuera sigue sirviendo, salvo la clave de la tele, que solo deja
    ver y esta guardada en Stremio (para cambiarla: borrar `clave_tele` de config.json y reinstalar el addon)."""
    conf = _read_config_file(datos_dir)
    seg = dict(conf.get("seguridad") or {})
    seg["token_stremio"] = secrets.token_urlsafe(18)
    seg["secreto_sesion"] = secrets.token_hex(32)
    seg["clave_hash"] = seg["clave_salt"] = ""
    seg["pedir_en_local"] = False  # sin clave escrita, esta PC se quedaria sin forma de entrar
    conf["seguridad"] = seg
    _write_config_file(datos_dir, conf)
    return seg


def _sign_session(secret, ttl_sec):
    exp = int(time.time()) + int(ttl_sec)
    msg = f"v1.{exp}".encode("ascii")
    sig = hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return f"v1.{exp}.{sig}"


def _verify_session(token, secret):
    if not token or not secret:
        return False
    parts = token.split(".")
    if len(parts) != 3 or parts[0] != "v1":
        return False
    try:
        exp = int(parts[1])
    except ValueError:
        return False
    if exp < int(time.time()):
        return False
    expected = hmac.new(secret.encode("utf-8"), f"v1.{exp}".encode("ascii"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(parts[2], expected)


def _security_cfg(srv):
    return (srv.cfg().get("seguridad") or {})


def security_active(srv):
    seg = _security_cfg(srv)
    return bool(
        seg.get("activa")
        and (seg.get("token_stremio") or (seg.get("clave_hash") and seg.get("clave_salt")))
    )


def _host_name(value):
    """'127.0.0.1:7010', '[::1]:7010' o 'https://sitio:443' -> solo el nombre, en minusculas."""
    try:
        return (urllib.parse.urlsplit(value if "//" in value else "//" + value).hostname or "").lower()
    except ValueError:
        return ""


def is_foreign_page(handler):
    """True si el pedido lo hizo OTRA pagina web abierta en el navegador. El panel, la tele y la app de Android no
    mandan estos encabezados, y Zimu Subtitler en el navegador es la misma pagina."""
    hdrs = handler.headers
    site = (hdrs.get("Sec-Fetch-Site") or "").strip().lower()
    if site:
        return site not in ("same-origin", "none")
    origin = (hdrs.get("Origin") or "").strip().lower()
    if not origin:
        return False
    propios = [h.lower() for h in (hdrs.get("Host"), hdrs.get("X-Forwarded-Host")) if h]
    if origin.split("//")[-1] in propios:
        return False
    # en esta PC tambien tiene que coincidir el puerto; afuera el proxy puede no informarlo
    return _host_name(origin) in LOCAL_HOSTS or _host_name(origin) not in [_host_name(h) for h in propios]


def is_remote_request(handler):
    """True si el pedido vino de otra maquina o a traves de un proxy/tunel (Cloudflare/Tailscale)."""
    hdrs = handler.headers
    if hdrs.get("CF-Connecting-IP") or hdrs.get("X-Forwarded-For") or hdrs.get("X-Forwarded-Host"):
        return True
    if hdrs.get("Host") and _host_name(hdrs["Host"]) not in LOCAL_HOSTS:
        return True  # un sitio ajeno que hace apuntar su nombre a esta PC
    ip = (handler.client_address[0] if getattr(handler, "client_address", None) else "") or ""
    return ip not in ("127.0.0.1", "::1", "localhost")


def _client_key(handler):
    return (
        handler.headers.get("CF-Connecting-IP")
        or (handler.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
        or (handler.client_address[0] if getattr(handler, "client_address", None) else "local")
    )


def _session_cookie_from(handler):
    raw = handler.headers.get("Cookie") or ""
    if not raw:
        return ""
    jar = SimpleCookie()
    try:
        jar.load(raw)
    except Exception:
        return ""
    morsel = jar.get(SESSION_COOKIE)
    return morsel.value if morsel else ""


def is_cloudflare_request(handler):
    """True si el pedido entro por internet: por el tunel o por la direccion fija, que tambien termina en el tunel."""
    return bool(handler.headers.get("CF-Connecting-IP") or handler.headers.get("CF-Ray"))


def de_donde_mira(handler):
    """La direccion de internet del que mira en Stremio ("" si es esta misma PC). Por la direccion fija, Cloudflare pone la suya en
    CF-Connecting-IP: la del que mira la manda aparte nube/worker.js."""
    if not is_remote_request(handler):
        return ""
    return handler.headers.get("X-Zimu-Desde") or handler.headers.get("CF-Connecting-IP") or "?"


def is_tailscale_request(handler):
    """True si el pedido entro por Tailscale Serve privado (y NO por Cloudflare Tunnel)."""
    hdrs = handler.headers
    if is_cloudflare_request(handler):
        return False
    if hdrs.get("Tailscale-User-Login"):
        return True
    fwd_host = (hdrs.get("X-Forwarded-Host") or "").split(":")[0].lower()
    return fwd_host.endswith(".ts.net")


def _header_token_from(handler):
    tok = (handler.headers.get("X-Chino-Token") or "").strip()
    if tok:
        return tok
    auth = (handler.headers.get("Authorization") or "").strip()
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return ""


def _token_matches(candidate, seg, clave="token_stremio"):
    expected = (seg or {}).get(clave) or ""
    return bool(candidate and expected and hmac.compare_digest(candidate, expected))


def check_auth(handler, srv):
    """Devuelve (autenticado: bool, via: str)."""
    if not security_active(srv):
        return True, "open"
    if getattr(handler, "_token_auth", False):
        return True, "token"
    seg = _security_cfg(srv)
    if _token_matches(_header_token_from(handler), seg):
        return True, "token"
    if _verify_session(_session_cookie_from(handler), seg.get("secreto_sesion") or ""):
        return True, "cookie"
    if not is_remote_request(handler) and not seg.get("pedir_en_local"):
        return True, "local"
    if is_tailscale_request(handler) and not seg.get("pedir_en_tailscale"):
        return True, "tailscale"
    return False, "none"


def _reject(handler, code, **data):
    """Responde que no, despues de leer lo que mandaron: si no, Windows corta la conexion y del otro lado se ve
    "sin conexion" en vez del motivo."""
    try:
        left = min(int(handler.headers.get("Content-Length") or 0), 1_000_000)
        while left > 0:
            chunk = handler.rfile.read(min(left, 65536))
            if not chunk:
                break
            left -= len(chunk)
    except (OSError, ValueError):
        pass
    handler.send(code, json.dumps(data, ensure_ascii=False))


def prepare_and_authorize(handler, srv, path):
    """Limpia prefijo /t/<token> (para Stremio) y exige clave cuando la seguridad esta activa.
    Devuelve el path real si puede seguir, o None si ya respondio 401."""
    handler._token_auth = False
    handler._token_prefix = ""
    seg = _security_cfg(srv)

    m = TOKEN_PREFIX_RE.match(path)
    if m:
        tok, path = m.group(1), (m.group(2) or "/")
        handler._token_prefix = f"/t/{tok}"
        if _token_matches(tok, seg, "clave_tele") and handler.command != "POST" and ADDON_PATHS_RE.fullmatch(path):
            return path
        if not _token_matches(tok, seg):
            return _reject(handler, 401, error="Token inválido")
        handler._token_auth = True

    # Stremio si puede pedir el addon desde su pagina; la biblioteca, los ajustes y la clave son solo de Zimu Subtitler
    if (path.startswith("/api/web/") or handler.command == "POST") and is_foreign_page(handler):
        if not (handler._token_auth or _token_matches(_header_token_from(handler), seg)):
            return _reject(handler, 403, error="Otra página web no puede usar Zimu Subtitler.")

    if not security_active(srv):
        return path

    if path in PUBLIC_PATHS:
        return path
    if path in ("/estado", "/api/web/local/pairing-token", "/api/web/local/renew-key") and not is_remote_request(handler):
        return path

    ok, _via = check_auth(handler, srv)
    if ok:
        return path

    msg = "El código QR cambió. Volvé a escanearlo desde Zimu Subtitler en tu PC." if _header_token_from(handler) else "Requiere clave personal"
    return _reject(handler, 401, error=msg, auth_required=True, con_clave=bool(seg.get("clave_hash")))


def _rate_limited(ip):
    now = time.time()
    with _login_lock:
        hist = [ts for ts in _login_fails.get(ip, []) if now - ts < 300]
        _login_fails[ip] = hist
        return len(hist) >= 10


def _record_login_fail(ip):
    now = time.time()
    with _login_lock:
        hist = [ts for ts in _login_fails.get(ip, []) if now - ts < 300]
        hist.append(now)
        _login_fails[ip] = hist


def _clear_login_fails(ip):
    with _login_lock:
        _login_fails.pop(ip, None)


def _send_json_with_cookie(handler, obj, cookie_header, status=200):
    data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Set-Cookie", cookie_header)
    handler._cors()
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    if not handler.head_only:
        handler.wfile.write(data)


# ---------------------------------------------------------------- puente local al descargador
def downloader_base_url():
    """Detecta si el servicio descargador/ local esta escuchando en 127.0.0.1."""
    override = os.environ.get("CHINOTV_DOWNLOADER_URL", "").strip()
    if override.lower() in ("0", "off", "none", "false"):
        return None
    if override:
        return override.rstrip("/")
    for port in DOWNLOADER_PORTS:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return f"http://127.0.0.1:{port}"
        except OSError:
            continue
    return None


def downloader_status():
    base = downloader_base_url()
    if not base:
        return {"available": False, "url": None, "current": None, "queue": [], "history": []}
    try:
        r = requests.get(f"{base}/api/status", timeout=1.5)
        if r.ok:
            data = r.json()
            return {
                "available": True,
                "url": base,
                "current": data.get("current"),
                "queue": data.get("queue") or [],
                "history": (data.get("history") or [])[:8],
                "tools": data.get("tools") or {},
            }
    except Exception:
        pass
    return {"available": False, "url": None, "current": None, "queue": [], "history": []}


def downloader_post(endpoint, payload=None):
    base = downloader_base_url()
    if not base:
        return None
    try:
        r = requests.post(f"{base}{endpoint}", json=(payload or {}), timeout=4)
        return r.status_code, r.json()
    except Exception as e:
        return 502, {"error": f"No pude hablar con el descargador local: {e}"}


# ---------------------------------------------------------------- datos de biblioteca y video
def _anki_done_ids(srv):
    done = srv.read_json(srv.DONE) or {}
    pend = srv.read_json(srv.PENDING) or {}
    return set(done.keys()), set(pend.keys())


# Stremio para Android (tele incluida) escribe el nombre del addon en todos los subtítulos y no mira `label`: dentro de un mismo
# idioma los 4 modos dicen «Zimu Subtitler» y no se sabe cuál es cuál (v2.11.1, el usuario lo rechazó). El único texto propio de cada
# uno es el «idioma»: si no conoce el código, lo muestra con la primera letra en mayúscula. Por eso va un código por modo, y los
# 4 empiezan igual para salir seguidos: con nombres sueltos (v2.8.6) quedaban desparramados entre los demás idiomas.
# Cada uno tiene que ser una sola palabra de 5 a 8 letras, sin tilde, ñ ni números: con espacios o guiones se vería mejor, pero
# Stremio toma a todos esos códigos por el mismo idioma y deja uno solo.
STREMIO_ANDROID_LANGS = {
    "es": {"completo": "chinotri", "pinyin": "chinopin", "espanol": "chinoesp", "hanzi": "chino"},
    "en": {"completo": "chinotri", "pinyin": "chinopin", "espanol": "chinoeng", "hanzi": "chino"},  # con la traduccion en ingles
}
# Stremio para Android arranca con los subtítulos apagados y prende uno solo: el que recuerda de ese video o el primero que
# coincida con el idioma de sus ajustes (de fábrica, inglés). Un addon no puede pedir que se prenda el suyo, así que en los
# videos propios «Chinotri» va también con ese idioma. En películas y series no: ahí hay subtítulos en inglés de verdad.
STREMIO_START_LANG = "eng"  # se cambia (o se saca, con "") en config.json -> "idioma_tele"
STREMIO_ANDROID_HELP = {
    "es": "«Chinotri» (los 3 juntos), «Chinopin» (chino y pinyin), «Chinoesp» (chino y español) y «Chino» (solo chino)",
    "en": "«Chinotri» (los 3 juntos), «Chinopin» (chino y pinyin), «Chinoeng» (chino e inglés) y «Chino» (solo chino)",
}


STREMIO_ON_TIME = {"es": "Español a tiempo", "en": "English on time"}  # en Android dice "Zimu Subtitler", adentro de Español o English


STREMIO_NOTES = {
    "temporal": "Ojo: esta dirección cambia cada vez que se reinicia Zimu Subtitler en tu PC. Si la tele deja de encontrar el addon, volvé a instalarlo desde acá.",
    "esta_pc": "Este enlace sirve solo para Stremio en esta PC. Para la tele, usá «Conectar Stremio en la TV» en la ventana de Zimu Subtitler.",
}


def _stremio_addons(srv, base, is_remote=False):
    """Enlace para instalar en Stremio. `direccion`: "fija" (sirve siempre), "temporal" (la del tunel, cambia en cada
    arranque) o "esta_pc". Si hace falta clave va la de la tele: cambiar el QR no la deja sin addon."""
    seg = _security_cfg(srv)
    base = (srv.cfg().get("direccion_fija") or "").rstrip("/") or re.sub(r"/t/[A-Za-z0-9_-]{12,64}$", "", base)
    host = _host_name(base)
    if host in LOCAL_HOSTS and not is_remote:
        direccion, con_clave = "esta_pc", bool(seg.get("pedir_en_local"))
    elif host.endswith(".ts.net"):
        direccion, con_clave = "fija", bool(seg.get("pedir_en_tailscale"))
    else:
        direccion, con_clave = ("temporal" if host.endswith(".trycloudflare.com") else "fija"), True
    if con_clave and seg.get("activa"):
        base = f"{base}/t/{seg.get('clave_tele') or ensure_auto_pairing_security(srv.DATOS)['clave_tele']}"
    install = lambda man: "https://web.stremio.com/#/addons?addon=" + urllib.parse.quote(man, safe="")
    allinone_man = f"{base}/stremio/manifest.json"
    return [{
        "key": "allinone",
        "primary": True,
        "direccion": direccion,
        "name": "Zimu Subtitler",
        "description": "Los 4 modos de subtítulos y tu fila «Zimu Subtitler» con tus videos.",
        "manifest": allinone_man,
        "install_url": install(allinone_man),
    }]


def _stremio_install_page(srv, base, is_remote=False):
    primary = _stremio_addons(srv, base, is_remote)[0]
    aviso = STREMIO_NOTES.get(primary["direccion"], "")
    aviso = f'<p class="note" style="color:#e3b341">{html.escape(aviso)}</p>' if aviso else ""
    lengua = {"es": "Español", "en": "English"}[srv.idioma()]
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0b0f17">
<title>Conectar Zimu Subtitler con Stremio</title>
<style>
body{{margin:0;background:#0b0f17;color:#f3f6fc;font-family:system-ui,-apple-system,sans-serif;display:flex;min-height:100vh;align-items:center;justify-content:center;padding:20px;box-sizing:border-box}}
.card{{width:100%;max-width:500px;background:#121824;border:1px solid #243045;border-radius:16px;padding:24px}}
.brand{{display:flex;align-items:center;gap:10px;margin-bottom:14px}}
.mark{{width:34px;height:34px;border-radius:9px;background:#e5484d;display:grid;place-items:center;font-weight:700;font-size:18px}}
h1{{margin:0;font-size:1.25rem}}
p{{color:#93a1b8;line-height:1.5;font-size:.94rem;margin:8px 0 14px}}
.tags{{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 16px}}
.tag{{background:#182132;border:1px solid #243045;border-radius:999px;padding:4px 10px;font-size:.8rem;color:#dce6f7}}
.btn{{display:block;text-align:center;padding:13px 18px;border-radius:11px;background:#e5484d;color:#fff;text-decoration:none;font-weight:700;font-size:1rem}}
.btn:hover{{background:#f0555a}}
.note{{font-size:.82rem;color:#93a1b8;margin-top:12px;text-align:center}}
</style></head><body><div class="card">
<div class="brand"><div class="mark">中</div><h1>Conectar Zimu Subtitler con Stremio</h1></div>
<p>Asegurate de tener tu sesión de Stremio iniciada (la misma de tu tele) y tocá el botón de abajo. Instala todo junto de una sola vez:</p>
<div class="tags">
  <span class="tag">中文 + Pinyin + {lengua}</span>
  <span class="tag">中文 + Pinyin</span>
  <span class="tag">中文 + {lengua}</span>
  <span class="tag">中文 solo</span>
  <span class="tag">🎬 Tu fila «Zimu Subtitler»</span>
</div>
<a class="btn" href="{html.escape(primary["install_url"])}">📺 Instalar Zimu Subtitler en Stremio</a>
<p class="note">En la tele, en Subtítulos, son cuatro renglones seguidos: {STREMIO_ANDROID_HELP[srv.idioma()]}. En tus videos, Chinotri se pone solo: es el renglón «English».</p>
{aviso}
</div></body></html>"""


def _handle_stremio_allinone(handler, srv, path):
    """Addon unificado /stremio/*: subtítulos + catálogo/streams de Zimu Subtitler de una sola vez."""
    if path == "/stremio/manifest.json":
        base = handler.base()
        handler.send_json({
            "id": "org.chinotv.addon",
            "version": srv.VERSION,
            "name": "Zimu Subtitler",
            "description": "Los 4 modos de subtítulos (中文+Pinyin+Español, 中文+Pinyin, 中文+Español, 中文 solo) y tus videos de Zimu Subtitler.",
            "logo": f"{base}/youtube/icono-192.png",
            "resources": [
                "catalog",
                {"name": "meta", "types": ["movie"], "idPrefixes": [srv.YT_PREFIX]},
                {"name": "stream", "types": ["movie"], "idPrefixes": [srv.YT_PREFIX]},
                {"name": "subtitles", "types": ["movie", "series"], "idPrefixes": ["tt"]},
            ],
            "types": ["movie", "series"],
            "catalogs": [{"type": "movie", "id": "youtube-chino", "name": "Zimu Subtitler"}],
        })
        return True
    if re.fullmatch(r"/stremio/catalog/movie/youtube-chino(?:/[^/]*)?\.json", path):
        handler.youtube_get("/youtube" + path[len("/stremio"):])
        return True
    if re.fullmatch(r"/stremio/(meta|stream)/movie/[^/]+\.json", path):
        handler.youtube_get("/youtube" + path[len("/stremio"):])
        return True
    m = re.fullmatch(r"/stremio/arreglo/([0-9a-f]{20})\.srt", path)
    if m:
        texto = srv.arreglos.pedir(m.group(1), de_donde_mira(handler))
        handler.send(404 if texto is None else 200, texto or "", "application/x-subrip; charset=utf-8")
        return True
    m = re.fullmatch(r"/stremio/subtitles/(movie|series)/([^/]+?)(?:/([^/]*))?\.json", path)
    if m:
        kind, vid = m.group(1), urllib.parse.unquote(m.group(2))
        subs, clave = [], ""
        android = not handler.headers.get("Origin")
        if vid.startswith("tt") and not vid.startswith(srv.YT_PREFIX):  # el que va a tiempo con el video, sea chino o no
            clave = srv.arreglos.anotar(kind, vid, m.group(3), de_donde_mira(handler))
            subs.append({
                "id": STREMIO_ON_TIME[srv.idioma()],
                "url": f"{handler.base()}/stremio/arreglo/{clave}.srt?v={srv.VERSION}",
                "lang": "eng" if srv.idioma() == "en" else "spa",
                "label": STREMIO_ON_TIME[srv.idioma()],
            })
        i = srv.best_index(kind, vid)
        if i is not None:
            srv.prewarm(kind, vid)
            qvid = urllib.parse.quote(vid)
            # Van siempre los 4: el usuario quiere un solo addon con todas las opciones. Stremio en la PC y en la web manda
            # Origin y muestra `label`; la app de Android no lo manda y del subtítulo solo muestra el código de idioma.
            srv.log("Stremio pide subtítulos desde", "Android" if android else "PC o web", "-", (handler.headers.get("User-Agent") or "sin nombre")[:80])
            for key in ("completo", "pinyin", "espanol", "hanzi"):
                name = srv.mode_name(key)
                subs.append({
                    "id": name,
                    "url": f"{handler.base()}/{key}/srt/{kind}/{qvid}/{i}.srt?{srv.srt_query(key)}" + (f"&a={clave}" if clave else ""),
                    "lang": STREMIO_ANDROID_LANGS[srv.idioma()][key] if android else srv.LANG,
                    "label": name,
                })
            start = srv.cfg().get("idioma_tele", STREMIO_START_LANG)
            if android and start and vid.startswith(srv.YT_PREFIX):  # en los videos propios, Chinotri se pone solo
                first = subs[0]
                subs.append({**first, "id": first["id"] + " (arranca solo)", "url": first["url"] + "&solo=1", "lang": start})
        handler.send_json({"subtitles": subs, "cacheMaxAge": 600})
        return True
    return False


def _serialize_video(srv, e, anki_done, anki_pend):
    vid = e["id"]
    vp = srv.yt_video_path(vid)
    ext = os.path.splitext(vp)[1].lower() if vp else ""
    cache_data = srv.read_json(srv.yt_data_path(vid))
    has_subs = bool(cache_data and cache_data.get("v") == srv.DATA_VERSION and cache_data.get("cues"))
    cues_count = len(cache_data.get("cues") or []) if has_subs else 0
    full_id = srv.YT_PREFIX + vid
    estado = e.get("estado") or "en cola"
    return {
        "id": vid,
        "titulo": e.get("titulo") or vid,
        "canal": e.get("canal") or ("Video de tu carpeta" if e.get("local") else ""),
        "duracion": int(e.get("duracion") or 0),
        "estado": estado,
        "estado_texto": srv.YT_STATES.get(estado, estado),
        "progreso": srv._avance.get(vid, 0) if estado == "descargando" else 0,
        "error": srv.yt_error_text(e) if estado == "error" else "",
        "origen": e.get("origen") or "",
        "url": srv.yt_url(e),
        "origen_chino": e.get("origen_chino") or "",
        "local": bool(e.get("local")),
        "agregado": e.get("agregado") or "",
        "has_video": bool(vp),
        "has_subs": has_subs,
        "cues_count": cues_count,
        "thumb_url": srv.yt_thumb(e),
        "video_url": f"/youtube/video/{vid}{ext}" if vp else "",
        "tamano": int(e.get("tamano") or (os.path.getsize(vp) if vp and os.path.exists(vp) else 0)),
        "calidad": int(e.get("calidad") or 0),
        "mejorable": bool(vp and estado == "listo" and 0 < int(e.get("calidad") or 0) < 720 and srv.en_youtube(e)),
        "lineas_es": e.get("lineas_es") or {},
        "anki_estado": "hecho" if full_id in anki_done else ("pendiente" if full_id in anki_pend else ""),
    }


def overview_data(srv, base, is_remote=False):
    db = srv.yt_db()
    anki_done, anki_pend = _anki_done_ids(srv)
    vids = sorted(
        (e for e in db.values() if not e.get("borrado")),
        key=lambda e: e.get("agregado", ""),
        reverse=True,
    )
    conf = srv.cfg()
    folder_display = srv.local_folder()
    if is_remote:  # desde afuera, sin la ruta completa de la PC
        parent, name = os.path.split(folder_display.rstrip("\\/"))
        folder_display = f"Videos\\{name}" if os.path.basename(parent) == "Videos" else name
    return {
        "version": srv.VERSION,
        "base_url": base,
        "local_folder": folder_display,
        "playlist": conf.get("youtube_playlist") or "",
        "colores_tono": bool(conf.get("colores_tono", True)),
        "anki_activo": bool(conf.get("anki", {}).get("activo", True)),
        "seguridad_activa": security_active(srv),
        "stremio_addons": _stremio_addons(srv, base, is_remote),
        "idioma_traduccion": srv.idioma(),
        "ia": srv.ia_estado(),
        "a_tiempo": srv.arreglos.estado(),
        "downloader": downloader_status(),
        "videos": [_serialize_video(srv, e, anki_done, anki_pend) for e in vids],
    }


def video_playback_data(srv, vid, want_en=False):
    e = srv.yt_db().get(vid)
    if not e or e.get("borrado"):
        return None
    anki_done, anki_pend = _anki_done_ids(srv)
    meta = _serialize_video(srv, e, anki_done, anki_pend)
    d = srv.read_json(srv.yt_data_path(vid))
    ready = bool(d and d.get("v") == srv.DATA_VERSION and d.get("cues"))
    cues = []
    has_en = False
    if ready:
        if want_en:
            d = srv.yt_english(vid)
        en_list, en_src_list = english_lines(d)
        has_en = bool(en_list)
        for idx, c in enumerate(d["cues"]):
            cues.append({
                "i": idx,
                "a": int(c.get("a") or 0),
                "b": int(c.get("b") or 0),
                "zh": c.get("zh") or "",
                "py": c.get("py") or "",
                "pyc_html": pyc_to_span_html(c.get("pyc") or "", c.get("py") or ""),
                "es": c.get("es") or "",
                "es_src": c.get("es_src") or "",
                "en": en_list[idx] if has_en else "",
                "en_src": en_src_list[idx] if has_en else "",
            })
    else:
        srv._yt_wake.set()
    return {"video": meta, "ready": ready, "has_en": has_en, "cues": cues}


# ---------------------------------------------------------------- diccionario y vocabulario HSK
def _extract_meanings(srv, hsk_entry, word):
    t = srv.tools()
    ours = srv._norm_num("".join(t["py_num"](word)))
    forms = hsk_entry.get("f") or [{}]
    form = next((f for f in forms if srv._norm_num(f.get("i", {}).get("n", "")) == ours), forms[0])
    meanings = []
    for m in form.get("m", []):
        for g in m.split(";"):
            g = g.strip()
            if g and "variant of" not in g and not g.startswith("CL:") and g not in meanings:
                meanings.append(g)
    return meanings[:4]


def _translate_meanings_cached(srv, meanings_list):
    """Traduce acepciones ingles->espanol reusando cache en memoria para respuestas instantaneas."""
    missing_idx = []
    missing_vals = []
    out = [None] * len(meanings_list)
    with _gloss_lock:
        for i, ms in enumerate(meanings_list):
            key = tuple(ms)
            if not ms:
                out[i] = []
            elif key in _gloss_cache:
                out[i] = list(_gloss_cache[key])
            else:
                missing_idx.append(i)
                missing_vals.append(ms)
    if missing_vals:
        translated = srv.translate_glosses(missing_vals)
        with _gloss_lock:
            for idx, ms, tr in zip(missing_idx, missing_vals, translated):
                _gloss_cache[tuple(ms)] = list(tr)
                out[idx] = list(tr)
    return out


def lookup_chinese(srv, text):
    """Segmenta una frase o palabra china y devuelve pinyin con tonos, HSK y significado."""
    raw = (text or "").strip()[:240]
    if not raw:
        return {"text": "", "tokens": []}
    t = srv.tools()
    hsk = srv.hsk_table()
    simp = t["t2s"].convert(raw)
    words = [w for w in t["jieba"].cut(simp) if w.strip()]

    tokens = []
    en_lists = []
    han_indices = []
    for w in words:
        if not srv.HAN.search(w):
            tokens.append({"hanzi": w, "is_han": False})
            continue
        parts = srv.pinyin_parts(w)
        py_html = srv.render_pinyin(parts, srv.syl_span)
        py_plain = srv.render_pinyin(parts, srv.syl_plain)
        entry = hsk.get(w)
        meanings_en = _extract_meanings(srv, entry, w) if entry else []
        tok = {
            "hanzi": w,
            "is_han": True,
            "pinyin_html": py_html,
            "pinyin_plain": py_plain,
            "nivel": entry["nivel"] if entry else None,
            "significado_en": "; ".join(meanings_en),
            "significado_es": "",
        }
        han_indices.append(len(tokens))
        en_lists.append(meanings_en)
        tokens.append(tok)

    if en_lists:
        es_lists = _translate_meanings_cached(srv, en_lists)
        for ti, es_ms in zip(han_indices, es_lists):
            tokens[ti]["significado_es"] = "; ".join(es_ms)

    return {"text": simp, "tokens": tokens}


def video_vocab_data(srv, vid, hsk_max=6, limit=120, want_en=False):
    """Extrae y cachea las palabras HSK de un video con su frase de ejemplo y minuto exacto."""
    e = srv.yt_db().get(vid)
    if not e or e.get("borrado"):
        return None
    data_path = srv.yt_data_path(vid)
    d = srv.read_json(data_path)
    if not d or d.get("v") != srv.DATA_VERSION or not d.get("cues"):
        return {"video_id": vid, "titulo": e.get("titulo") or vid, "ready": False, "palabras": [], "total": 0}
    if want_en:
        d = srv.yt_english(vid)

    src_mtime = int(os.path.getmtime(data_path)) if os.path.exists(data_path) else 0
    cache_path = os.path.join(srv.CACHE, f"vocab_{vid}_v{srv.DATA_VERSION}.json")

    with _vocab_lock(vid):
        cached = srv.read_json(cache_path)
        if not cached or cached.get("src_mtime") != src_mtime:
            t = srv.tools()
            hsk = srv.hsk_table()
            counts, where = {}, {}
            for ci, c in enumerate(d["cues"]):
                if not c.get("py"):
                    continue
                for w in t["jieba"].cut(c["zh"]):
                    if srv.HAN_WORD.fullmatch(w):
                        counts[w] = counts.get(w, 0) + 1
                        where.setdefault(w, []).append(ci)

            ranked = sorted(
                (hsk[w]["nivel"], hsk[w]["q"], -n, w)
                for w, n in counts.items()
                if w in hsk and hsk[w]["nivel"] <= 9
            )[:180]

            words = []
            glosses = []
            for level, _q, neg_n, w in ranked:
                entry = hsk[w]
                meanings_en = _extract_meanings(srv, entry, w)

                def ex_rank(k):
                    c = d["cues"][k]
                    n_han = sum(1 for ch in c["zh"] if srv.HAN.match(ch))
                    return (c.get("es_src") != "es", not 5 <= n_han <= 25, abs(n_han - 12), k)

                ci = min(where[w], key=ex_rank)
                c = d["cues"][ci]
                ctx_html = html.escape(c["zh"]).replace(html.escape(w), f"<b>{html.escape(w)}</b>", 1)
                words.append({
                    "hanzi": w,
                    "pinyin_html": srv.render_pinyin(srv.pinyin_parts(w), srv.syl_span),
                    "pinyin_plain": srv.render_pinyin(srv.pinyin_parts(w), srv.syl_plain),
                    "nivel": level,
                    "frecuencia": -neg_n,
                    "significado_en": "; ".join(meanings_en),
                    "significado_es": "",
                    "cue_i": ci,
                    "contexto_zh": c["zh"],
                    "contexto_zh_html": ctx_html,
                    "contexto_py_html": srv.render_pinyin(srv.pinyin_parts(c["zh"]), srv.syl_span),
                    "contexto_es": c.get("es") or "",
                    "contexto_en": c.get("en") or "",
                    "es_auto": c.get("es_src") != "es",
                    "en_auto": c.get("en_src") != "en",
                    "tiempo_ms": int(c.get("a") or 0),
                    "tiempo_str": fmt_mmss(c.get("a") or 0),
                })
                glosses.append(meanings_en)

            if glosses:
                es_lists = _translate_meanings_cached(srv, glosses)
                for wd, es_ms in zip(words, es_lists):
                    wd["significado_es"] = "; ".join(es_ms)

            cached = {
                "v": srv.DATA_VERSION,
                "src_mtime": src_mtime,
                "palabras": words,
            }
            srv.write_json(cache_path, cached)

    all_words = [dict(w) for w in (cached.get("palabras") or [])]
    filtered = [w for w in all_words if int(w.get("nivel") or 9) <= hsk_max][:limit]
    counts_by_level = {}
    for w in all_words:
        lv = min(int(w.get("nivel") or 7), 7)
        key = "7+" if lv >= 7 else str(lv)
        counts_by_level[key] = counts_by_level.get(key, 0) + 1
    return {
        "video_id": vid,
        "titulo": e.get("titulo") or vid,
        "ready": True,
        "total": len(all_words),
        "por_nivel": counts_by_level,
        "palabras": filtered,
    }


# ---------------------------------------------------------------- generador .apkg (puro stdlib, sin AGPL)
def _anki_checksum(text):
    plain = re.sub(r"<[^>]+>", "", text or "")
    return int(hashlib.sha1(plain.encode("utf-8")).hexdigest()[:8], 16)


def build_apkg_bytes(deck_name, words, lang="es"):
    """Genera un archivo .apkg valido para Anki Desktop y AnkiDroid usando solo sqlite3 + zipfile."""
    lang = "en" if str(lang).lower() == "en" else "es"
    now_sec = int(time.time())
    now_ms = now_sec * 1000
    mid = int(hashlib.sha1(b"ChinoTV-NoteType-v1").hexdigest()[:12], 16) % (10 ** 12) + 1_600_000_000_000
    did = int(hashlib.sha1(deck_name.encode("utf-8")).hexdigest()[:12], 16) % (10 ** 12) + 1_700_000_000_000

    flds_spec = [
        {"name": fname, "ord": i, "sticky": False, "rtl": False, "font": "Arial", "size": 20, "media": []}
        for i, fname in enumerate(APKG_FIELDS)
    ]
    model = {
        "id": mid,
        "name": "Zimu Subtitler",
        "type": 0,
        "mod": now_sec,
        "usn": -1,
        "sortf": 0,
        "did": did,
        "tmpls": [{
            "name": "Lectura",
            "ord": 0,
            "qfmt": APKG_QFMT,
            "afmt": APKG_AFMT,
            "bqfmt": "",
            "bafmt": "",
            "did": None,
            "bfont": "",
            "bsize": 0,
        }],
        "flds": flds_spec,
        "css": APKG_CSS,
        "latexPre": "\\documentclass[12pt]{article}\n\\special{papersize=3in,5in}\n\\usepackage{amssymb,amsmath}\n\\pagestyle{empty}\n\\setlength{\\parindent}{0in}\n\\begin{document}\n",
        "latexPost": "\\end{document}",
        "latexsvg": False,
        "req": [[0, "all", [0]]],
        "tags": [],
        "vers": [],
    }
    decks = {
        "1": {
            "id": 1, "mod": now_sec, "name": "Default", "usn": 0, "lrnToday": [0, 0], "revToday": [0, 0],
            "newToday": [0, 0], "timeToday": [0, 0], "collapsed": False, "browserCollapsed": False,
            "desc": "", "dyn": 0, "conf": 1, "extendNew": 0, "extendRev": 0,
        },
        str(did): {
            "id": did, "mod": now_sec, "name": deck_name, "usn": -1, "lrnToday": [0, 0], "revToday": [0, 0],
            "newToday": [0, 0], "timeToday": [0, 0], "collapsed": False, "browserCollapsed": False,
            "desc": "Tarjetas generadas por Zimu Subtitler", "dyn": 0, "conf": 1, "extendNew": 0, "extendRev": 0,
        },
    }
    dconf = {
        "1": {
            "id": 1, "mod": 0, "name": "Default", "usn": 0, "maxTaken": 60, "autoplay": True, "timer": 0,
            "replayq": True,
            "new": {"bury": False, "delays": [1, 10], "initialFactor": 2500, "ints": [1, 4, 0], "order": 1, "perDay": 20},
            "rev": {"bury": False, "ease4": 1.3, "ivlFct": 1.0, "maxIvl": 36500, "perDay": 200, "hardFactor": 1.2},
            "lapse": {"delays": [10], "leechAction": 1, "leechFails": 8, "minInt": 1, "mult": 0.0},
        }
    }
    conf = {
        "activeDecks": [did], "curDeck": did, "curModel": mid, "addToCur": True, "collapseTime": 1200,
        "dueCounts": True, "estTimes": True, "newSpread": 0, "nextPos": len(words) + 1,
        "sortBackwards": False, "sortType": "noteFld", "timeLim": 0,
    }

    with tempfile.NamedTemporaryFile(prefix="chinotv_apkg_", suffix=".anki2", delete=False) as tf:
        db_path = tf.name
    try:
        conn = sqlite3.connect(db_path)
        try:
            conn.executescript("""
                CREATE TABLE col (
                    id integer primary key, crt integer not null, mod integer not null, scm integer not null,
                    ver integer not null, dty integer not null, usn integer not null, ls integer not null,
                    conf text not null, models text not null, decks text not null, dconf text not null, tags text not null
                );
                CREATE TABLE notes (
                    id integer primary key, guid text not null, mid integer not null, mod integer not null,
                    usn integer not null, tags text not null, flds text not null, sfld text not null,
                    csum integer not null, flags integer not null, data text not null
                );
                CREATE TABLE cards (
                    id integer primary key, nid integer not null, did integer not null, ord integer not null,
                    mod integer not null, usn integer not null, type integer not null, queue integer not null,
                    due integer not null, ivl integer not null, factor integer not null, reps integer not null,
                    lapses integer not null, left integer not null, odue integer not null, odid integer not null,
                    flags integer not null, data text not null
                );
                CREATE TABLE revlog (
                    id integer primary key, cid integer not null, usn integer not null, ease integer not null,
                    ivl integer not null, lastIvl integer not null, factor integer not null, time integer not null,
                    type integer not null
                );
                CREATE TABLE graves (usn integer not null, oid integer not null, type integer not null);
                CREATE INDEX ix_notes_usn ON notes (usn);
                CREATE INDEX ix_cards_usn ON cards (usn);
                CREATE INDEX ix_revlog_usn ON revlog (usn);
                CREATE INDEX ix_cards_nid ON cards (nid);
                CREATE INDEX ix_cards_sched ON cards (did, queue, due);
                CREATE INDEX ix_revlog_cid ON revlog (cid);
                CREATE INDEX ix_notes_csum ON notes (csum);
            """)
            conn.execute(
                "INSERT INTO col VALUES (1,?,?,?,?,0,0,0,?,?,?,?,?)",
                (
                    now_sec, now_ms, now_ms, 11,
                    json.dumps(conf, ensure_ascii=False),
                    json.dumps({str(mid): model}, ensure_ascii=False),
                    json.dumps(decks, ensure_ascii=False),
                    json.dumps(dconf, ensure_ascii=False),
                    "{}",
                ),
            )
            for idx, w in enumerate(words):
                nid = now_ms + idx + 1
                cid = now_ms + idx + 100_000
                hanzi = w.get("hanzi") or ""
                en = html.escape(w.get("significado_en") or "")
                es = html.escape(w.get("significado_es") or "")
                if lang == "en":
                    meaning_html = (en or es) + (f'<div class="en">{es}</div>' if en and es else "")
                    ctx_tr = html.escape(w.get("contexto_en") or w.get("contexto_es") or "")
                    if ctx_tr and w.get("en_auto"):
                        ctx_tr += ' <span class="mt">(machine translation)</span>'
                else:
                    meaning_html = (es or en) + (f'<div class="en">{en}</div>' if en and es else "")
                    ctx_tr = html.escape(w.get("contexto_es") or w.get("contexto_en") or "")
                    if ctx_tr and w.get("es_auto"):
                        ctx_tr += ' <span class="mt">(traducción automática)</span>'
                lv = int(w.get("nivel") or 0)
                hsk_label = "HSK 7-9" if lv >= 7 else (f"HSK {lv}" if lv else "")
                fuente = html.escape(f"{deck_name} · {w.get('tiempo_str') or ''}".strip(" ·"))
                fields = [
                    html.escape(hanzi),
                    w.get("pinyin_html") or html.escape(w.get("pinyin_plain") or ""),
                    meaning_html,
                    hsk_label,
                    w.get("contexto_zh_html") or html.escape(w.get("contexto_zh") or ""),
                    w.get("contexto_py_html") or "",
                    ctx_tr,
                    fuente,
                ]
                flds = "\x1f".join(fields)
                guid = hashlib.sha1(f"{deck_name}|{hanzi}".encode("utf-8")).hexdigest()[:10]
                tags = f" chino_tv {'HSK' + ('7-9' if lv >= 7 else str(lv)) if lv else ''} ".replace("  ", " ")
                conn.execute(
                    "INSERT INTO notes VALUES (?,?,?,?,?,?,?,?,?,0,'')",
                    (nid, guid, mid, now_sec, -1, tags, flds, hanzi, _anki_checksum(hanzi)),
                )
                conn.execute(
                    "INSERT INTO cards VALUES (?,?,?,0,?,-1,0,0,?,0,0,0,0,0,0,0,0,'')",
                    (cid, nid, did, now_sec, idx + 1),
                )
            conn.commit()
        finally:
            conn.close()

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.write(db_path, "collection.anki2")
            zf.writestr("media", "{}")
        return buf.getvalue()
    finally:
        try:
            os.unlink(db_path)
        except OSError:
            pass


# ---------------------------------------------------------------- despacho HTTP (GET y POST)
def _serve_asset(handler, filename, ctype, extra_headers=None):
    fpath = os.path.join(WEB_DIR, filename)
    if not os.path.isfile(fpath):
        return handler.send(404, '{"error":"asset not found"}')
    with open(fpath, "rb") as f:
        data = f.read()
    handler.send_response(200)
    handler.send_header("Content-Type", ctype)
    handler.send_header("Cache-Control", "no-cache")
    if extra_headers:
        for k, v in extra_headers.items():
            handler.send_header(k, v)
    handler._cors()
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    if not handler.head_only:
        handler.wfile.write(data)


def _read_json_body(handler):
    length = int(handler.headers.get("Content-Length") or 0)
    if length <= 0 or length > 200_000:
        return {}
    raw = handler.rfile.read(length)
    return json.loads(raw.decode("utf-8", "replace"))


def _send_download(handler, data, filename, ctype):
    raw = data.encode("utf-8") if isinstance(data, str) else data
    handler.send_response(200)
    handler.send_header("Content-Type", ctype)
    handler.send_header("Content-Disposition", content_disposition(filename))
    handler._cors()
    handler.send_header("Content-Length", str(len(raw)))
    handler.end_headers()
    if not handler.head_only:
        handler.wfile.write(raw)


def _send_file_download(handler, path, filename, ctype):
    size = os.path.getsize(path)
    handler.send_response(200)
    handler.send_header("Content-Type", ctype)
    handler.send_header("Content-Disposition", content_disposition(filename))
    handler.send_header("Content-Length", str(size))
    handler._cors()
    handler.end_headers()
    if handler.head_only:
        return
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            try:
                handler.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                break


def handle_get(handler, srv, path):
    """Atiende /app/*, /youtube/ (UI unificada) y /api/web/*. Devuelve True si manejo la ruta."""
    parsed = urllib.parse.urlsplit(handler.path)
    query = urllib.parse.parse_qs(parsed.query)

    if path in ("/", "/app", "/app/", "/youtube", "/youtube/"):
        _serve_asset(handler, "index.html", "text/html; charset=utf-8")
        return True
    if path == "/instalar":
        handler.send(200, _stremio_install_page(srv, handler.base(), is_remote_request(handler)), "text/html; charset=utf-8")
        return True
    if path.startswith("/stremio/"):
        return _handle_stremio_allinone(handler, srv, path)
    if path == "/pair":
        seg = _security_cfg(srv)
        cand = (query.get("k") or [""])[0].strip()
        if security_active(srv) and not _token_matches(cand, seg):
            handler.send(401, '{"error":"Código QR vencido o inválido."}')
            return True
        secret = seg.get("secreto_sesion") or ""
        if not secret:
            secret = ensure_auto_pairing_security(srv.DATOS, active=bool(seg.get("activa")))["secreto_sesion"]
        tok = _sign_session(secret, SESSION_REMEMBER_SEC)
        is_https = (handler.headers.get("X-Forwarded-Proto") or "").lower() == "https"
        parts = [f"{SESSION_COOKIE}={tok}", "Path=/", "HttpOnly", "SameSite=Lax", f"Max-Age={SESSION_REMEMBER_SEC}"]
        if is_https:
            parts.append("Secure")
        handler.send_response(302)
        handler.send_header("Set-Cookie", "; ".join(parts))
        handler.send_header("Location", "/app/")
        handler.send_header("Content-Length", "0")
        handler.end_headers()
        return True
    if path == "/app/styles.css":
        _serve_asset(handler, "styles.css", "text/css; charset=utf-8")
        return True
    if path == "/app/app.js":
        _serve_asset(handler, "app.js", "application/javascript; charset=utf-8")
        return True
    if path == "/app/offline.js":
        _serve_asset(handler, "offline.js", "application/javascript; charset=utf-8")
        return True
    if path == "/app/mandarin-dict.json":
        _serve_asset(handler, "mandarin-dict.json", "application/json; charset=utf-8")
        return True
    if path == "/app/sw.js":
        _serve_asset(handler, "sw.js", "application/javascript; charset=utf-8", {"Service-Worker-Allowed": "/"})
        return True

    if path == "/api/web/auth/status":
        ok, via = check_auth(handler, srv)
        handler.send_json({
            "active": security_active(srv),
            "authenticated": ok,
            "con_clave": bool(_security_cfg(srv).get("clave_hash")),  # si no, solo se entra escaneando el QR
            "via": via,
            "is_remote": is_remote_request(handler),
        })
        return True

    if path == "/api/web/local/pairing-token":
        if is_remote_request(handler):
            handler.send(403, '{"error":"Solo disponible desde esta PC"}')
            return True
        seg = ensure_auto_pairing_security(srv.DATOS, active=True)
        if hasattr(srv, "_cfg") and isinstance(srv._cfg, dict):
            srv._cfg["mtime"] = -1.0
        handler.send_json({"ok": True, "token": seg["token_stremio"], "tele": seg["clave_tele"]})
        return True

    if path == "/api/web/a-tiempo":
        handler.send_json(srv.arreglos.estado())
        return True
    if path == "/api/web/overview":
        handler.send_json(overview_data(srv, handler.base(), is_remote=is_remote_request(handler)))
        return True

    if path == "/api/web/lookup":
        text = (query.get("text") or [""])[0]
        handler.send_json(lookup_chinese(srv, text))
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})", path)
    if m:
        want_en = (query.get("lang") or ["es"])[0].lower() == "en"
        res = video_playback_data(srv, m.group(1), want_en=want_en)
        if not res:
            handler.send(404, '{"error":"Video no encontrado"}')
        else:
            handler.send_json(res)
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/en", path)
    if m:
        vid = m.group(1)
        d = srv.read_json(srv.yt_data_path(vid))
        if not d or d.get("v") != srv.DATA_VERSION or not d.get("cues"):
            handler.send(404, '{"error":"Subtítulos todavía no listos"}')
            return True
        en_list, en_src = english_lines(srv.yt_english(vid))
        handler.send_json({"video_id": vid, "ready": True, "en": en_list or [], "src": en_src or []})
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/vocab", path)
    if m:
        try:
            hsk_max = max(1, min(9, int((query.get("hsk_max") or ["6"])[0])))
        except ValueError:
            hsk_max = 6
        want_en = (query.get("lang") or ["es"])[0].lower() == "en"
        res = video_vocab_data(srv, m.group(1), hsk_max=hsk_max, want_en=want_en)
        if not res:
            handler.send(404, '{"error":"Video no encontrado"}')
        else:
            handler.send_json(res)
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/download/mp4", path)
    if m:
        vid = m.group(1)
        vp = srv.yt_video_path(vid)
        e = srv.yt_db().get(vid) or {}
        if not vp or not os.path.isfile(vp):
            handler.send(404, '{"error":"Archivo de video no disponible"}')
            return True
        ext = os.path.splitext(vp)[1].lower() or ".mp4"
        fname = safe_filename(e.get("titulo") or vid, fallback=vid) + ext
        _send_file_download(handler, vp, fname, srv.LOCAL_TYPES.get(ext, "video/mp4"))
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/download/srt", path)
    if m:
        vid = m.group(1)
        mode_key = (query.get("mode") or ["completo"])[0]
        if mode_key == "trad":
            mode_key = "espanol"
        if mode_key not in srv.MODES:
            mode_key = "completo"
        lang = "en" if (query.get("lang") or ["es"])[0].lower() == "en" else "es"
        colores = (query.get("colores") or ["1"])[0] != "0"
        d = srv.read_json(srv.yt_data_path(vid))
        e = srv.yt_db().get(vid) or {}
        if not d or d.get("v") != srv.DATA_VERSION or not d.get("cues"):
            handler.send(404, '{"error":"Subtítulos todavía no listos"}')
            return True
        mode = srv.MODES[mode_key]
        if lang == "en" and mode["es"]:
            d = srv.yt_english(vid)
        blocks = []
        for idx, c in enumerate(d["cues"]):
            lines = [c["zh"]]
            if mode["py"] and c.get("py"):
                lines.append(c["pyc"] if colores else c["py"])
            if mode["es"] and c.get(lang):
                lines.append(c[lang])
            blocks.append(f"{idx + 1}\n{srv.fmt_time(c['a'])} --> {srv.fmt_time(c['b'])}\n" + "\n".join(lines) + "\n")
        srt_text = "\n".join(blocks)
        lang_tag = f".{lang}" if mode["es"] else ""
        fname = f"{safe_filename(e.get('titulo') or vid, fallback=vid)}.{mode_key}{lang_tag}.srt"
        _send_download(handler, srt_text, fname, "application/x-subrip; charset=utf-8")
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/download/apkg", path)
    if m:
        vid = m.group(1)
        lang = "en" if (query.get("lang") or ["es"])[0].lower() == "en" else "es"
        try:
            hsk_max = max(1, min(9, int((query.get("hsk_max") or ["6"])[0])))
        except ValueError:
            hsk_max = 6
        try:
            limit = max(1, min(150, int((query.get("limit") or ["60"])[0])))
        except ValueError:
            limit = 60
        vocab = video_vocab_data(srv, vid, hsk_max=hsk_max, limit=limit, want_en=(lang == "en"))
        if not vocab or not vocab.get("ready") or not vocab.get("palabras"):
            handler.send(404, '{"error":"No hay tarjetas HSK disponibles para este video"}')
            return True
        titulo = vocab["titulo"]
        deck_name = f"Zimu Subtitler::{safe_filename(titulo, fallback=vid, max_len=55)}"
        apkg = build_apkg_bytes(deck_name, vocab["palabras"], lang=lang)
        fname = f"{safe_filename(titulo, fallback=vid, max_len=60)} - HSK ({lang.upper()}).apkg"
        _send_download(handler, apkg, fname, "application/octet-stream")
        return True

    return False


def handle_post(handler, srv, path):
    """Atiende POST /api/web/*. Devuelve True si manejo la ruta."""
    if not path.startswith("/api/web/"):
        return False

    try:
        body = _read_json_body(handler)
    except Exception:
        handler.send(400, '{"error":"JSON inválido"}')
        return True

    if path == "/api/web/auth/login":
        ip = _client_key(handler)
        if _rate_limited(ip):
            handler.send(429, '{"error":"Demasiados intentos fallidos. Esperá 5 minutos y probá de nuevo."}')
            return True
        if not security_active(srv):
            handler.send_json({"ok": True, "via": "open"})
            return True
        pwd = str(body.get("password") or "")
        remember = bool(body.get("remember", True))
        seg = _security_cfg(srv)
        if not verify_password(pwd, seg):
            _record_login_fail(ip)
            handler.send(401, '{"error":"Clave incorrecta."}')
            return True
        _clear_login_fails(ip)
        secret = seg.get("secreto_sesion") or ""
        if not secret:
            secret = set_security_enabled(srv.DATOS, True)["secreto_sesion"]
        ttl = SESSION_REMEMBER_SEC if remember else SESSION_SHORT_SEC
        tok = _sign_session(secret, ttl)
        is_https = (handler.headers.get("X-Forwarded-Proto") or "").lower() == "https"
        parts = [f"{SESSION_COOKIE}={tok}", "Path=/", "HttpOnly", "SameSite=Lax"]
        if remember:
            parts.append(f"Max-Age={SESSION_REMEMBER_SEC}")
        if is_https:
            parts.append("Secure")
        _send_json_with_cookie(handler, {"ok": True, "via": "cookie"}, "; ".join(parts))
        return True

    if path == "/api/web/auth/logout":
        _send_json_with_cookie(
            handler,
            {"ok": True},
            f"{SESSION_COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0",
        )
        return True

    if path == "/api/web/local/pairing-token":
        if is_remote_request(handler):
            handler.send(403, '{"error":"Solo disponible desde esta PC"}')
            return True
        seg = ensure_auto_pairing_security(srv.DATOS, active=True)
        if hasattr(srv, "_cfg") and isinstance(srv._cfg, dict):
            srv._cfg["mtime"] = -1.0
        handler.send_json({"ok": True, "token": seg["token_stremio"], "tele": seg["clave_tele"]})
        return True

    if path == "/api/web/local/renew-key":
        if is_remote_request(handler):
            handler.send(403, '{"error":"Solo disponible desde esta PC"}')
            return True
        seg = renew_access_keys(srv.DATOS)
        if hasattr(srv, "_cfg") and isinstance(srv._cfg, dict):
            srv._cfg["mtime"] = -1.0
        handler.send_json({"ok": True, "token": seg["token_stremio"]})
        return True

    if path == "/api/web/pair":
        seg = _security_cfg(srv)
        cand = str(body.get("token") or body.get("k") or _header_token_from(handler) or "").strip()
        if security_active(srv) and not _token_matches(cand, seg):
            handler.send(401, '{"error":"Código QR vencido o inválido. Escaneá de nuevo desde tu PC."}')
            return True
        secret = seg.get("secreto_sesion") or ""
        if not secret:
            secret = ensure_auto_pairing_security(srv.DATOS, active=bool(seg.get("activa")))["secreto_sesion"]
        tok = _sign_session(secret, SESSION_REMEMBER_SEC)
        is_https = (handler.headers.get("X-Forwarded-Proto") or "").lower() == "https"
        parts = [f"{SESSION_COOKIE}={tok}", "Path=/", "HttpOnly", "SameSite=Lax", f"Max-Age={SESSION_REMEMBER_SEC}"]
        if is_https:
            parts.append("Secure")
        _send_json_with_cookie(
            handler,
            {
                "ok": True,
                "via": "token",
                "overview": overview_data(srv, handler.base(), is_remote=is_remote_request(handler)),
            },
            "; ".join(parts),
        )
        return True

    if path == "/api/web/add":
        raw_url = str(body.get("url") or "").strip()
        if not raw_url:
            handler.send(400, '{"error":"Pegá primero un enlace de YouTube o de Bilibili."}')
            return True
        if BILIBILI.search(raw_url):  # lo baja el propio addon: no hace falta cuenta
            ids, added = srv.agregar_enlaces(raw_url)
            if ids:
                handler.send_json({"ok": True, "via": "addon", "added": added, "total_ids": len(ids)})
            else:
                handler.send(400, '{"error":"Ese enlace de Bilibili no es de un video. Abrí el video y copiá su enlace."}')
            return True
        m_url = re.search(r"https?://\S+", raw_url)
        clean_url = m_url.group(0) if m_url else raw_url
        ids = srv.yt_parse_ids(raw_url)
        if not re.match(r"^https?://", clean_url, re.I) and ids:
            clean_url = f"https://www.youtube.com/watch?v={ids[0]}"

        # Si el descargador local (descargador/) esta corriendo, delegar ahi (usa 1080p + _descargando\)
        if re.match(r"^https?://", clean_url, re.I) and downloader_base_url():
            dl_payload = {
                "url": clean_url,
                "output_dir": srv.local_folder(),
                "quality": str(body.get("quality") or "Full HD 1080p (MP4 - Recomendado)"),
                "no_playlist": bool(body.get("no_playlist", True)),
                "sub_es": bool(body.get("sub_es", True)),
                "sub_en": bool(body.get("sub_en", True)),
                "sub_zh": bool(body.get("sub_zh", True)),
                "sub_auto": bool(body.get("sub_auto", True)),
            }
            if body.get("cookie_mode"):
                dl_payload["cookie_mode"] = str(body["cookie_mode"])
            res = downloader_post("/api/download", dl_payload)
            if res is not None:
                code, data = res
                if 200 <= code < 300:
                    handler.send_json({"ok": True, "via": "descargador", "job": data.get("job")})
                else:
                    handler.send(code, json.dumps({"error": data.get("error") or "Error en el descargador"}, ensure_ascii=False))
                return True

        # Respaldo: cola normal del addon (sin cookies)
        if not ids:
            handler.send(400, '{"error":"No reconocí un enlace válido de YouTube o de Bilibili."}')
            return True
        added = [v for v in ids if srv.yt_add(v, origen="web")]
        handler.send_json({
            "ok": True,
            "via": "addon",
            "added": added,
            "total_ids": len(ids),
            "tip": "El descargador local no está abierto; lo agregué por el addon. Si YouTube pide verificación, abrí descargador\\Iniciar-Servidor-Movil.bat en tu PC.",
        })
        return True

    if path == "/api/web/improve":  # bajar de nuevo, en 1080p, un video que quedo en baja calidad
        e = srv.yt_db().get(str(body.get("id") or "")) or {}
        if not e or e.get("borrado") or not srv.en_youtube(e):
            handler.send(404, '{"error":"Ese video no está en YouTube."}')
            return True
        # sin subtitulos: quedan los que ya tiene. El video nuevo reemplaza al anterior recien cuando termino de bajar
        res = downloader_post("/api/download", {
            "url": f"https://www.youtube.com/watch?v={e['id']}", "output_dir": srv.local_folder(), "no_playlist": True,
            "quality": "Full HD 1080p (MP4 - Recomendado)", "sub_es": False, "sub_en": False, "sub_zh": False, "sub_auto": False,
        })
        if res is None:
            handler.send(409, '{"error":"El descargador HD está apagado. Prendelo desde Zimu Subtitler en tu PC."}')
        elif 200 <= res[0] < 300:
            handler.send_json({"ok": True, "job": res[1].get("job")})
        else:
            handler.send(res[0], json.dumps({"error": res[1].get("error") or "Error en el descargador"}, ensure_ascii=False))
        return True

    if path == "/api/web/sync":
        raw_items = body.get("videos")
        if not isinstance(raw_items, list):
            raw_items = []
        auto_download = bool(body.get("auto_download", True))
        quality = str(body.get("quality") or "Full HD 1080p (MP4 - Recomendado)")
        db = srv.yt_db()
        dl_st = downloader_status()
        dl_active_ids = set()
        if dl_st.get("available"):
            cur = dl_st.get("current") or {}
            if cur.get("url"):
                dl_active_ids.update(srv.yt_parse_ids(str(cur.get("url"))))
            for q in dl_st.get("queue") or []:
                if isinstance(q, dict) and q.get("url"):
                    dl_active_ids.update(srv.yt_parse_ids(str(q.get("url"))))

        already_on_pc = []
        queued_on_pc = []
        seen_req = set()
        use_dl = bool(downloader_base_url())

        for item in raw_items[:50]:
            vid = ""
            url = ""
            if isinstance(item, dict):
                vid = str(item.get("id") or "").strip()
                url = str(item.get("url") or "").strip()
            elif isinstance(item, str):
                s = item.strip()
                if srv.YT_ID.match(s):
                    vid = s
                else:
                    url = s
            if not vid and url:
                parsed_ids = srv.yt_parse_ids(url)
                vid = parsed_ids[0] if parsed_ids else ""
            if not vid or not srv.YT_ID.match(vid) or vid in seen_req:
                continue
            seen_req.add(vid)

            existing = db.get(vid)
            if (existing and not existing.get("borrado")) or (vid in dl_active_ids):
                already_on_pc.append(vid)
                continue

            if not auto_download or len(queued_on_pc) >= 10:
                continue

            yt_url = f"https://www.youtube.com/watch?v={vid}"
            if use_dl:
                res = downloader_post("/api/download", {
                    "url": yt_url,
                    "output_dir": srv.local_folder(),
                    "quality": quality,
                    "no_playlist": True,
                    "sub_es": True,
                    "sub_en": True,
                    "sub_zh": True,
                    "sub_auto": True,
                })
                if res is not None and 200 <= res[0] < 300:
                    queued_on_pc.append(vid)
                    dl_active_ids.add(vid)
                    continue
            if srv.yt_add(vid, origen="android"):
                queued_on_pc.append(vid)

        handler.send_json({
            "ok": True,
            "queued_on_pc": queued_on_pc,
            "already_on_pc": already_on_pc,
            "overview": overview_data(srv, handler.base(), is_remote=is_remote_request(handler)),
        })
        return True

    if path == "/api/web/downloader/cancel":
        res = downloader_post("/api/cancel")
        if res is None:
            handler.send(404, '{"error":"El descargador local no está abierto."}')
        else:
            code, data = res
            handler.send(code, json.dumps(data, ensure_ascii=False))
        return True

    if path == "/api/web/downloader/queue/remove":
        res = downloader_post("/api/queue/remove", {"id": str(body.get("id") or "")})
        if res is None:
            handler.send(404, '{"error":"El descargador local no está abierto."}')
        else:
            code, data = res
            handler.send(code, json.dumps(data, ensure_ascii=False))
        return True

    if path == "/api/web/videos/delete":
        vid = str(body.get("id") or "").strip()
        if not srv.YT_ID.match(vid):
            handler.send(400, '{"error":"ID de video inválido."}')
            return True
        srv.yt_delete(vid)
        handler.send_json({"ok": True})
        return True

    if path == "/api/web/settings":  # el idioma de la traduccion en la tele y la traduccion con IA
        cambios = {}
        if body.get("idioma_traduccion") in ("es", "en"):
            cambios["idioma_traduccion"] = body["idioma_traduccion"]
        if isinstance(body.get("traductor_ia"), bool):
            cambios["traductor_ia"] = body["traductor_ia"]
        if cambios:
            srv.guardar_ajustes(cambios)
        handler.send_json({"ok": True, "idioma_traduccion": srv.idioma(), "ia": srv.ia_estado()})
        return True

    if path in ("/api/web/realdebrid/conectar", "/api/web/realdebrid/desconectar"):
        try:
            estado = getattr(srv.arreglos.rd, path.rsplit("/", 1)[1])()
        except (OSError, ValueError, KeyError) as e:
            srv.log("RealDebrid:", type(e).__name__)
            handler.send(502, '{"error":"RealDebrid no contesta. Probá en un rato."}')
            return True
        handler.send_json({"ok": True, "realdebrid": estado})
        return True

    if path == "/api/web/playlist":
        url = str(body.get("playlist") or "").strip()
        if url and not re.search(r"[?&]list=[A-Za-z0-9_-]+", url):
            handler.send(400, '{"error":"Ese enlace no parece una playlist de YouTube."}')
            return True
        conf_path = os.path.join(srv.DATOS, "config.json")
        conf = srv.read_json(conf_path) or {}
        conf["youtube_playlist"] = url
        srv.write_json(conf_path, conf)
        srv._yt_wake.set()
        handler.send_json({"ok": True, "playlist": url})
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/anki", path)
    if m:
        vid = m.group(1)
        e = srv.yt_db().get(vid)
        if not e or e.get("borrado"):
            handler.send(404, '{"error":"Video no encontrado"}')
            return True
        if not srv.cfg()["anki"]["activo"]:
            handler.send(400, '{"error":"La sincronización automática con Anki está desactivada en config.json."}')
            return True
        srv.anki_enqueue("movie", srv.YT_PREFIX + vid, 0)
        handler.send_json({"ok": True, "mensaje": "Anotado para agregar a tu Anki (se escribe cuando cierres Anki)."})
        return True

    handler.send(404, '{"error":"Ruta no encontrada"}')
    return True


def handle_share(handler, srv, query):
    """Atiende /youtube/compartir (Android Compartir -> Zimu Subtitler): delega al descargador local si esta abierto."""
    text = " ".join((query.get(k) or [""])[0] for k in ("url", "text", "title")).strip()
    m_url = re.search(r"https?://\S+", text)
    bili = BILIBILI.search(text)
    ids = [] if bili else srv.yt_parse_ids(text)
    if (m_url or ids) and not bili and downloader_base_url():
        url = m_url.group(0) if m_url else f"https://www.youtube.com/watch?v={ids[0]}"
        res = downloader_post("/api/download", {
            "url": url,
            "output_dir": srv.local_folder(),
            "quality": "Full HD 1080p (MP4 - Recomendado)",
            "no_playlist": True,
            "sub_es": True,
            "sub_en": True,
            "sub_zh": True,
            "sub_auto": True,
        })
        if res is not None and 200 <= res[0] < 300:
            return handler.redirect("/youtube/?ok=" + urllib.parse.quote("Descargando en tu PC en HD con los 3 subtítulos."))
    ids, added = srv.agregar_enlaces(text, "compartido")
    msg = (
        "Agregado. Va a aparecer acá y en Stremio." if added else
        "Ese video ya estaba en la lista." if ids else
        "No encontré un video de YouTube ni de Bilibili en lo que compartiste."
    )
    return handler.redirect("/youtube/?ok=" + urllib.parse.quote(msg))
