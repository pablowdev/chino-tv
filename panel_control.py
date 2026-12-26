"""
Zimu Subtitler — Panel de Control único para Windows.

Centraliza todo en una ventana simple:
- Estado en vivo de Zimu Subtitler (127.0.0.1:7010) y del descargador HD local (127.0.0.1:8766).
- Configuración rápida: navegador para YouTube y carpeta de videos.
- Código QR instantáneo para vincular el celular sin escribir claves ni botones extra.
"""
import argparse
import ctypes
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import tkinter as tk
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import actualizador  # noqa: E402
import qr_simple  # noqa: E402
import tray_helper  # noqa: E402
import web_app  # noqa: E402

DATOS = Path(os.environ.get("CHINOTV_DATOS") or str(HERE))
ADDON_PORT = int(os.environ.get("PORT", "7010"))
DL_PORT = int(os.environ.get("CHINOTV_DL_PORT", "8766"))

TRANSLATION_LANGS = {"Español": "es", "Inglés": "en"}
COOKIE_LABELS = [
    "Firefox (sesión del navegador)",
    "Chrome (sesión del navegador)",
    "Edge (sesión del navegador)",
    "Brave (sesión del navegador)",
    "Ninguna (por defecto)",
]

BG = "#0b0f17"
CARD = "#121824"
CARD_2 = "#182132"
BORDER = "#243045"
TEXT = "#f3f6fc"
MUTED = "#93a1b8"
ACCENT = "#e5484d"
ACCENT_HOVER = "#f0555a"
GREEN = "#3fb950"
AMBER = "#e3b341"
BLUE = "#58a6ff"

TRYCF_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com", re.I)
TUNNEL_CONTROL_RE = re.compile(r"metrics server on (127\.0\.0\.1:\d+)", re.I)
TUNNEL_CHECK_S = 30
TUNNEL_DEAD_CHECKS = 4  # revisiones seguidas sin conexion, con internet andando, para darlo por perdido
TUNNEL_RETRY_S = (10, 30, 60, 300)
UPDATE_FIRST_S = 60  # la primera busqueda de versiones nuevas espera a que termine de arrancar todo
UPDATE_EVERY_S = 2 * 3600
UPDATE_RETRY_S = 15 * 60  # si no se pudo buscar: sin internet, por ejemplo
UPDATE_IDLE_S = 5 * 60  # con la ventana abierta, cuanto tiene que llevar la PC sin tocar para actualizar
FIXED_MAX_FAILURES = 3  # avisos fallidos a la direccion fija antes de ofrecer la del tunel, que cambia
WM_CLOSE = 0x0010
SW_RESTORE = 9
OLD_NAME = "Chino TV"  # hasta la 2.12.1. Los identificadores siguen siendo los de siempre: si cambian, no se actualizan las apps ya instaladas
APP_ID = "ChinoTV.ControlPanel.App"
APP_NAMES_KEY = "Software\\Classes\\AppUserModelId\\"
PANEL_MUTEX_NAME = "Local\\ChinoTV_ControlPanel_SingleInstance"
_MUTEX_HANDLE = None


def set_app_user_model_id() -> None:
    """Le dice a Windows que esto es Zimu Subtitler: ícono propio en la barra de tareas y nombre en las notificaciones."""
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
        register_app_name(APP_ID)
    except Exception:
        pass


def register_app_name(app_id: str) -> None:
    """Sin este nombre anotado, Windows encabeza las notificaciones con el identificador («ChinoTV.ControlPanel.App»)."""
    import winreg

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, APP_NAMES_KEY + app_id) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, "Zimu Subtitler")
        winreg.SetValueEx(key, "IconUri", 0, winreg.REG_SZ, str(HERE / "instalador" / "chino-tv.ico"))


def adopt_new_name(uninstall_key: str = actualizador.REG_UNINSTALL, folders: list[Path] | None = None) -> bool:
    """En una app instalada cuando se llamaba Chino TV, el nombre nuevo en sus accesos directos y en la lista de programas de Windows."""
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, uninstall_key, 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as key:
            if Path(winreg.QueryValueEx(key, "InstallLocation")[0]) != HERE or winreg.QueryValueEx(key, "DisplayName")[0] != OLD_NAME:
                return False
            if folders is None:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as shell:
                    folders = [Path(os.path.expandvars(winreg.QueryValueEx(shell, n)[0])) for n in ("Desktop", "Programs")]
            for folder in folders:
                old, new = folder / f"{OLD_NAME}.lnk", folder / "Zimu Subtitler.lnk"
                if old.is_file() and not new.exists():
                    old.rename(new)
            for value in ("DisplayName", "Publisher"):
                winreg.SetValueEx(key, value, 0, winreg.REG_SZ, "Zimu Subtitler")
            return True
    except OSError:
        return False


def find_existing_panel_hwnds() -> list[int]:
    """Busca ventanas abiertas del Panel de Control de Zimu Subtitler (tambien las de cuando se llamaba Chino TV)."""
    found: list[int] = []
    try:
        user32 = ctypes.windll.user32
        WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        titles = {"Zimu Subtitler", OLD_NAME, f"{OLD_NAME} — Panel de Control"}

        def _cb(hwnd, _lparam):
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0 or length > 80:
                return True
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            if buf.value in titles:
                cls = ctypes.create_unicode_buffer(64)
                user32.GetClassNameW(hwnd, cls, 64)
                if cls.value == "TkTopLevel":
                    found.append(int(hwnd))
            return True

        user32.EnumWindows(WNDENUMPROC(_cb), 0)
    except Exception:
        pass
    return found


def close_existing_panels(timeout_s: float = 3.5) -> None:
    """Cierra limpiamente cualquier instancia previa del Panel (visible u oculta en el system tray)."""
    signaled_tray = tray_helper.signal_existing_tray_instance(quit_app=True)
    hwnds = find_existing_panel_hwnds()
    if not hwnds and not signaled_tray:
        return
    try:
        user32 = ctypes.windll.user32
        if not signaled_tray:
            for h in hwnds:
                user32.PostMessageW(h, WM_CLOSE, 0, 0)
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if not find_existing_panel_hwnds() and not tray_helper.signal_existing_tray_instance(quit_app=True):
                break
            time.sleep(0.12)
    except Exception:
        pass


def acquire_single_instance(replace: bool = False) -> bool:
    """Evita abrir dos paneles a la vez. Si replace=True cierra el anterior; si no, lo restaura (incluso desde el tray)."""
    global _MUTEX_HANDLE
    if replace:
        close_existing_panels(timeout_s=3.5)
    else:
        if tray_helper.signal_existing_tray_instance(quit_app=False):
            return False
        existing = find_existing_panel_hwnds()
        if existing:
            try:
                user32 = ctypes.windll.user32
                user32.ShowWindow(existing[0], SW_RESTORE)
                user32.SetForegroundWindow(existing[0])
            except Exception:
                pass
            return False

    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.CreateMutexW(None, False, PANEL_MUTEX_NAME)
        already = kernel32.GetLastError() == 183  # ERROR_ALREADY_EXISTS
        if already and not replace:
            if not tray_helper.signal_existing_tray_instance(quit_app=False):
                hwnds = find_existing_panel_hwnds()
                if hwnds:
                    user32 = ctypes.windll.user32
                    user32.ShowWindow(hwnds[0], SW_RESTORE)
                    user32.SetForegroundWindow(hwnds[0])
            if handle:
                kernel32.CloseHandle(handle)
            return False
        _MUTEX_HANDLE = handle
    except Exception:
        pass
    return True


def enable_dpi() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def enable_dark_titlebar(win: tk.Tk | tk.Toplevel) -> None:
    try:
        win.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()
        val = ctypes.c_int(1)
        dwm = ctypes.windll.dwmapi.DwmSetWindowAttribute
        if dwm(hwnd, 20, ctypes.byref(val), ctypes.sizeof(val)) != 0:
            dwm(hwnd, 19, ctypes.byref(val), ctypes.sizeof(val))
    except Exception:
        pass


def apply_window_icon(win: tk.Tk | tk.Toplevel) -> None:
    for cand in (HERE / "instalador" / "chino-tv.ico", DATOS / "instalador" / "chino-tv.ico"):
        if cand.is_file():
            try:
                if isinstance(win, tk.Tk):
                    win.iconbitmap(default=str(cand))
                else:
                    win.iconbitmap(str(cand))
                return
            except Exception:
                pass


def read_config() -> dict:
    p = DATOS / "config.json"
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def write_config(conf: dict) -> None:
    DATOS.mkdir(parents=True, exist_ok=True)
    p = DATOS / "config.json"
    tmp = DATOS / "config.json.tmp"
    tmp.write_text(json.dumps(conf, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, p)


def default_videos_folder() -> str:
    conf = read_config()
    old, new = (Path.home() / "Videos" / n for n in (OLD_NAME, "Zimu Subtitler"))  # igual que carpeta_por_defecto() de server.py
    return conf.get("carpeta_videos") or str(old if old.is_dir() else new)


def probe_http_json(url: str, timeout: float = 0.6) -> dict | None:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            if r.status == 200:
                return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        pass
    return None


def post_addon(path: str, body: dict | None = None, timeout: float = 25) -> dict:
    """Un pedido al addon de esta PC. OSError o ValueError si no anda."""
    req = urllib.request.Request(
        f"http://127.0.0.1:{ADDON_PORT}{path}",
        data=json.dumps(body or {}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def realdebrid_texts(rd: dict) -> tuple[str, str]:
    """(lo que dice el boton, lo que se explica al lado) segun como este la conexion con RealDebrid."""
    if rd.get("conectado"):
        return "Desconectar RealDebrid", "✓ RealDebrid conectado."
    if rd.get("codigo"):
        return "Cancelar", f"Entrá con tu cuenta en la página que se abrió y aceptá. Código: {rd['codigo']}"
    notes = {"vencido": "El código venció. Probá de nuevo.", "cortado": "RealDebrid se desconectó. Volvé a conectarlo."}
    return "Conectar RealDebrid", notes.get(rd.get("aviso") or "", "Opcional: si usás RealDebrid y lo conectás, esta PC escucha el video y acomoda también los más difíciles.")


STREMIO_NOTES = {
    "fija": "Esta dirección no cambia: se instala una sola vez. Si ya tenías otro «Zimu Subtitler» en Stremio, desinstalalo.",
    "temporal": "Ojo: esta dirección cambia cada vez que se reinicia Zimu Subtitler. Si la tele deja de encontrar el addon, volvé a instalarlo desde acá.",
    "esta_pc": "Este enlace sirve solo para Stremio en esta PC. Para la tele, primero tocá «Activar conexión celular» y volvé a abrir esta ventana.",
}


def stremio_link(addon: dict | None, tunnel_url: str | None, token: str) -> tuple[str, str]:
    """(enlace para instalar en Stremio, tipo de direccion). Si el servidor tiene una direccion fija va esa: la del
    tunel cambia en cada arranque y la tele se quedaria sin addon."""
    if addon and addon.get("install_url") and (addon.get("direccion") == "fija" or not tunnel_url):
        return addon["install_url"], addon.get("direccion") or "esta_pc"
    if tunnel_url:
        manifest, kind = f"{tunnel_url}/t/{token}/stremio/manifest.json", "temporal"
    else:
        manifest, kind = f"http://127.0.0.1:{ADDON_PORT}/stremio/manifest.json", "esta_pc"
    return "https://web.stremio.com/#/addons?addon=" + urllib.parse.quote(manifest, safe=""), kind


def is_port_open(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.25):
            return True
    except OSError:
        return False


def find_cloudflared() -> str | None:
    for local_cand in (
        HERE / "herramientas" / "cloudflared.exe",
        DATOS / "herramientas" / "cloudflared.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "ChinoTV" / "herramientas" / "cloudflared.exe",
    ):
        if local_cand.is_file():
            return str(local_cand)
    found = shutil.which("cloudflared")
    if found:
        return found
    local_app = os.environ.get("LOCALAPPDATA", "")
    if local_app:
        winget_links = Path(local_app) / "Microsoft" / "WinGet" / "Links" / "cloudflared.exe"
        if winget_links.is_file():
            return str(winget_links)
        winget_pkgs = Path(local_app) / "Microsoft" / "WinGet" / "Packages"
        if winget_pkgs.is_dir():
            for match in winget_pkgs.glob("*cloudflared*"):
                for exe in match.rglob("cloudflared.exe"):
                    return str(exe)
    pf = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "cloudflared" / "cloudflared.exe"
    if pf.is_file():
        return str(pf)
    return None


def tunnel_connected(control: str) -> bool:
    """cloudflared cuenta en esta PC cuantas conexiones tiene: /ready contesta 503 cuando no le queda ninguna."""
    try:
        with urllib.request.urlopen(f"http://{control}/ready", timeout=3):
            return True
    except urllib.error.HTTPError as exc:
        return exc.code != 503
    except OSError:
        return True  # no se pudo preguntar: no es motivo para cortarlo


def announce_tunnel(fixed_url: str, key: str, tunnel_url: str) -> bool:
    """Le avisa a la direccion fija (nube/worker.js) por donde se entra ahora a esta PC."""
    req = urllib.request.Request(
        f"{fixed_url}/aca-estoy",
        data=json.dumps({"tunel": tunnel_url}).encode("utf-8"),
        # Cloudflare rechaza al cliente de Python si se presenta con su nombre
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "ChinoTV"},
        method="PUT",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False


def internet_ok() -> bool:
    try:
        with socket.create_connection(("1.1.1.1", 443), timeout=3):
            return True
    except OSError:
        return False


def run_server_task(name: str) -> bool:
    """Le pide a Windows que arranque la tarea que mantiene andando el servidor. Si ya estaba corriendo, no pasa nada."""
    try:
        res = subprocess.run(
            ["schtasks", "/run", "/tn", name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            timeout=10,
        )
        return res.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def find_python_for_downloader() -> str:
    """Usa el venv de Zimu Subtitler si existe (trae zhconv); si no, Python del sistema."""
    venv_py = HERE / "venv" / "Scripts" / "python.exe"
    if venv_py.is_file():
        return str(venv_py)
    py314 = Path(r"C:\Python314\python.exe")
    if py314.is_file():
        return str(py314)
    return shutil.which("python") or sys.executable


def find_python_for_addon() -> str:
    venv_py = HERE / "venv" / "Scripts" / "python.exe"
    if venv_py.is_file():
        return str(venv_py)
    return sys.executable


def kill_proc(proc: subprocess.Popen | None) -> None:
    if not proc or proc.poll() is not None:
        return
    try:
        actualizador.close_tree(proc.pid)
    except Exception:
        try:
            proc.terminate()
        except Exception:
            pass


def draw_qr_on_canvas(canvas: tk.Canvas, url: str, pad: int = 12) -> None:
    canvas.delete("all")
    w = int(canvas["width"])
    h = int(canvas["height"])
    canvas.create_rectangle(0, 0, w, h, fill="#ffffff", outline="")
    if not url:
        canvas.create_text(w // 2, h // 2, text="Preparando QR...", fill="#334155", font=("Segoe UI", 10))
        return
    try:
        matrix = qr_simple.make_qr_matrix(url)
    except Exception as exc:
        canvas.create_text(w // 2, h // 2, text=str(exc), fill="#b91c1c", width=w - 20, font=("Segoe UI", 9))
        return
    n = len(matrix)
    cell = max(2, (min(w, h) - pad * 2) // n)
    qr_px = cell * n
    ox = (w - qr_px) // 2
    oy = (h - qr_px) // 2
    for r, row in enumerate(matrix):
        y0 = oy + r * cell
        for c, dark in enumerate(row):
            if dark:
                x0 = ox + c * cell
                canvas.create_rectangle(x0, y0, x0 + cell, y0 + cell, fill="#0b0f17", outline="")


class ChinoTVPanel:
    renamed = False  # si recien ahora toma el nombre nuevo

    def __init__(
        self,
        root: tk.Tk,
        auto_open_browser: bool = False,
        auto_start_services: bool = True,
        start_minimized: bool = False,
    ) -> None:
        self.root = root
        self.root.title("Zimu Subtitler")
        self.root.configure(bg=BG)
        apply_window_icon(self.root)

        try:
            self.dpi_scale = max(1.0, float(self.root.winfo_fpixels("1i")) / 96.0)
        except Exception:
            self.dpi_scale = 1.0

        self.addon_proc: subprocess.Popen | None = None
        self.dl_proc: subprocess.Popen | None = None
        self.tunnel_proc: subprocess.Popen | None = None
        self.tunnel_url: str | None = None
        self.tunnel_preparing: bool = False
        self.tunnel_wanted: bool = False  # False: sin activar, o la pausaron a mano
        self.tunnel_control: str = ""
        self._tunnel_failures: int = 0
        self._tunnel_dead_checks: int = 0
        self.last_qr_url: str = ""
        self._tray_hint_shown: bool = False
        self._quitting: bool = False

        conf = read_config()
        self.app_version: str = actualizador.installed_version(HERE)
        self.update_work: Path = DATOS / "actualizacion"
        self.update_version: str | None = None  # bajada, comprobada y lista para instalar
        self._update_busy: bool = False
        self._update_next: float = time.monotonic() + UPDATE_FIRST_S
        self._start_reported: bool = False
        self.renamed = adopt_new_name()
        self.fixed_url: str = str(conf.get("direccion_fija") or "").rstrip("/")
        self.fixed_key: str = str(conf.get("clave_direccion_fija") or "")
        self.fixed_target: str | None = None  # el tunel al que lleva ahora la direccion fija
        self._fixed_failures: int = 0
        self.keep_awake = tray_helper.KeepAwakeController()
        self.keep_awake.set_enabled(bool(conf.get("mantener_despierta", False)))

        self.cookie_var = tk.StringVar(value=self._load_cookie_mode())
        self.folder_var = tk.StringVar(value=default_videos_folder())
        self.autostart_var = tk.BooleanVar(value=tray_helper.is_autostart_enabled())
        self.lang_var = tk.StringVar(value="Español")
        self.ia_var = tk.BooleanVar(value=True)
        self.ia_text_var = tk.StringVar(value="")
        self.url_var = tk.StringVar(value="")
        self.qr_caption_var = tk.StringVar(value="Preparando código QR para tu celular...")

        self._build_ui()
        self._fit_window()
        enable_dark_titlebar(self.root)
        self._refresh_awake_ui()

        icon_file = self._find_icon_path()
        self.tray = tray_helper.WindowsTrayIcon(
            icon_path=icon_file,
            tooltip="Zimu Subtitler · Activo",
            on_open_panel=lambda: self.root.after(0, self._restore_from_tray),
            on_open_browser=lambda: self.root.after(0, self._open_local_web),
            on_toggle_awake=lambda: self.root.after(0, self._toggle_keep_awake),
            is_awake_fn=lambda: self.keep_awake.active,
            on_quit=lambda: self.root.after(0, self._quit_app),
        )
        self.tray_ready = self.tray.start()
        self._update_tray_tooltip()

        if start_minimized and self.tray_ready:
            self.root.withdraw()

        if auto_start_services:
            self._ensure_services_running()
            self._start_tunnel_auto()
        if auto_open_browser and not start_minimized:
            threading.Thread(target=self._wait_and_open_browser, daemon=True).start()
        self._poll_status()
        self._check_tunnel()
        if auto_start_services and actualizador.enabled(HERE, conf):
            self._check_updates()
        self.root.protocol("WM_DELETE_WINDOW", self._on_window_close)

    def _find_icon_path(self) -> Path | None:
        for cand in (HERE / "instalador" / "chino-tv.ico", DATOS / "instalador" / "chino-tv.ico"):
            if cand.is_file():
                return cand
        return None

    def _ensure_services_running(self) -> None:
        """Arranca Zimu Subtitler y el descargador HD automáticamente si todavía no están andando."""
        if not is_port_open(ADDON_PORT):
            self._start_addon_if_needed(silent=True)
        if not is_port_open(DL_PORT):
            self._start_downloader_silent()

    def _start_downloader_silent(self) -> None:
        if self.dl_proc and self.dl_proc.poll() is None:
            return
        py = find_python_for_downloader()
        script = HERE / "descargador" / "servidor_movil.py"
        if not script.is_file():
            return
        env = os.environ.copy()
        env["CHINOTV_DL_HOST"] = "127.0.0.1"
        env["CHINOTV_DL_PORT"] = str(DL_PORT)
        env["CHINOTV_DATOS"] = str(DATOS)
        try:
            self.dl_proc = subprocess.Popen(
                [py, str(script)],
                cwd=str(script.parent),
                env=env,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except Exception:
            pass

    def _wait_and_open_browser(self, timeout_s: float = 15.0) -> None:
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/estado", timeout=0.5):
                break
            time.sleep(0.25)
        webbrowser.open(f"http://127.0.0.1:{ADDON_PORT}/app/")

    def _s(self, px: int) -> int:
        return max(1, int(round(px * self.dpi_scale)))

    def _fit_window(self) -> None:
        self.root.update_idletasks()
        req_w = max(self._s(880), self.root.winfo_reqwidth() + self._s(24))
        req_h = max(self._s(580), self.root.winfo_reqheight() + self._s(20))
        scr_w = self.root.winfo_screenwidth()
        scr_h = self.root.winfo_screenheight()
        w = min(req_w, max(640, scr_w - 60))
        h = min(req_h, max(480, scr_h - 80))
        x = max(0, (scr_w - w) // 2)
        y = max(0, (scr_h - h) // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")
        self.root.minsize(min(w, self._s(820)), min(h, self._s(540)))

    def _load_cookie_mode(self) -> str:
        saved = (read_config().get("descargador") or {}).get("cookie_mode")
        return saved if saved in COOKIE_LABELS else COOKIE_LABELS[0]

    def _build_ui(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "Dark.TCombobox",
            fieldbackground="#0d131f",
            background=CARD_2,
            foreground=TEXT,
            arrowcolor=TEXT,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
            padding=4,
        )
        style.map(
            "Dark.TCombobox",
            fieldbackground=[("readonly", "#0d131f"), ("focus", "#0d131f")],
            foreground=[("readonly", TEXT), ("focus", TEXT)],
            selectbackground=[("readonly", "#0d131f")],
            selectforeground=[("readonly", TEXT)],
            background=[("active", "#28354e"), ("readonly", CARD_2)],
        )
        self.root.option_add("*TCombobox*Listbox*Background", "#0d131f")
        self.root.option_add("*TCombobox*Listbox*Foreground", TEXT)
        self.root.option_add("*TCombobox*Listbox*selectBackground", ACCENT)
        self.root.option_add("*TCombobox*Listbox*selectForeground", "#ffffff")

        wrap = tk.Frame(self.root, bg=BG, padx=self._s(20), pady=self._s(16))
        wrap.pack(fill=tk.BOTH, expand=True)

        # Header
        head = tk.Frame(wrap, bg=BG)
        head.pack(fill=tk.X, pady=(0, self._s(12)))

        brand = tk.Frame(head, bg=BG)
        brand.pack(side=tk.LEFT)
        badge = tk.Label(
            brand, text="中", bg=ACCENT, fg="#ffffff",
            font=("Microsoft YaHei", 13, "bold"), width=3, pady=3,
        )
        badge.pack(side=tk.LEFT, padx=(0, self._s(10)))
        tk.Label(brand, text="Zimu Subtitler", bg=BG, fg=TEXT, font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT)

        pills = tk.Frame(wrap, bg=BG)
        pills.pack(fill=tk.X, pady=(0, self._s(14)))

        self.pill_web = self._make_pill(pills, "● Zimu Subtitler: iniciando...")
        self.pill_dl = self._make_pill(pills, "● Descargador HD: revisando...")
        self.pill_tunnel = self._make_pill(pills, "● Celular: preparando...")
        self.pill_awake = self._make_pill(pills, "🌙 Suspensión normal")

        # Pie: va antes que las columnas para que no quede afuera en pantallas chicas
        foot = tk.Frame(wrap, bg=BG)
        foot.pack(side=tk.BOTTOM, fill=tk.X, pady=(self._s(10), 0))
        self.version_lbl = tk.Label(foot, text=f"Versión {self.app_version}", bg=BG, fg=MUTED, font=("Segoe UI", 9))
        self.version_lbl.pack(side=tk.LEFT)
        self.update_btn = self._link(foot, "Actualizar ahora", self._install_update)
        self._link(foot, "Página de descarga (PC y Android)", lambda: webbrowser.open(actualizador.SITE_URL)).pack(side=tk.RIGHT)

        # Two-column body
        body = tk.Frame(wrap, bg=BG)
        body.pack(fill=tk.BOTH, expand=True)
        body.columnconfigure(0, weight=11, uniform="col")
        body.columnconfigure(1, weight=10, uniform="col")
        body.rowconfigure(0, weight=1)

        # Left column: Configuración
        left = tk.Frame(
            body, bg=CARD, highlightbackground=BORDER, highlightthickness=1,
            padx=self._s(16), pady=self._s(14),
        )
        left.grid(row=0, column=0, sticky="nsew", padx=(0, self._s(10)))

        tk.Label(left, text="Configuración", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, self._s(10)))

        # YouTube browser session
        tk.Label(left, text="Navegador para YouTube", bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        cb = ttk.Combobox(left, textvariable=self.cookie_var, values=COOKIE_LABELS, state="readonly", style="Dark.TCombobox")
        cb.pack(fill=tk.X, pady=(self._s(4), self._s(12)))
        cb.bind("<<ComboboxSelected>>", lambda _e: self._save_cookie_mode())

        # Videos folder
        tk.Label(left, text="Carpeta de videos", bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        f_row = tk.Frame(left, bg=CARD)
        f_row.pack(fill=tk.X, pady=(self._s(4), self._s(12)))
        self._btn(f_row, "Abrir", self._open_folder, bg=CARD_2).pack(side=tk.RIGHT)
        self._btn(f_row, "Cambiar", self._choose_folder, bg=CARD_2).pack(side=tk.RIGHT, padx=(self._s(6), self._s(4)))
        tk.Entry(
            f_row, textvariable=self.folder_var, bg="#0d131f", fg=TEXT, insertbackground=TEXT, relief=tk.FLAT,
            highlightbackground=BORDER, highlightthickness=1, font=("Segoe UI", 9),
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=self._s(4))

        # Energía y segundo plano (mantener PC despierta + inicio automático con Windows)
        power_box = tk.Frame(
            left, bg=CARD_2, highlightbackground=BORDER, highlightthickness=1,
            padx=self._s(12), pady=self._s(10),
        )
        power_box.pack(fill=tk.X, pady=(0, self._s(10)))
        tk.Label(power_box, text="Energía y segundo plano", bg=CARD_2, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")

        self.awake_btn = self._btn(
            power_box,
            "☀ Mantener PC despierta: Apagado",
            self._toggle_keep_awake,
            bg=CARD,
            fg=TEXT,
            bold=True,
            pady=6,
        )
        self.awake_btn.pack(fill=tk.X, pady=(self._s(6), self._s(4)))

        tk.Label(
            power_box,
            text="Evita que la PC se suspenda para seguir usando el celular (el monitor sí se puede apagar).",
            bg=CARD_2, fg=MUTED, font=("Segoe UI", 8), wraplength=self._s(340), justify="left",
        ).pack(anchor="w", pady=(0, self._s(6)))

        tk.Checkbutton(
            power_box,
            text="Iniciar Zimu Subtitler al encender la PC (en segundo plano)",
            variable=self.autostart_var,
            command=self._toggle_autostart,
            bg=CARD_2, fg=TEXT, selectcolor=BG, activebackground=CARD_2, activeforeground=TEXT,
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        # Downloader service toggle + main buttons
        svc_row = tk.Frame(left, bg=CARD)
        svc_row.pack(fill=tk.X, pady=(self._s(2), self._s(8)))
        self.dl_btn = self._btn(svc_row, "Prender descargador HD", self._toggle_downloader, bg=CARD_2)
        self.dl_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, self._s(6)))
        self.web_btn = self._btn(svc_row, "Iniciar Zimu Subtitler", self._start_addon_if_needed, bg=CARD_2)
        self.web_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self._btn(left, "Abrir Zimu Subtitler en esta PC", self._open_local_web, bg=ACCENT, fg="#ffffff", bold=True, pady=7).pack(
            fill=tk.X, pady=(self._s(4), self._s(6))
        )
        self._btn(left, "📺 Conectar Stremio en la TV", self._open_stremio_dialog, bg=CARD_2, pady=6).pack(fill=tk.X)

        # Right column: QR & Phone access
        right_col = tk.Frame(body, bg=BG)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(self._s(10), 0))
        right = tk.Frame(
            right_col, bg=CARD, highlightbackground=BORDER, highlightthickness=1,
            padx=self._s(16), pady=self._s(10),
        )
        right.pack(fill=tk.BOTH, expand=True)

        tk.Label(right, text="Conectar tu celular", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, self._s(6)))

        qr_px = self._s(192)
        qr_frame = tk.Frame(right, bg="#ffffff", padx=4, pady=4)
        qr_frame.pack(pady=(0, self._s(6)))
        self.qr_canvas = tk.Canvas(qr_frame, width=qr_px, height=qr_px, bg="#ffffff", highlightthickness=0)
        self.qr_canvas.pack()

        tk.Label(
            right, textvariable=self.qr_caption_var, bg=CARD, fg=MUTED,
            font=("Segoe UI", 9), wraplength=self._s(340), justify="center",
        ).pack(pady=(0, self._s(6)))

        action_row = tk.Frame(right, bg=CARD)
        action_row.pack(fill=tk.X, pady=(0, self._s(8)))
        self.tunnel_btn = self._btn(
            action_row,
            "Preparando conexión...",
            self._toggle_tunnel,
            bg="#1f3b5c",
            fg="#ffffff",
            bold=True,
            pady=6,
        )
        self.tunnel_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, self._s(6)))
        self.copy_btn = self._btn(action_row, "Copiar enlace", self._copy_url, bg=CARD_2, pady=6)
        self.copy_btn.pack(side=tk.RIGHT)
        self._btn(right, "Cambiar código QR (desconecta los celulares)", self._change_access_code, bg=CARD_2).pack(
            fill=tk.X, pady=(0, self._s(8))
        )

        tk.Label(
            right,
            text="Escaneá el QR desde la app de Android o la cámara del celular.\nAl cerrar esta ventana, Zimu Subtitler sigue activo en el ícono 中 junto al reloj.",
            bg=CARD, fg=MUTED, font=("Segoe UI", 8), wraplength=self._s(340), justify="center",
        ).pack(side=tk.BOTTOM, pady=(self._s(6), 0))

        # Traducción: idioma en la tele e inteligencia artificial. Los ajustes los guarda el addon, que es el que traduce
        trans = tk.Frame(
            right_col, bg=CARD, highlightbackground=BORDER, highlightthickness=1,
            padx=self._s(16), pady=self._s(8),
        )
        trans.pack(fill=tk.X, pady=(self._s(8), 0))
        lang_row = tk.Frame(trans, bg=CARD)
        lang_row.pack(fill=tk.X)
        tk.Label(lang_row, text="Traducción en la tele y en Anki", bg=CARD, fg=TEXT, font=("Segoe UI", 9)).pack(side=tk.LEFT)
        lang_cb = ttk.Combobox(
            lang_row, textvariable=self.lang_var, values=list(TRANSLATION_LANGS), state="readonly", width=9, style="Dark.TCombobox",
        )
        lang_cb.pack(side=tk.RIGHT)
        lang_cb.bind("<<ComboboxSelected>>", lambda _e: self._save_translation(idioma_traduccion=TRANSLATION_LANGS[self.lang_var.get()]))
        tk.Checkbutton(
            trans,
            text="Traducir con inteligencia artificial en esta PC",
            variable=self.ia_var,
            command=lambda: self._save_translation(traductor_ia=bool(self.ia_var.get())),
            bg=CARD, fg=TEXT, selectcolor=BG, activebackground=CARD, activeforeground=TEXT,
            font=("Segoe UI", 9), padx=0,
        ).pack(anchor="w", pady=(self._s(4), 0))
        tk.Label(
            trans, textvariable=self.ia_text_var, height=2, anchor="nw",
            bg=CARD, fg=MUTED, font=("Segoe UI", 8), wraplength=self._s(340), justify="left",
        ).pack(anchor="w", fill=tk.X)

    def _make_pill(self, parent: tk.Widget, text: str) -> tk.Label:
        lbl = tk.Label(
            parent, text=text, bg=CARD_2, fg=MUTED, font=("Segoe UI", 9, "bold"),
            padx=self._s(10), pady=self._s(4), highlightbackground=BORDER, highlightthickness=1,
        )
        lbl.pack(side=tk.LEFT, padx=(0, self._s(8)))
        return lbl

    def _link(self, parent: tk.Widget, text: str, cmd) -> tk.Button:
        return tk.Button(
            parent, text=text, command=cmd, bg=BG, fg=BLUE, activebackground=BG, activeforeground=TEXT, disabledforeground=MUTED,
            relief=tk.FLAT, bd=0, highlightthickness=0, cursor="hand2", font=("Segoe UI", 9, "underline"), padx=0, pady=0,
        )

    def _btn(self, parent: tk.Widget, text: str, cmd, bg=CARD_2, fg=TEXT, bold=False, pady=4) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=bg,
            fg=fg,
            activebackground=ACCENT_HOVER if bg == ACCENT else "#28354e",
            activeforeground="#ffffff",
            disabledforeground="#8fa0ba",
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 9, "bold" if bold else "normal"),
            padx=self._s(10),
            pady=self._s(pady),
        )

    def _save_cookie_mode(self) -> None:
        conf = read_config()
        dl = dict(conf.get("descargador") or {})
        dl["cookie_mode"] = self.cookie_var.get()
        conf["descargador"] = dl
        write_config(conf)

    def _choose_folder(self) -> None:
        chosen = filedialog.askdirectory(title="Elegir carpeta de videos de Zimu Subtitler", initialdir=self.folder_var.get())
        if chosen:
            norm = os.path.normpath(chosen)
            self.folder_var.set(norm)
            conf = read_config()
            conf["carpeta_videos"] = norm
            write_config(conf)

    def _open_folder(self) -> None:
        folder = self.folder_var.get().strip() or default_videos_folder()
        os.makedirs(folder, exist_ok=True)
        os.startfile(folder)

    def _refresh_awake_ui(self) -> None:
        if self.keep_awake.active:
            self.awake_btn.configure(
                text="☀ Mantener PC despierta: ACTIVO",
                bg="#163b2b",
                fg="#7ee787",
                activebackground="#1f523c",
            )
            self.pill_awake.configure(text="☀ PC despierta", fg="#7ee787", bg="#132b20")
        else:
            self.awake_btn.configure(
                text="☀ Mantener PC despierta: Apagado",
                bg=CARD,
                fg=TEXT,
                activebackground="#28354e",
            )
            self.pill_awake.configure(text="🌙 Suspensión normal", fg=MUTED, bg=CARD_2)

    def _update_tray_tooltip(self) -> None:
        if hasattr(self, "tray") and self.tray:
            tip = "Zimu Subtitler · PC despierta activa" if self.keep_awake.active else "Zimu Subtitler · Activo en segundo plano"
            self.tray.update_tooltip(tip)

    def _toggle_keep_awake(self) -> None:
        want = not self.keep_awake.active
        self.keep_awake.set_enabled(want)
        conf = read_config()
        conf["mantener_despierta"] = want
        write_config(conf)
        self._refresh_awake_ui()
        self._update_tray_tooltip()

    def _save_translation(self, **change) -> None:
        """Pasa el ajuste al addon, que lo guarda y lo aplica enseguida."""
        try:
            self._show_translation(post_addon("/api/web/settings", change, timeout=5))
        except (OSError, ValueError):
            messagebox.showwarning("Zimu Subtitler", "Zimu Subtitler está apagado: no pude guardar el cambio. Tocá «Iniciar Zimu Subtitler» y probá de nuevo.")

    def _show_translation(self, info: dict) -> None:
        lang = info.get("idioma_traduccion") or info.get("idioma")
        if not lang or "ia" not in info:  # un addon de una version anterior
            return
        self.lang_var.set(next(name for name, code in TRANSLATION_LANGS.items() if code == lang))
        self.ia_var.set(info["ia"]["activa"])
        self.ia_text_var.set(info["ia"]["texto"]["es"])

    def _toggle_autostart(self) -> None:
        want = bool(self.autostart_var.get())
        try:
            cmd = tray_helper.build_autostart_command(Path(__file__), find_python_for_addon())
            tray_helper.set_autostart_enabled(want, cmd)
            conf = read_config()
            conf["inicio_automatico"] = want
            write_config(conf)
        except Exception as exc:
            self.autostart_var.set(tray_helper.is_autostart_enabled())
            messagebox.showwarning("Inicio automático", f"No pude actualizar el inicio automático:\n{exc}")

    def _hide_to_tray(self) -> None:
        self.root.withdraw()
        if not self._tray_hint_shown and self.tray_ready:
            self._tray_hint_shown = True
            self.tray.show_balloon(
                "Zimu Subtitler sigue activo",
                "Tu servidor sigue andando en segundo plano. Tocá el ícono 中 al lado del reloj para volver a abrirlo.",
            )

    def _restore_from_tray(self) -> None:
        if self._quitting:
            return
        self.root.deiconify()
        self.root.state("normal")
        self.root.lift()
        try:
            self.root.attributes("-topmost", True)
            self.root.after(150, lambda: self.root.attributes("-topmost", False))
            self.root.focus_force()
        except Exception:
            pass

    def _on_window_close(self) -> None:
        if self.tray_ready:
            self._hide_to_tray()
        else:
            self._quit_app()

    def _start_tunnel_auto(self) -> None:
        if find_cloudflared():
            self._start_tunnel(silent=True)
        else:
            self._update_qr_and_url()

    def _start_addon_if_needed(self, silent: bool = False) -> None:
        if is_port_open(ADDON_PORT):
            if not silent:
                messagebox.showinfo("Zimu Subtitler", "Zimu Subtitler ya está andando.")
            return
        # Si a Zimu Subtitler lo mantiene andando una tarea de Windows, se le pide a ella. Abrir otra copia desde aca al prender
        # la PC, antes que la tarea, dejaba atendiendo a un servidor con otra clave y sin los videos.
        task = str(read_config().get("tarea_servidor") or "").strip()
        if task and run_server_task(task):
            return
        py = find_python_for_addon()
        server_py = HERE / "server.py"
        if not server_py.is_file():
            if not silent:
                messagebox.showerror("Error", f"No encuentro {server_py}")
            return
        self.addon_proc = subprocess.Popen(
            [py, str(server_py)],
            cwd=str(HERE),
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )

    def _toggle_downloader(self) -> None:
        if self.dl_proc and self.dl_proc.poll() is None:
            kill_proc(self.dl_proc)
            self.dl_proc = None
            return
        if is_port_open(DL_PORT):
            messagebox.showinfo("Descargador", "Ya hay un descargador HD corriendo en esta PC.")
            return
        py = find_python_for_downloader()
        script = HERE / "descargador" / "servidor_movil.py"
        if not script.is_file():
            messagebox.showerror("Error", f"No encuentro {script}")
            return
        env = os.environ.copy()
        env["CHINOTV_DL_HOST"] = "127.0.0.1"
        env["CHINOTV_DL_PORT"] = str(DL_PORT)
        env["CHINOTV_DATOS"] = str(DATOS)
        self.dl_proc = subprocess.Popen(
            [py, str(script)],
            cwd=str(script.parent),
            env=env,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )

    def _get_live_pairing_token(self) -> str:
        """Obtiene el token QR directamente del servidor que esta atendiendo 127.0.0.1:7010."""
        data = probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/api/web/local/pairing-token", timeout=1.2)
        if data and data.get("ok") and data.get("token"):
            return str(data["token"]).strip()
        try:
            web_app.ensure_auto_pairing_security(str(DATOS), active=True)
            return web_app.ensure_stremio_token(str(DATOS))
        except (OSError, ValueError):  # config.json ilegible: no pisarla ni frenar el panel
            return ""

    def _change_access_code(self) -> None:
        """Genera otro codigo QR: con el anterior ya no se puede entrar desde afuera."""
        if not messagebox.askyesno(
            "Cambiar código QR",
            "Se genera un código nuevo y el anterior deja de servir.\n\n"
            "Los celulares vinculados quedan desconectados hasta que escaneen el QR nuevo. Si alguna vez pusiste una clave escrita, "
            "también se anula. Tus videos no se tocan, y la tele sigue igual si usa Tailscale.\n\n"
            "¿Cambiarlo ahora?",
            parent=self.root,
        ):
            return
        try:
            if is_port_open(ADDON_PORT):
                req = urllib.request.Request(
                    f"http://127.0.0.1:{ADDON_PORT}/api/web/local/renew-key",
                    data=b"{}", headers={"Content-Type": "application/json"}, method="POST",
                )
                with urllib.request.urlopen(req, timeout=5) as r:
                    r.read()
            else:  # Zimu Subtitler apagado: se cambia directo en su configuracion
                web_app.renew_access_keys(str(DATOS))
        except (OSError, ValueError) as exc:
            messagebox.showerror("Cambiar código QR", f"No pude cambiar el código. Sigue sirviendo el anterior.\n\n{exc}", parent=self.root)
            return
        self._update_qr_and_url()
        messagebox.showinfo("Cambiar código QR", "Listo. Escaneá el código QR nuevo desde tu celular.", parent=self.root)

    def _start_tunnel(self, silent: bool = False) -> None:
        if self.tunnel_proc and self.tunnel_proc.poll() is None:
            return
        cf = find_cloudflared()
        if not cf:
            if not silent:
                messagebox.showwarning(
                    "Componente faltante",
                    "Falta un componente necesario para el acceso desde el celular.\n\n"
                    "Volvé a ejecutar el instalador de Zimu Subtitler para repararlo automáticamente.",
                )
            return

        if not is_port_open(ADDON_PORT):
            self._start_addon_if_needed(silent=True)

        # Activar proteccion automatica por token QR en el servidor vivo (o local si aun arranca)
        self._get_live_pairing_token()

        self.tunnel_wanted = True
        self.tunnel_preparing = True
        self.tunnel_url = None
        self.tunnel_control = ""
        self._tunnel_dead_checks = 0
        self._update_qr_and_url()
        cmd = [cf, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{ADDON_PORT}"]
        self.tunnel_proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        threading.Thread(target=self._watch_tunnel_output, args=(self.tunnel_proc,), daemon=True).start()

    def _toggle_tunnel(self) -> None:
        if self.tunnel_proc and self.tunnel_proc.poll() is None:
            self.tunnel_wanted = False
            kill_proc(self.tunnel_proc)
            self.tunnel_proc = None
            self.tunnel_url = None
            self.tunnel_preparing = False
            self._update_qr_and_url()
            return
        self._start_tunnel(silent=False)

    def _wait_dns_ready(self, url: str, proc: subprocess.Popen, max_s: float = 14.0) -> None:
        """Espera unos segundos a que el subdominio del tunel propague en DNS antes de mostrar el QR como listo."""
        host = urllib.parse.urlsplit(url).hostname or ""
        if not host:
            return
        deadline = time.monotonic() + max_s
        while time.monotonic() < deadline and proc.poll() is None:
            try:
                req = urllib.request.Request(
                    f"https://1.1.1.1/dns-query?name={urllib.parse.quote(host)}&type=A",
                    headers={"Accept": "application/dns-json"},
                )
                with urllib.request.urlopen(req, timeout=3) as r:
                    data = json.loads(r.read().decode("utf-8", "replace"))
                    if any(a.get("type") == 1 for a in (data.get("Answer") or [])):
                        time.sleep(1.5)
                        return
            except Exception:
                pass
            time.sleep(1.0)

    def _watch_tunnel_output(self, proc: subprocess.Popen) -> None:
        assert proc.stdout is not None
        found_url = None
        for line in proc.stdout:
            control = TUNNEL_CONTROL_RE.search(line)
            if control and self.tunnel_proc is proc:
                self.tunnel_control = control.group(1)
            m = TRYCF_RE.search(line)
            if m and not found_url:
                found_url = m.group(0).rstrip("/")
                threading.Thread(
                    target=self._publish_tunnel_when_ready,
                    args=(found_url, proc),
                    daemon=True,
                ).start()
        proc.wait()  # la salida se cierra un instante antes que el programa
        self.root.after(0, self._on_tunnel_exit)

    def _publish_tunnel_when_ready(self, url: str, proc: subprocess.Popen) -> None:
        self._wait_dns_ready(url, proc)
        if proc.poll() is None and self.tunnel_proc is proc:
            self.tunnel_url = url
            self.tunnel_preparing = False
            self._tunnel_failures = 0
            self._announce_fixed(url)
            self.root.after(0, self._update_qr_and_url)

    def _announce_fixed(self, url: str) -> None:
        """Hace que la direccion fija lleve a este tunel. Si el aviso no llega, _check_tunnel lo repite."""
        if not (self.fixed_url and self.fixed_key) or self.fixed_target == url:
            return
        if announce_tunnel(self.fixed_url, self.fixed_key, url):
            self.fixed_target, self._fixed_failures = url, 0
        else:
            self._fixed_failures += 1

    def _on_tunnel_exit(self) -> None:
        if self.tunnel_proc and self.tunnel_proc.poll() is not None:
            self.tunnel_proc = None
            self.tunnel_url = None
            self.tunnel_preparing = False
            if self.tunnel_wanted and not self._quitting:  # al prender la PC puede no haber internet todavia
                wait_s = TUNNEL_RETRY_S[min(self._tunnel_failures, len(TUNNEL_RETRY_S) - 1)]
                self._tunnel_failures += 1
                self.root.after(wait_s * 1000, self._retry_tunnel)
            self._update_qr_and_url()

    def _retry_tunnel(self) -> None:
        if self.tunnel_wanted and not self._quitting and self.tunnel_proc is None:
            self._start_tunnel(silent=True)

    def _check_tunnel(self) -> None:
        """Si la PC duerme varias horas, cloudflared queda abierto pero esa direccion ya no existe: hay que abrir otra."""
        if self._quitting:
            return
        proc = self.tunnel_proc
        if proc and proc.poll() is not None:
            self._on_tunnel_exit()
        elif proc and self.tunnel_url and self.tunnel_control:
            threading.Thread(target=self._check_tunnel_alive, args=(proc, self.tunnel_control), daemon=True).start()
        self.root.after(TUNNEL_CHECK_S * 1000, self._check_tunnel)

    def _check_tunnel_alive(self, proc: subprocess.Popen, control: str) -> None:
        if tunnel_connected(control) or not internet_ok():  # sin internet se espera: al volver puede seguir la misma direccion
            self._tunnel_dead_checks = 0
            if self.tunnel_url and self.tunnel_proc is proc:
                self._announce_fixed(self.tunnel_url)
            return
        self._tunnel_dead_checks += 1
        if self._tunnel_dead_checks >= TUNNEL_DEAD_CHECKS:
            self.root.after(0, self._reopen_tunnel, proc)

    def _reopen_tunnel(self, proc: subprocess.Popen) -> None:
        if self._quitting or not self.tunnel_wanted or self.tunnel_proc is not proc:
            return
        kill_proc(proc)
        self.tunnel_proc = None
        self._start_tunnel(silent=True)

    def _active_base_url(self) -> tuple[str, str]:
        if self.tunnel_url:
            if not self.fixed_url or self.fixed_target == self.tunnel_url:
                return self.fixed_url or self.tunnel_url, "Listo · escaneá el QR desde Zimu Subtitler en tu celular"
            if self._fixed_failures >= FIXED_MAX_FAILURES:
                return self.tunnel_url, "Listo · por ahora este código sirve hasta que se reinicie la PC"
            return "", "Preparando código QR..."
        if self.tunnel_preparing:
            return "", "Preparando código QR..."
        if self.tunnel_wanted:
            return "", "Todavía no pude preparar el código QR · vuelvo a probar solo"
        return f"http://127.0.0.1:{ADDON_PORT}", "Conexión pausada · tocá el botón de abajo para mostrar el QR"

    def _pairing_qr_url(self) -> tuple[str, str]:
        base, caption = self._active_base_url()
        if not base:
            return "", caption
        if self.tunnel_url:
            tok = self._get_live_pairing_token()
            return f"{base}/pair?k={urllib.parse.quote(tok, safe='')}", caption
        return f"{base}/app/", caption

    def _update_qr_and_url(self) -> None:
        qr_url, caption = self._pairing_qr_url()
        self.url_var.set(qr_url)
        self.qr_caption_var.set(caption)
        if qr_url != self.last_qr_url:
            self.last_qr_url = qr_url
            draw_qr_on_canvas(self.qr_canvas, qr_url)

        tunnel_running = bool(self.tunnel_proc and self.tunnel_proc.poll() is None)
        if tunnel_running and self.tunnel_url and qr_url:
            self.tunnel_btn.configure(text="Pausar conexión celular", state=tk.NORMAL, bg="#263248")
            self.copy_btn.configure(state=tk.NORMAL)
        elif tunnel_running or self.tunnel_preparing:
            self.tunnel_btn.configure(text="Preparando QR...", state=tk.DISABLED, bg="#1f3b5c")
            self.copy_btn.configure(state=tk.DISABLED)
        else:
            self.tunnel_btn.configure(text="📱 Activar conexión celular", state=tk.NORMAL, bg="#1f3b5c")
            self.copy_btn.configure(state=tk.DISABLED)

    def _check_updates(self) -> None:
        """Cada medio minuto: busca una version nueva si ya toca y, si hay una lista, la instala cuando nadie lo esta usando."""
        if self._quitting:
            return
        if not self._update_busy:
            if self.update_version and self._is_quiet():
                self._install_update()
            elif time.monotonic() >= self._update_next:
                self._update_busy = True
                threading.Thread(target=self._look_for_update, daemon=True).start()
        self.root.after(30_000, self._check_updates)

    def _look_for_update(self) -> None:
        version, wait = self.update_version, UPDATE_EVERY_S
        try:
            version = actualizador.prepare_update(HERE, self.update_work)
        except Exception as exc:  # noqa: BLE001  (sin internet o con GitHub caido se prueba mas tarde)
            wait = UPDATE_RETRY_S
            if isinstance(exc, (ValueError, KeyError)):  # esto no es la conexion: lo publicado esta mal
                actualizador.note(self.update_work, f"no la instalo: {exc}")
        self.root.after(0, self._update_checked, version, wait)

    def _update_checked(self, version: str | None, wait: float) -> None:
        self._update_busy = False
        self._update_next = time.monotonic() + wait
        self.update_version = version
        if version:
            self.version_lbl.configure(text=f"Versión {self.app_version} · la {version} se instala sola cuando no estés usando Zimu Subtitler")
            self.update_btn.configure(text="Actualizar ahora", state=tk.NORMAL)
            self.update_btn.pack(side=tk.LEFT, padx=(self._s(10), 0))
        else:
            self.version_lbl.configure(text=f"Versión {self.app_version}")
            self.update_btn.pack_forget()

    def _is_quiet(self) -> bool:
        """Nadie lo esta usando: ningun video abierto ni en camino, y la ventana escondida o la PC sin tocar hace un rato."""
        server = probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/estado") or {}
        downloads = probe_http_json(f"http://127.0.0.1:{DL_PORT}/api/status") or {}
        if any(server.get(k) for k in ("viendo", "procesando", "en_cola")) or downloads.get("current") or downloads.get("queue"):
            return False
        windows = [self.root, *(w for w in self.root.winfo_children() if isinstance(w, tk.Toplevel))]
        return not any(w.winfo_viewable() for w in windows) or tray_helper.idle_seconds() >= UPDATE_IDLE_S

    def _install_update(self) -> None:
        """Deja trabajando al que cambia los programas y se cierra: el vuelve a abrir Zimu Subtitler en unos segundos."""
        if self._update_busy or self._quitting or not self.update_version:
            return
        self._update_busy = True
        self.version_lbl.configure(text=f"Actualizando a la {self.update_version}: Zimu Subtitler se cierra y vuelve solo...")
        self.update_btn.configure(state=tk.DISABLED)
        hidden = not self.root.winfo_viewable()

        def start() -> None:
            if actualizador.launch(HERE, self.update_work, hidden):
                self.root.after(0, self._quit_app)
            else:
                self.root.after(0, self._update_checked, None, UPDATE_EVERY_S)

        threading.Thread(target=start, daemon=True).start()

    def _report_started(self) -> None:
        """Si se acaba de actualizar, avisa que esta version anda: sin ese aviso se vuelve a la anterior."""
        self._start_reported = True
        if actualizador.report_started(self.update_work, self.app_version) and self.tray_ready:
            title = f"{OLD_NAME} ahora se llama Zimu Subtitler" if self.renamed else "Zimu Subtitler se actualizó"
            self.tray.show_balloon(title, f"Ya tenés la versión {self.app_version}.")

    def _poll_status(self) -> None:
        addon_info = probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/estado")
        if addon_info and not self._start_reported:
            self._report_started()
        if addon_info:
            self._show_translation(addon_info)
            self.pill_web.configure(text="● Zimu Subtitler activo", fg="#7ee787")
            self.web_btn.configure(text="Zimu Subtitler activo", state=tk.DISABLED)
        else:
            self.pill_web.configure(text="● Zimu Subtitler: apagado", fg=AMBER)
            self.web_btn.configure(text="Iniciar Zimu Subtitler", state=tk.NORMAL)

        dl_up = is_port_open(DL_PORT)
        if dl_up:
            self.pill_dl.configure(text="● Descargador HD activo", fg="#7ee787")
            if self.dl_proc and self.dl_proc.poll() is None:
                self.dl_btn.configure(text="Detener descargador HD", state=tk.NORMAL)
            else:
                self.dl_btn.configure(text="Descargador activo", state=tk.DISABLED)
        else:
            self.pill_dl.configure(text="● Descargador HD: apagado", fg=AMBER)
            self.dl_btn.configure(text="Prender descargador HD", state=tk.NORMAL)

        if self.tunnel_url and self.tunnel_proc and self.tunnel_proc.poll() is None and self._active_base_url()[0]:
            self.pill_tunnel.configure(text="● Celular: listo", fg="#7ee787")
        elif self.tunnel_preparing or self.tunnel_wanted:
            self.pill_tunnel.configure(text="● Celular: preparando...", fg=BLUE)
        else:
            self.pill_tunnel.configure(text="● Celular: pausado", fg=MUTED)

        if self.keep_awake.active:
            self.keep_awake.apply()

        self._update_qr_and_url()
        if not self._quitting:
            self.root.after(2000, self._poll_status)

    def _copy_url(self) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(self.url_var.get())
        messagebox.showinfo("Copiado", f"Enlace copiado:\n{self.url_var.get()}")

    def _open_local_web(self) -> None:
        if not is_port_open(ADDON_PORT):
            self._start_addon_if_needed()
        webbrowser.open(f"http://127.0.0.1:{ADDON_PORT}/app/")

    def _open_stremio_dialog(self) -> None:
        info = probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/api/web/overview", timeout=4) or {}
        addon = next(iter(info.get("stremio_addons") or []), None)
        claves = probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/api/web/local/pairing-token") if self.tunnel_url else None
        install_url, kind = stremio_link(addon, self.tunnel_url, (claves or {}).get("tele") or "")

        win = tk.Toplevel(self.root)
        win.title("Conectar Stremio en la TV")
        win.configure(bg=BG)
        apply_window_icon(win)

        box = tk.Frame(win, bg=BG, padx=self._s(18), pady=self._s(14))
        box.pack(fill=tk.BOTH, expand=True)

        tk.Label(box, text="📺 Conectar Zimu Subtitler con Stremio", bg=BG, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(pady=(0, self._s(6)))
        tk.Label(
            box,
            text="Asegurate de tener tu sesión de Stremio iniciada y tocá «Instalar en Stremio» (o escaneá el QR). Instala los 4 modos de subtítulos y tu fila de videos de una sola vez.",
            bg=BG, fg=MUTED, font=("Segoe UI", 9), wraplength=self._s(380), justify="center",
        ).pack(pady=(0, self._s(10)))
        qrf = tk.Frame(box, bg="#ffffff", padx=4, pady=4)
        qrf.pack(pady=(0, self._s(10)))
        qr_px = self._s(176)
        c = tk.Canvas(qrf, width=qr_px, height=qr_px, bg="#ffffff", highlightthickness=0)
        c.pack()
        draw_qr_on_canvas(c, install_url)

        brow = tk.Frame(box, bg=BG)
        brow.pack(pady=(0, self._s(6)))
        self._btn(brow, "📺 Instalar en Stremio", lambda: webbrowser.open(install_url), bg=ACCENT, fg="#ffffff", bold=True, pady=6).pack(side=tk.LEFT, padx=6)
        self._btn(
            brow,
            "Copiar enlace",
            lambda: (self.root.clipboard_clear(), self.root.clipboard_append(install_url)),
            bg=CARD_2,
            pady=6,
        ).pack(side=tk.LEFT, padx=6)

        tk.Label(
            box,
            text=STREMIO_NOTES[kind],
            bg=BG, fg=MUTED if kind == "fija" else AMBER, font=("Segoe UI", 8), wraplength=self._s(380), justify="center",
        ).pack(pady=(self._s(4), 0))
        if "a_tiempo" in info:
            self._add_on_time(win, box, info)

        win.update_idletasks()
        enable_dark_titlebar(win)

    def _add_on_time(self, win: tk.Toplevel, box: tk.Frame, info: dict) -> None:
        """Los subtitulos a tiempo de cualquier pelicula o serie, y la conexion con RealDebrid (se acepta en su pagina: aca no hay claves)."""
        lang = "English" if info.get("idioma_traduccion") == "en" else "Español"
        card = tk.Frame(box, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=self._s(12), pady=self._s(10))
        card.pack(fill=tk.X, pady=(self._s(12), 0))
        tk.Label(card, text="Películas y series con el subtítulo a tiempo", bg=CARD, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(
            card,
            text=f"En la tele, entrá en Subtítulos > {lang} y elegí «Zimu Subtitler»: va a tiempo con el video que estás mirando.",
            bg=CARD, fg=MUTED, font=("Segoe UI", 9), wraplength=self._s(356), justify="left",
        ).pack(anchor="w", pady=(self._s(2), self._s(6)))
        status = tk.StringVar()
        now: dict = {}

        def show(rd: dict) -> None:
            if not win.winfo_exists():
                return
            now.clear()
            now.update(rd)
            label, text = realdebrid_texts(rd)
            status.set(text)
            button.configure(text=label, state=tk.NORMAL)
            if rd.get("codigo"):
                win.after(3000, lambda: in_background(lambda: (probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/api/web/a-tiempo", timeout=4) or {}).get("realdebrid") or rd))

        def in_background(ask) -> None:
            def work() -> None:
                try:
                    rd = ask()
                except (OSError, ValueError):
                    rd = {**now, "codigo": None}
                    self.root.after(0, lambda: messagebox.showwarning("Zimu Subtitler", "RealDebrid no contesta. Probá en un rato.", parent=win))
                self.root.after(0, lambda: show(rd))

            threading.Thread(target=work, daemon=True).start()

        def toggle() -> None:
            button.configure(state=tk.DISABLED)

            def ask() -> dict:
                on = now.get("conectado") or now.get("codigo")
                rd = post_addon(f"/api/web/realdebrid/{'desconectar' if on else 'conectar'}")["realdebrid"]
                if rd.get("enlace"):
                    webbrowser.open(rd["enlace"])
                return rd

            in_background(ask)

        button = self._btn(card, "", toggle, bg=CARD_2, pady=6)
        button.pack(anchor="w")
        tk.Label(
            card, textvariable=status, bg=CARD, fg=MUTED, font=("Segoe UI", 9), wraplength=self._s(356), justify="left",
        ).pack(anchor="w", pady=(self._s(6), 0))
        show(info["a_tiempo"]["realdebrid"])

    def _quit_app(self) -> None:
        if self._quitting:
            return
        self._quitting = True
        try:
            self.keep_awake.release()
        except Exception:
            pass
        try:
            if hasattr(self, "tray") and self.tray:
                self.tray.stop()
        except Exception:
            pass
        kill_proc(self.tunnel_proc)
        kill_proc(self.dl_proc)
        kill_proc(self.addon_proc)
        try:
            self.root.destroy()
        except Exception:
            pass

    def _on_close(self) -> None:
        self._quit_app()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--open-browser", action="store_true")
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--minimized", action="store_true")
    args, _ = parser.parse_known_args(argv)

    set_app_user_model_id()
    enable_dpi()
    if not acquire_single_instance(replace=args.replace):
        if args.open_browser:
            webbrowser.open(f"http://127.0.0.1:{ADDON_PORT}/app/")
        return

    root = tk.Tk()
    ChinoTVPanel(
        root,
        auto_open_browser=args.open_browser,
        auto_start_services=True,
        start_minimized=args.minimized,
    )
    root.mainloop()


if __name__ == "__main__":
    main()
