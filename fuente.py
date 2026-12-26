"""
Encuentra y lee, desde esta PC, el mismo video que se esta mirando en Stremio: en la cuenta de RealDebrid del usuario o, sin eso, lo que
Stremio este bajando por torrent en algun equipo de la casa. Lee solo los pedazos que hacen falta y no guarda nada.
Lo usa arreglo.py, para poner los subtitulos a tiempo.
"""
import base64
import collections
import ctypes
import ipaddress
import json
import os
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor

import requests

SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)


# ---------------------------------------------------------------- de texto a palabras
# Escrituras sin espacios, o que cada uno separa distinto (el coreano): se comparan letra por letra
SEGUIDAS = re.compile(r"[぀-ヿ㐀-鿿가-힣฀-๿຀-໿က-႟ក-៿]")
PALABRA = re.compile(r"[^\W_]+")


def palabras(texto):
    """"¡Hola, José!" -> ["hola", "jose"]; "你好" -> ["你", "好"]."""
    t = unicodedata.normalize("NFD", texto.lower())
    t = unicodedata.normalize("NFC", "".join(c for c in t if unicodedata.category(c) != "Mn"))
    out = []
    for p in PALABRA.findall(t):
        out += list(p) if SEGUIDAS.search(p) else [p]
    return out


# ---------------------------------------------------------------- leer el video
RED = ["-rw_timeout", "20000000", "-reconnect", "1", "-reconnect_streamed", "1", "-reconnect_delay_max", "4"]


def _red(url):
    return RED if url.startswith("http") else []


def _programa(nombre):
    return shutil.which(nombre) or nombre


def ficha(url, espera=40):
    """Que trae el archivo: {"dura", "bytes", "audio": [{"pista", "lengua", "titulo", "comun"}], "texto": [...]}"""
    p = subprocess.run([_programa("ffprobe"), "-v", "error", *_red(url), "-show_entries",
                        "format=duration,size:stream=index,codec_type,codec_name:stream_tags=language,title:stream_disposition=default,forced,comment",
                        "-of", "json", url], capture_output=True, timeout=espera, creationflags=SIN_VENTANA)
    d = json.loads(p.stdout.decode("utf-8", "replace") or "{}")
    if not d.get("format"):
        raise RuntimeError("no pude abrir el video: " + p.stderr.decode("utf-8", "replace").replace(url, "...")[-200:].strip())
    out = {"dura": float(d["format"].get("duration") or 0), "bytes": int(d["format"].get("size") or 0), "audio": [], "texto": []}
    for s in d.get("streams", []):
        tags, disp = s.get("tags") or {}, s.get("disposition") or {}
        una = {"pista": s["index"], "lengua": (tags.get("language") or "und").lower()[:3], "titulo": tags.get("title") or "",
               "comun": bool(disp.get("default")), "tipo": s.get("codec_name") or ""}
        if s.get("codec_type") == "audio":
            una["comentario"] = bool(disp.get("comment")) or bool(re.search(r"comment|coment|descri|audio ?desc", una["titulo"], re.I))
            out["audio"].append(una)
        elif s.get("codec_type") == "subtitle" and una["tipo"] in ("subrip", "ass", "ssa", "mov_text", "webvtt", "text"):
            una["forzado"] = bool(disp.get("forced")) or bool(re.search(r"forced|forzad|sign", una["titulo"], re.I))
            out["texto"].append(una)
    return out


def pedazo(url, desde, largo, audio, texto=None, espera=120, ritmo=None, parar=None):
    """Unos segundos del video: (sonido en 16 kHz, subtitulo que trae adentro, en srt y con los tiempos del video). audio, texto: que
    pistas. Se corta apenas llega el sonido: la linea de subtitulo que sigue puede estar varios minutos mas adelante. ritmo: como
    mucho, tantas veces mas rapido que lo que dura (para no sacarle internet al que mira). parar: un Event, para dejar de leer."""
    import numpy as np

    hasta, tmp = ["-to", f"{desde + largo:.3f}", "-flush_packets", "1"], None
    cmd = [_programa("ffmpeg"), "-nostdin", "-v", "error", *_red(url), "-copyts", "-start_at_zero",
           "-ss", f"{desde:.3f}", "-i", url,
           "-map", f"0:{audio}", *hasta, "-ac", "1", "-ar", "16000", "-f", "s16le", "pipe:1"]
    if texto is not None:
        fd, tmp = tempfile.mkstemp(suffix=".srt")
        os.close(fd)
        cmd += ["-map", f"0:{texto}", *hasta, "-f", "srt", "-y", tmp]
    pide, partes, junto = int((largo - 0.2) * 16000) * 2, [], 0  # el ultimo pedacito a veces no llega
    with tempfile.TemporaryFile() as quejas:
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=quejas, creationflags=SIN_VENTANA)
        freno, t0 = threading.Timer(espera, p.kill), time.time()
        freno.start()
        try:
            while junto < pide:
                x = p.stdout.read(min(1 << 16, pide - junto))
                if not x or (parar and parar.is_set()):
                    break
                partes.append(x)
                junto += len(x)
                if ritmo:  # si nadie le saca el sonido, ffmpeg deja de leer. Su propio freno (-readrate) en Windows no pasa de 1,3
                    time.sleep(max(0.0, junto / 32000 / ritmo - (time.time() - t0)))
            try:
                p.wait(1)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait(10)
            if not junto and not (parar and parar.is_set()):
                quejas.seek(0)
                raise RuntimeError("no pude leer el video: " + quejas.read().decode("utf-8", "replace").replace(url, "...")[-200:].strip())
            crudo = ""
            if tmp:
                with open(tmp, encoding="utf-8", errors="replace") as f:
                    crudo = f.read()
        finally:
            freno.cancel()
            p.stdout.close()
            if tmp:
                os.remove(tmp)
    return np.frombuffer(b"".join(partes)[:junto // 2 * 2], np.int16).astype(np.float32) / 32768, crudo


# ---------------------------------------------------------------- encontrar el video que se esta mirando
Pedido = collections.namedtuple("Pedido", "kind vid nombre bytes")  # nombre y bytes del archivo: lo que cuenta Stremio, si lo cuenta


def nombre_simple(nombre):
    """"Carpeta/Peli.2010.1080p.mkv" -> "peli 2010 1080p"."""
    n = re.split(r"[\\/]", nombre or "")[-1]
    return " ".join(palabras(re.sub(r"\.(mkv|mp4|avi|m4v|m2ts|ts|mov|webm|wmv)$", "", n, flags=re.I)))


def es_el_mismo(p, nombre, bytes_):
    """Dos versiones de una pelicula pueden llamarse igual: si se sabe el tamano, tiene que ser identico."""
    if p.bytes and bytes_:
        return p.bytes == bytes_
    return bool(nombre_simple(p.nombre)) and nombre_simple(p.nombre) == nombre_simple(nombre)


def parece_ser(p, titulo, nombre):
    """Cuando Stremio no dice el archivo: por el titulo y el numero de capitulo."""
    n, t = nombre_simple(nombre).split(), nombre_simple(titulo).split()
    if not t or not all(x in n for x in t):
        return False
    m = re.fullmatch(r"tt\d+:(\d+):(\d+)", p.vid)
    return not m or bool(re.search(rf"(?<!\d)(?:s0*{m[1]}[ ._-]*e0*{m[2]}|0*{m[1]}x0*{m[2]})(?!\d)", nombre, re.I))


class _Blob(ctypes.Structure):
    _fields_ = [("largo", ctypes.c_ulong), ("datos", ctypes.POINTER(ctypes.c_char))]


def cifrar(datos, abrir=False):
    """Con la cuenta de Windows: el archivo copiado a otra PC, o leido por otro usuario, no sirve."""
    if os.name != "nt":
        return datos
    c, k = ctypes.WinDLL("crypt32", use_last_error=True), ctypes.WinDLL("kernel32")
    k.LocalFree.argtypes = [ctypes.c_void_p]
    entra, sale = _Blob(len(datos), ctypes.create_string_buffer(datos, len(datos))), _Blob()
    if not (c.CryptUnprotectData if abrir else c.CryptProtectData)(ctypes.byref(entra), None, None, None, None, 1, ctypes.byref(sale)):
        raise OSError("Windows no pudo " + ("abrir" if abrir else "guardar") + " la conexion con RealDebrid")
    try:
        return ctypes.string_at(sale.datos, sale.largo)
    finally:
        k.LocalFree(ctypes.cast(sale.datos, ctypes.c_void_p))


class RealDebrid:
    """La cuenta de RealDebrid del usuario, para leer el mismo archivo que esta mirando. Se conecta con un codigo que el usuario
    aprueba en la pagina de RealDebrid (https://api.real-debrid.com/, "Authentication for opensource apps"): no hay clave que copiar,
    y se corta desde cualquiera de los dos lados. Sus reglas prohiben leer desde un servidor y compartir la cuenta: lee solo esta PC,
    y solo si el que mira esta en la misma conexion (ver misma_conexion)."""
    URL = "https://api.real-debrid.com"
    APP = "X245A4XAIBGVM"  # la que RealDebrid publica para los programas de codigo abierto

    def __init__(self, archivo, log=print):
        self.archivo, self.log = archivo, log
        self._candado, self._disco, self._vuelta = threading.Lock(), threading.Lock(), 0  # la vuelta cambia al conectar, cancelar o desconectar
        self._esperando, self._aviso, self._datos, self.al_conectar = None, "", None, lambda: None
        try:
            with open(archivo, encoding="utf-8") as f:
                self._datos = json.loads(cifrar(base64.b64decode(json.load(f)["cifrado"]), abrir=True))
        except FileNotFoundError:
            pass
        except (OSError, ValueError, KeyError) as e:
            log("RealDebrid: hay que conectarlo de nuevo:", repr(e))

    def conectado(self):
        return bool(self._datos)

    def estado(self):
        e = self._esperando
        return {"conectado": self.conectado(), "aviso": self._aviso, **({"codigo": e["codigo"], "enlace": e["enlace"]} if e else {})}

    def _guardar(self, datos, vuelta=0):
        with self._disco:
            if datos is None:
                self._datos = None
                if os.path.exists(self.archivo):
                    os.remove(self.archivo)
            elif vuelta == self._vuelta:  # si no, cancelo o desconecto mientras RealDebrid contestaba
                with open(self.archivo + ".tmp", "w", encoding="utf-8") as f:
                    json.dump({"cifrado": base64.b64encode(cifrar(json.dumps(datos).encode())).decode()}, f)
                os.replace(self.archivo + ".tmp", self.archivo)
                self._datos = datos

    # ---- conectar
    def conectar(self):
        """Pide un codigo y espera, de fondo, a que el usuario lo apruebe."""
        r = requests.get(self.URL + "/oauth/v2/device/code", params={"client_id": self.APP, "new_credentials": "yes"}, timeout=20)
        r.raise_for_status()
        d = r.json()
        enlace = d.get("direct_verification_url") or ""  # ya trae el codigo puesto
        if not enlace.startswith("https://real-debrid.com/"):
            enlace = "https://real-debrid.com/device"
        self._vuelta += 1
        self._aviso, self._esperando = "", {"codigo": d["user_code"], "enlace": enlace}
        threading.Thread(target=self._esperar, daemon=True,
                         args=(d["device_code"], float(d.get("interval") or 5), time.time() + int(d.get("expires_in") or 600), self._vuelta)).start()
        return self.estado()

    def _esperar(self, aparato, cada, vence, vuelta):
        while time.time() < vence:
            time.sleep(cada)
            if vuelta != self._vuelta:  # pidio otro codigo o cancelo
                return
            try:
                r = requests.get(self.URL + "/oauth/v2/device/credentials", params={"client_id": self.APP, "code": aparato}, timeout=20)
                c = r.json() if r.ok else {}
                if c.get("client_secret"):
                    self._pedir_token(c["client_id"], c["client_secret"], aparato, vuelta)
                    if vuelta != self._vuelta:
                        return
                    self._esperando = None
                    self.log("RealDebrid: conectado")
                    return self.al_conectar()
            except (requests.RequestException, ValueError, KeyError) as e:
                self.log("RealDebrid: sigo esperando:", type(e).__name__)
        if vuelta == self._vuelta:
            self._esperando, self._aviso = None, "vencido"

    def _pedir_token(self, cliente, secreto, codigo, vuelta):
        r = requests.post(self.URL + "/oauth/v2/token", timeout=20, data={"client_id": cliente, "client_secret": secreto, "code": codigo,
                                                                          "grant_type": "http://oauth.net/grant_type/device/1.0"})
        r.raise_for_status()
        t = r.json()
        self._guardar({"cliente": cliente, "secreto": secreto, "token": t["access_token"], "renovar": t["refresh_token"],
                       "vence": time.time() + int(t["expires_in"])}, vuelta)

    def desconectar(self):
        self._vuelta += 1
        self._esperando, self._aviso = None, ""
        if self._datos:
            try:
                self._api("GET", "/disable_access_token")
            except (OSError, ValueError):
                pass
            self._guardar(None)
        return self.estado()

    # ---- usar
    def _api(self, metodo, ruta, **que):
        for otra_vez in (False, True):
            with self._candado:
                vuelta, d = self._vuelta, self._datos
                if d and (otra_vez or d["vence"] < time.time() + 300):
                    try:
                        self._pedir_token(d["cliente"], d["secreto"], d["renovar"], vuelta)
                    except requests.HTTPError as e:
                        if e.response.status_code in (400, 401, 403):  # el usuario lo corto desde RealDebrid
                            self._guardar(None)
                            self._aviso = "cortado"
                        raise
                    d = self._datos
            if not d:
                raise OSError("RealDebrid no esta conectado")
            r = requests.request(metodo, self.URL + "/rest/1.0" + ruta, headers={"Authorization": "Bearer " + d["token"]}, timeout=20, **que)
            if r.status_code != 401:
                break
        if not r.ok:
            raise OSError(f"RealDebrid contesto {r.status_code} en {ruta.split('/')[1]}: {r.text[:120]!r}")
        return r.json() if r.content else None

    def buscar(self, p, titulo=""):
        """El enlace para leer el archivo de este pedido, o None. Los addons de Stremio lo generan con la misma cuenta al darle play,
        asi que suele estar entre lo ultimo que se bajo; si no, entre los torrents."""
        ultimas = self._api("GET", "/downloads", params={"limit": 100}) or []
        for d in ultimas:
            if d.get("download") and es_el_mismo(p, d.get("filename"), d.get("filesize")):
                return d["download"]
        if not p.nombre and not p.bytes:
            d = next((d for d in ultimas[:10] if d.get("download") and parece_ser(p, titulo, d.get("filename") or "")), None)
            return d and d["download"]
        torrents = [t for t in self._api("GET", "/torrents", params={"limit": 100}) or [] if t.get("status") == "downloaded" and t.get("links")]
        uno = next((t for t in torrents if len(t["links"]) == 1 and es_el_mismo(p, t.get("filename"), t.get("bytes"))), None)
        if uno:
            return self._abrir(uno["links"][0])
        clave = nombre_simple(titulo).split()
        for t in [t for t in torrents if len(t["links"]) > 1 and all(x in nombre_simple(t.get("filename")).split() for x in clave)][:4]:
            elegidos = [f for f in (self._api("GET", f"/torrents/info/{t['id']}") or {}).get("files", []) if f.get("selected")]
            k = next((k for k, f in enumerate(elegidos) if es_el_mismo(p, f.get("path"), f.get("bytes"))), None)
            if k is not None and len(elegidos) == len(t["links"]):  # hay un enlace por archivo, en el mismo orden
                return self._abrir(t["links"][k])
        return None

    def _abrir(self, enlace):
        return (self._api("POST", "/unrestrict/link", data={"link": enlace}) or {}).get("download")


# ---- el torrent que esta bajando Stremio (sin RealDebrid)
PUERTO_STREMIO = 11470
_vistos = {"cuando": 0.0, "equipos": []}


def mi_red():
    """La direccion de esta PC en la red de la casa, o None. No manda nada: solo mira por donde saldria."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))
            ip = ipaddress.ip_address(s.getsockname()[0])
        except OSError:
            return None
    return ip if ip.is_private and not ip.is_loopback else None


def equipos_con_stremio(de_nuevo=600):
    """Los equipos de la casa que tienen Stremio abierto (la tele, por ejemplo), empezando por esta PC."""
    if time.time() - _vistos["cuando"] > de_nuevo:
        ip = mi_red()
        otros = [str(x) for x in ipaddress.ip_network(f"{ip}/24", strict=False).hosts() if x != ip] if ip else []

        def abierto(x):
            try:
                socket.create_connection((x, PUERTO_STREMIO), 0.7).close()
                return x
            except OSError:
                return None

        with ThreadPoolExecutor(64) as h:
            _vistos.update(cuando=time.time(), equipos=[x for x in h.map(abierto, ["127.0.0.1", *otros]) if x])
    return _vistos["equipos"]


def buscar_torrent(p, titulo=""):
    """El enlace para leer lo que Stremio esta bajando por torrent, o None."""
    for equipo in equipos_con_stremio():
        try:
            base = f"http://{equipo}:{PUERTO_STREMIO}"
            todo = requests.get(base + "/stats.json", timeout=4).json()
        except (requests.RequestException, ValueError):
            continue
        for hash_, t in todo.items() if isinstance(todo, dict) else ():
            if not re.fullmatch(r"[0-9a-fA-F]{40}", hash_) or not isinstance(t, dict):
                continue
            for k, f in enumerate(t.get("files") or []):
                nombre = f.get("name") or f.get("path") or ""
                if es_el_mismo(p, nombre, f.get("length")) or (not p.nombre and not p.bytes and parece_ser(p, titulo, nombre)):
                    return f"{base}/{hash_}/{k}"
    return None


# ---- ¿el que mira esta en la misma conexion que esta PC?
_salida = {"cuando": 0.0, "ips": []}


def mis_direcciones():
    """Con que direcciones sale esta PC a internet."""
    if time.time() - _salida["cuando"] > 900:
        def una(donde):
            try:
                return re.search(r"^ip=(\S+)$", requests.get(f"https://{donde}/cdn-cgi/trace", timeout=6).text, re.M)[1]
            except (requests.RequestException, TypeError):
                return None

        with ThreadPoolExecutor(2) as h:
            ips = [x for x in h.map(una, ("1.1.1.1", "[2606:4700:4700::1111]")) if x]
        if ips:
            _salida.update(cuando=time.time(), ips=ips)
        return ips
    return _salida["ips"]


def misma_conexion(ip):
    """RealDebrid suspende las cuentas que se usan desde dos lugares a la vez: si el que mira no esta en casa, la PC no lee.  ip: la
    del que pidio el subtitulo ("" si fue desde esta misma PC)."""
    if not ip:
        return True
    try:
        el, mias = ipaddress.ip_address(ip), [ipaddress.ip_address(x) for x in mis_direcciones()]
    except ValueError:
        return False
    if el.is_loopback or (el.is_private and mi_red() and el in ipaddress.ip_network(f"{mi_red()}/24", strict=False)):
        return True
    return any(el == x if el.version == 4 else el.version == x.version and el in ipaddress.ip_network(f"{x}/64", strict=False) for x in mias)
