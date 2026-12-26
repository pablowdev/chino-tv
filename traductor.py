"""
El traductor con inteligencia artificial de Zimu Subtitler.

Traduce los subtitulos en la propia PC: es gratis, no pide cuenta y el texto no sale a internet. Este archivo se ocupa de:
  - elegir el modelo que puede correr en esta PC y bajarlo solo, una vez (si se corta, sigue donde quedo);
  - prenderlo cuando hay algo para traducir y apagarlo al terminar, para no ocupar la placa de video;
  - traducir de a tandas, con lo que se dijo antes como contexto, y devolver un renglon por cada renglon.
Que subtitulos se traducen y donde se guardan lo decide server.py.

Prueba a mano:  venv\\Scripts\\python.exe traductor.py <carpeta de modelos> [es|en]  < renglones.txt
"""
import ctypes
import hashlib
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import requests

GB = 1024 ** 3
# El programa que hace andar los modelos (llama.cpp, licencia MIT). Usa cualquier placa de video por Vulkan, o el procesador.
MOTOR = {
    "carpeta": "motor-b13368",
    "url": "https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-win-vulkan-x64.zip",
    "sha256": "77549767d85ad0fa04d8c5823394baad7b24ee032e2f444b065c65d51e125a07",
}
# De mejor a peor. Los dos estan hechos solo para traducir (licencia Apache 2.0): asi salen mejor que uno general del mismo tamano.
# `placa` y `memoria`: lo que hace falta para que ande bien, en GB. Como se eligieron: docs/PROYECTO.md, "Traduccion con IA".
MODELOS = {
    "grande": {
        "nombre": "Index-Translate-9B",
        "archivo": "Index-Translate-9B.Q4_K_M.gguf",
        "url": "https://huggingface.co/IndexTeam/Index-Translate-9B-GGUF/resolve/645939fbab839a656f1bc39975a872bc8ad749f8/Index-Translate-9B.Q4_K_M.gguf",
        "bytes": 5780090304,
        "sha256": "9cc6758b0007f4cbf42ea3400768cbff91ae74ef8d640e467158348426d33713",
        "placa": 5.5, "memoria": 12,
    },
    "chico": {
        "nombre": "Hy-MT3-1.8B",
        "archivo": "Hy-MT3-1.8B-Q4_K_M.gguf",
        "url": "https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/resolve/02969629feae5b30a9c084179517a5de188f8862/Hy-MT3-1.8B-Q4_K_M.gguf",
        "bytes": 1348432160,
        "sha256": "bae6e591103654ff43ef0de7d1492f6e6df1f955505f6bb2cc52e86fc399a942",
        "placa": 0, "memoria": 7,
    },
}
IDIOMAS = {"es": "拉丁美洲西班牙语（口语；不要用西班牙本土的说法，如 vale、tío、guay、vosotros）", "en": "英语（口语）"}
TANDA = 15  # renglones por pedido: con mas se pierde alguno, con menos falta contexto
TRAMO = 4  # tandas seguidas que hace cada uno de los que traducen a la vez
ANTES = 6  # renglones ya traducidos que se le muestran, para que siga con los mismos nombres y tiempos verbales
A_LA_VEZ = 3  # pedidos juntos: la placa rinde el doble que de a uno, y con mas no gana nada
CONTEXTO = 4608

HAN = re.compile(r"[㐀-鿿]")


def memoria_de_video():
    """GB propios de la mejor placa de video. Las integradas al procesador no tienen."""
    mejor = 0
    try:
        import winreg

        base = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
        for n in range(16):
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, f"{base}\\{n:04d}") as k:
                    v = winreg.QueryValueEx(k, "HardwareInformation.qwMemorySize")[0]
                    mejor = max(mejor, int.from_bytes(v, "little") if isinstance(v, bytes) else int(v))
            except OSError:
                continue
    except ImportError:
        pass
    return mejor / GB


def memoria():
    """GB de memoria de la PC."""
    class Estado(ctypes.Structure):
        _fields_ = [("largo", ctypes.c_ulong), ("uso", ctypes.c_ulong)] + [(f"m{i}", ctypes.c_ulonglong) for i in range(7)]

    try:
        e = Estado()
        e.largo = ctypes.sizeof(e)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(e))
        return e.m0 / GB
    except (AttributeError, OSError):
        return 0


def elegir(placa=None, ram=None):
    """El mejor modelo que anda bien en esta PC, o None si conviene quedarse con el traductor basico."""
    placa = memoria_de_video() if placa is None else placa
    ram = memoria() if ram is None else ram
    return next((k for k, m in MODELOS.items() if placa >= m["placa"] and ram >= m["memoria"]), None)


def conexion_medida():
    """True si Windows tiene marcada la conexion como de uso medido (datos del celular, por ejemplo)."""
    ps = ("[void][Windows.Networking.Connectivity.NetworkInformation,Windows.Networking.Connectivity,ContentType=WindowsRuntime];"
          "[Windows.Networking.Connectivity.NetworkInformation]::GetInternetConnectionProfile().GetConnectionCost().NetworkCostType")
    try:
        p = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=40, creationflags=SIN_VENTANA)
        return p.stdout.strip() in ("Fixed", "Variable")
    except (OSError, subprocess.SubprocessError):
        return False


SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)
SIN_APURO = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)  # que la PC se pueda seguir usando mientras traduce


def con_bateria():
    """True si es una notebook desenchufada: traducir es trabajo pesado y puede esperar."""
    if os.name != "nt":
        return False
    b = ctypes.create_string_buffer(12)  # SYSTEM_POWER_STATUS: el primer byte dice si esta enchufada (0 = no)
    return bool(ctypes.windll.kernel32.GetSystemPowerStatus(b)) and b.raw[0] == 0


def _atar(proc):
    """Que el motor se cierre si se cierra Zimu Subtitler, aunque sea de golpe: suelto dejaria ocupada la placa de video."""
    class Basico(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("limites", ctypes.c_uint32), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t),
                    ("e", ctypes.c_uint32), ("f", ctypes.c_size_t), ("g", ctypes.c_uint32), ("h", ctypes.c_uint32)]

    class Extendido(ctypes.Structure):
        _fields_ = [("basico", Basico), ("io", ctypes.c_uint64 * 6), ("m", ctypes.c_size_t * 4)]

    try:
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateJobObjectW.restype = ctypes.c_void_p
        trabajo = ctypes.c_void_p(k.CreateJobObjectW(None, None))
        datos = Extendido()
        datos.basico.limites = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        k.SetInformationJobObject(trabajo, 9, ctypes.byref(datos), ctypes.sizeof(datos))
        k.AssignProcessToJobObject(trabajo, ctypes.c_void_p(int(proc._handle)))
        return trabajo  # mientras alguien lo guarde, sigue abierto
    except (AttributeError, OSError):
        return None


class Pausa(Exception):
    """Se corto porque lo pidieron, no por un error."""


class NoArranca(Exception):
    """El problema es de esta PC (la placa, el antivirus), no de lo que se estaba traduciendo."""


def bajar(url, destino, sha256, avance=lambda hecho, total: None, seguir=lambda: True, bytes_=0, suave=0.0):
    """Baja un archivo grande: sigue donde habia quedado y lo da por bueno solo si es identico al publicado.
    `suave`: cuanto descansa despues de cada pedazo, para dejarle conexion a lo demas (0,5 = usa dos tercios)."""
    parcial = destino + ".parte"
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    ya = os.path.getsize(parcial) if os.path.exists(parcial) else 0
    if not (bytes_ and ya == bytes_):
        with requests.get(url, headers={"Range": f"bytes={ya}-"} if ya else {}, stream=True, timeout=(20, 60)) as r:
            if r.status_code == 416:  # lo que habia no corresponde a este archivo
                os.remove(parcial)
                raise OSError("la parte bajada no servia: empiezo de nuevo")
            r.raise_for_status()
            if r.status_code != 206:
                ya = 0
            total = ya + int(r.headers.get("Content-Length") or 0)
            if bytes_ and total != bytes_:
                raise OSError(f"el archivo publicado mide {total} y no {bytes_}")
            with open(parcial, "ab" if ya else "wb") as f:
                t = time.time()
                for pedazo in r.iter_content(1 << 20):
                    f.write(pedazo)
                    ya += len(pedazo)
                    avance(ya, total)
                    if not seguir():
                        raise Pausa()
                    if suave:
                        time.sleep(min(2.0, (time.time() - t) * suave))
                    t = time.time()
            if ya < total:
                raise OSError("se corto la conexion")
    huella = hashlib.sha256()
    with open(parcial, "rb") as f:
        for pedazo in iter(lambda: f.read(1 << 22), b""):
            huella.update(pedazo)
    if huella.hexdigest() != sha256:
        os.remove(parcial)
        raise OSError("el archivo llego mal: lo bajo de nuevo")
    os.replace(parcial, destino)


class Traductor:
    def __init__(self, carpeta, log=print, modelo=None):
        self.carpeta, self.log = carpeta, log
        self._modelo = modelo  # None: el que elija esta PC
        self._proc = self._trabajo = None
        self._url = self._clave = ""
        self._no_hasta = 0.0
        self.bajada = {}  # {"hecho", "total"} mientras baja

    # ---------------------------------------------------------------- que modelo y si esta
    @property
    def modelo(self):
        if self._modelo is None:
            self._modelo = elegir() or ""
        return MODELOS.get(self._modelo)

    @property
    def motor(self):
        return os.path.join(self.carpeta, MOTOR["carpeta"], "llama-server.exe")

    def archivo(self):
        return os.path.join(self.carpeta, self.modelo["archivo"]) if self.modelo else ""

    def listo(self):
        """Si esta bajado y se puede usar ahora."""
        return bool(self.bajado() and time.time() > self._no_hasta)

    def bajado(self):
        f = self.archivo()
        return bool(f and os.path.exists(self.motor) and os.path.exists(f) and os.path.getsize(f) == self.modelo["bytes"])

    def falta_lugar(self):
        """GB que faltan en el disco para bajarlo dejando 5 libres (0 si entra)."""
        os.makedirs(self.carpeta, exist_ok=True)
        parcial = self.archivo() + ".parte"
        resto = self.modelo["bytes"] - (os.path.getsize(parcial) if os.path.exists(parcial) else 0)
        return max(0.0, (resto + 5 * GB - shutil.disk_usage(self.carpeta).free) / GB)

    def preparar(self, seguir=lambda: True, suave=0.5):
        """Baja lo que falte. Devuelve True si quedo todo; si se corta, lanza el error y la proxima vez sigue donde quedo."""
        if not self.modelo:
            return False
        try:
            if not os.path.exists(self.motor):
                zip_, dest = os.path.join(self.carpeta, "motor.zip"), os.path.dirname(self.motor)
                bajar(MOTOR["url"], zip_, MOTOR["sha256"], seguir=seguir)
                shutil.rmtree(dest + ".tmp", ignore_errors=True)
                with zipfile.ZipFile(zip_) as z:
                    z.extractall(dest + ".tmp")
                shutil.rmtree(dest, ignore_errors=True)
                os.replace(dest + ".tmp", dest)
                os.remove(zip_)
            if not self.bajado():
                m = self.modelo
                avance = lambda hecho, total: self.bajada.update(hecho=hecho, total=total)
                bajar(m["url"], self.archivo(), m["sha256"], avance, seguir, m["bytes"], suave)
            return self.bajado()
        except Pausa:
            return False
        finally:
            self.bajada = {}

    # ---------------------------------------------------------------- prenderlo y apagarlo
    def abierto(self):
        p = self._proc
        return p is not None and p.poll() is None

    def abrir(self):
        """Prende el motor con el modelo cargado (unos segundos). El motor reparte solo entre la placa y el procesador."""
        if self.abierto():
            return
        chico = self._modelo == "chico"
        for extra in ([], ["--device", "none"]) if chico else ([],):  # si la placa no deja, el chico anda igual en el procesador
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                puerto = s.getsockname()[1]
            self._clave, self._url = secrets.token_urlsafe(24), f"http://127.0.0.1:{puerto}"
            args = [self.motor, "-m", self.archivo(), "-c", str(CONTEXTO), "-np", str(A_LA_VEZ), "-kvu", "-ub", "256", "-fa", "on",
                    "-ctk", "q8_0", "-ctv", "q8_0", "-fitt", "400", "--host", "127.0.0.1", "--port", str(puerto), "--jinja",
                    "--no-webui", "--offline", "--log-file", os.path.join(self.carpeta, "motor.log"), *extra]
            t0 = time.time()
            p = self._proc = subprocess.Popen(args, cwd=os.path.dirname(self.motor), env={**os.environ, "LLAMA_API_KEY": self._clave},
                                              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                              creationflags=SIN_VENTANA | SIN_APURO)
            self._trabajo = _atar(p)
            while p.poll() is None and time.time() - t0 < 240:
                try:
                    if requests.get(self._url + "/health", timeout=3).ok:
                        self.log(f"Traductor con IA: {self.modelo['nombre']} listo en {time.time() - t0:.0f}s"
                                 + (" (sin la placa de video)" if extra else ""))
                        return
                except requests.RequestException:
                    pass
                time.sleep(0.3)
            if self._proc is not p:  # lo cerraron mientras arrancaba
                raise Pausa()
            self.cerrar()
        if chico:
            self._no_hasta = time.time() + 6 * 3600
        else:
            self._modelo = "chico"
        raise NoArranca("ver motor.log" + ("" if chico else "; pruebo con el modelo chico"))

    def cerrar(self):
        """Lo apaga ya, aunque este traduciendo: el que estaba esperando la respuesta recibe Pausa."""
        p, self._proc = self._proc, None
        if p is not None:
            try:
                p.kill()
                p.wait(15)
            except (OSError, subprocess.SubprocessError):
                pass

    # ---------------------------------------------------------------- traducir
    def _pedir(self, texto, maximo):
        p = self._proc
        try:
            r = requests.post(self._url + "/v1/chat/completions", timeout=(10, 600), headers={"Authorization": "Bearer " + self._clave},
                              json={"messages": [{"role": "user", "content": texto}], "temperature": 0, "max_tokens": maximo,
                                    "chat_template_kwargs": {"enable_thinking": False}})
        except requests.RequestException:
            if p is not None and self._proc is not p:
                raise Pausa()
            raise
        return r.json()["choices"][0]["message"]["content"] or "" if r.ok else ""  # no le entro esta tanda: se pide de nuevo en partes

    def _nombres(self, palabras, destino, titulo):
        """{nombre chino: como escribirlo}, para que cada persona se llame siempre igual. Van en un solo pedido, asi todos salen en el
        mismo estilo; lo que no es un nombre (童子军, "boy scouts") se descarta o queda bien traducido igual."""
        if self._modelo != "grande" or not palabras:  # con el chico no esta probado
            return {}
        palabras = palabras[:60]
        r = separar(self._pedir(armar([(z, "") for z in palabras], destino, titulo), 60 + 20 * len(palabras)), len(palabras))
        return {z: CONFUNDE.get(z, t.rstrip(".")) for z, t in zip(palabras, r) if z in CONFUNDE or es_nombre(t)}

    def _tanda(self, filas, destino, titulo, antes, nombres):
        """filas: [(texto, ingles o "")]; antes: [(texto, traduccion o "")]. Devuelve las traducciones; "" donde no sirvio."""
        r = separar(self._pedir(armar(filas, destino, titulo, antes, nombres), 60 + sum(12 + 4 * len(z) for z, _ in filas)), len(filas))
        if len(filas) > 1 and not r[-1]:  # contesto uno menos: junto dos ("Not" / "yet.") y los que siguen tienen la frase del de al lado
            return [""] * len(filas)
        return [revisar(z, t) for (z, _), t in zip(filas, r)]

    def traducir(self, textos, destino, titulo="", ingles=None, cuales=None, ya=None, hecho=lambda i, t: None, seguir=lambda: True, nombres=()):
        """Traduce los renglones `cuales` (todos si no se dice) y avisa cada uno con hecho(posicion, traduccion), desde el principio
        hacia el final. ingles: lo mismo dicho en ingles por una persona, donde haya: ayuda a entender. ya: {posicion: traduccion} de
        los que no hace falta traducir, para el contexto. nombres: los de persona que se repiten. Lo que no salga bien no se avisa.
        Devuelve cuantos tradujo."""
        cuales = [i for i in (range(len(textos)) if cuales is None else cuales) if textos[i].strip()]
        listos = dict(ya or {})
        tandas = [cuales[k:k + TANDA] for k in range(0, len(cuales), TANDA)]

        def pasar(idx, n):
            """Una tanda; lo que falte se pide de nuevo en tandas mas chicas."""
            antes = [(textos[j], listos.get(j, "")) for j in range(max(0, idx[0] - ANTES), idx[0]) if textos[j].strip()]
            faltan = []
            for i, t in zip(idx, self._tanda([(textos[i], (ingles[i] if ingles else "") or "") for i in idx], destino, titulo, antes, fijos)):
                if t:
                    listos[i] = t
                    hecho(i, t)
                else:
                    faltan.append(i)
            if faltan and n > 1:
                n = max(1, n // 4)
                for k in range(0, len(faltan), n):
                    pasar(faltan[k:k + n], n)

        def tramo(grupo):  # tandas seguidas: cada una ve como quedo la anterior
            for idx in grupo:
                if not seguir():
                    return
                pasar(idx, TANDA)

        self.abrir()
        fijos = self._nombres(list(nombres), destino, titulo)
        with ThreadPoolExecutor(A_LA_VEZ) as p:
            list(p.map(tramo, [tandas[k:k + TRAMO] for k in range(0, len(tandas), TRAMO)]))
        return sum(i in listos for i in cuales)


CONFUNDE = {"蒋中正": "Chiang Kai-shek"}  # es su otro nombre: la IA escribia el de su hijo


def es_nombre(t):
    """"Eddie Peng" si, "bisabuelo" no."""
    return 2 <= len(t.split()) <= 4 and all(w[0].isupper() for w in t.split())


def armar(filas, destino, titulo="", antes=(), nombres=None):
    """El pedido, en chino porque asi lo entrenaron. Los numeros son para saber cual es cual a la vuelta."""
    partes = ["【背景信息】"]
    fijos = [f"{z} = {t}" for z, t in (nombres or {}).items() if any(z in f or z[1:] in f for f, _ in filas)]  # tambien sin el apellido
    if fijos:
        partes.append("人名写法（只在确实是人名时使用，前后保持一致）：" + "；".join(fijos))
    partes.append("视频字幕" + (f"，标题：{titulo}" if titulo else ""))
    if antes:
        partes += ["前文及译文："] + [f"{z} → {t}" if t else z for z, t in antes]
    if any(e for _, e in filas):
        partes += ["对应的英文字幕（供参考）："] + [f"[{k}] {e}" for k, (_, e) in enumerate(filas, 1) if e]
    partes += ["", f"请结合背景信息将以下字幕翻译为{IDIOMAS[destino]}，保留每行开头的编号，每个编号一行，只输出译文。", "", "【待翻译文本】"]
    return "\n".join(partes + [f"[{k}] {z}" for k, (z, _) in enumerate(filas, 1)])


def separar(respuesta, n):
    """De la respuesta "[1] ... [2] ..." a una lista de n textos ("" el que falte)."""
    respuesta = re.sub(r"<(pot|think)>.*?(</\1>|$)", "", respuesta, flags=re.S)  # a veces piensa en voz alta
    out, ultimo = {}, 0
    for linea in respuesta.split("\n"):
        m = re.match(r"\s*\[(\d+)\]\s*(.*)", linea)
        if m and int(m[1]) not in out:
            ultimo = int(m[1])
            out[ultimo] = m[2].strip()
        elif not m and ultimo and linea.strip():
            out[ultimo] = f"{out[ultimo]} {linea.strip()}".strip()
    return [out.get(k, "") for k in range(1, n + 1)]


COMILLAS = re.compile(r'^["“«](.*)["”»][.,]?$')
RAYA = re.compile(r"^[-–—]\s*")


def revisar(original, texto):
    """Arregla detalles y descarta lo que no es una traduccion."""
    t = re.sub(r"\s+", " ", texto).strip()
    if not RAYA.match(original):  # cuando alguien cuenta lo que dijo otro, agrega rayas y comillas que en el original no estan
        t = RAYA.sub("", t)
    m = COMILLAS.match(t)
    if m and not re.search(r"[“”\"「」『』《》]", original) and '"' not in m[1]:
        t = m[1].strip()
    t = re.sub(r"([!?…])\.$", r"\1", t)
    if HAN.search(t) or len(t) > 40 + 9 * len(original) or re.search(r"</?\w+>|\[\d+\]", t):
        return ""
    return t


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
    tr = Traductor(sys.argv[1])
    renglones = [x.rstrip("\n") for x in sys.stdin]
    try:
        tr.traducir(renglones, (sys.argv[2:] or ["es"])[0], hecho=lambda i, t: print(f"{renglones[i]}  ->  {t}", flush=True))
    finally:
        tr.cerrar()
