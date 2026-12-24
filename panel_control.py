"""
Chino TV — Panel de Control único para Windows.

Centraliza todo en una ventana simple (sin consola negra):
- Estado en vivo del servidor Web/Stremio (127.0.0.1:7010) y del descargador HD local (127.0.0.1:8766).
- Configuración rápida: navegador para sesión de YouTube, carpeta de videos y clave personal de acceso.
- Código QR y enlace para abrir en el celular (Tailscale si existe, o túnel HTTPS gratis con cloudflared
  sin Tailscale cuando el usuario decide activarlo).
"""
import ctypes
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import tkinter as tk
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import qr_simple  # noqa: E402
import web_app  # noqa: E402

DATOS = Path(os.environ.get("CHINOTV_DATOS") or str(HERE))
ADDON_PORT = int(os.environ.get("PORT", "7010"))
DL_PORT = int(os.environ.get("CHINOTV_DL_PORT", "8766"))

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


def enable_dpi() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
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
    return conf.get("carpeta_videos") or str(Path.home() / "Videos" / "Chino TV")


def probe_http_json(url: str, timeout: float = 0.6) -> dict | None:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            if r.status == 200:
                return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        pass
    return None


def is_port_open(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.25):
            return True
    except OSError:
        return False


def detect_tailscale_url(port: int = ADDON_PORT) -> str | None:
    """Detecta si Tailscale Serve ya expone el puerto local del addon."""
    ts = shutil.which("tailscale")
    if not ts:
        return None
    try:
        out = subprocess.check_output(
            [ts, "serve", "status"],
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            timeout=3,
        )
        cur_url = None
        for line in out.splitlines():
            m = re.match(r"^(https://[^\s]+)", line.strip())
            if m:
                cur_url = m.group(1).rstrip("/")
            elif cur_url and f"127.0.0.1:{port}" in line:
                return cur_url
    except Exception:
        pass
    return None


def find_cloudflared() -> str | None:
    for local_cand in (
        HERE / "herramientas" / "cloudflared.exe",
        DATOS / "herramientas" / "cloudflared.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "ChinoTV" / "bin" / "cloudflared.exe",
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


def find_python_for_downloader() -> str:
    """Usa Python 3.14 si existe (tiene zhconv en la PC original); si no, el venv creado por el instalador."""
    py314 = Path(r"C:\Python314\python.exe")
    if py314.is_file():
        return str(py314)
    venv_py = HERE / "venv" / "Scripts" / "python.exe"
    if venv_py.is_file():
        return str(venv_py)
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
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            timeout=5,
        )
    except Exception:
        try:
            proc.terminate()
        except Exception:
            pass


def draw_qr_on_canvas(canvas: tk.Canvas, url: str, pad: int = 14) -> None:
    canvas.delete("all")
    w = int(canvas["width"])
    h = int(canvas["height"])
    canvas.create_rectangle(0, 0, w, h, fill="#ffffff", outline="")
    if not url:
        canvas.create_text(w // 2, h // 2, text="Sin enlace", fill="#334155", font=("Segoe UI", 10))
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
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Chino TV — Panel de Control")
        self.root.geometry("880x580")
        self.root.minsize(820, 540)
        self.root.configure(bg=BG)

        self.addon_proc: subprocess.Popen | None = None
        self.dl_proc: subprocess.Popen | None = None
        self.tunnel_proc: subprocess.Popen | None = None
        self.tunnel_url: str | None = None
        self.tailscale_url: str | None = detect_tailscale_url()
        self.last_qr_url: str = ""
        self.session_pin_plain: str = ""

        self.cookie_var = tk.StringVar(value=self._load_cookie_mode())
        self.folder_var = tk.StringVar(value=default_videos_folder())
        self.sec_active_var = tk.BooleanVar(value=bool((read_config().get("seguridad") or {}).get("activa")))
        self.url_var = tk.StringVar(value=f"http://127.0.0.1:{ADDON_PORT}/app/")
        self.qr_caption_var = tk.StringVar(value="Escaneá con tu celular")
        self.key_display_var = tk.StringVar(value="")

        self._build_ui()
        self._refresh_key_label()
        self._poll_status()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_cookie_mode(self) -> str:
        saved = (read_config().get("descargador") or {}).get("cookie_mode")
        return saved if saved in COOKIE_LABELS else COOKIE_LABELS[0]

    def _build_ui(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TCombobox", fieldbackground="#0d131f", background=CARD_2, foreground=TEXT, arrowcolor=TEXT)

        wrap = tk.Frame(self.root, bg=BG, padx=20, pady=16)
        wrap.pack(fill=tk.BOTH, expand=True)

        # Header + Status pills
        head = tk.Frame(wrap, bg=BG)
        head.pack(fill=tk.X, pady=(0, 14))

        brand = tk.Frame(head, bg=BG)
        brand.pack(side=tk.LEFT)
        badge = tk.Label(brand, text="中", bg=ACCENT, fg="#ffffff", font=("Microsoft YaHei", 13, "bold"), width=3, pady=3)
        badge.pack(side=tk.LEFT, padx=(0, 10))
        tk.Label(brand, text="Chino TV — Panel de Control", bg=BG, fg=TEXT, font=("Segoe UI", 13, "bold")).pack(side=tk.LEFT)

        pills = tk.Frame(wrap, bg=BG)
        pills.pack(fill=tk.X, pady=(0, 14))

        self.pill_web = self._make_pill(pills, "● Web y Stremio: revisando...")
        self.pill_dl = self._make_pill(pills, "● Descargador HD: revisando...")
        self.pill_tunnel = self._make_pill(pills, "● Acceso remoto: apagado")

        # Two-column body
        body = tk.Frame(wrap, bg=BG)
        body.pack(fill=tk.BOTH, expand=True)
        body.columnconfigure(0, weight=1, uniform="col")
        body.columnconfigure(1, weight=1, uniform="col")
        body.rowconfigure(0, weight=1)

        # Left column: Configuración rápida
        left = tk.Frame(body, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=16, pady=14)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(left, text="Configuración rápida", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 10))

        # YouTube browser session
        tk.Label(left, text="Sesión de YouTube (en esta PC)", bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        cb = ttk.Combobox(left, textvariable=self.cookie_var, values=COOKIE_LABELS, state="readonly")
        cb.pack(fill=tk.X, pady=(3, 10))
        cb.bind("<<ComboboxSelected>>", lambda _e: self._save_cookie_mode())

        # Videos folder
        tk.Label(left, text="Carpeta de videos", bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        f_row = tk.Frame(left, bg=CARD)
        f_row.pack(fill=tk.X, pady=(3, 10))
        tk.Entry(f_row, textvariable=self.folder_var, bg="#0d131f", fg=TEXT, insertbackground=TEXT, relief=tk.FLAT,
                 highlightbackground=BORDER, highlightthickness=1).pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5, padx=(0, 6))
        self._btn(f_row, "Cambiar", self._choose_folder, bg=CARD_2).pack(side=tk.LEFT, padx=(0, 4))
        self._btn(f_row, "Abrir", self._open_folder, bg=CARD_2).pack(side=tk.LEFT)

        # Personal access password
        sec_box = tk.Frame(left, bg=CARD_2, highlightbackground=BORDER, highlightthickness=1, padx=10, pady=10)
        sec_box.pack(fill=tk.X, pady=(2, 12))
        tk.Label(sec_box, text="Clave personal de acceso", bg=CARD_2, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")

        k_row = tk.Frame(sec_box, bg=CARD_2)
        k_row.pack(fill=tk.X, pady=(4, 6))
        tk.Label(k_row, textvariable=self.key_display_var, bg=CARD_2, fg=TEXT, font=("Consolas", 11, "bold")).pack(side=tk.LEFT)
        self._btn(k_row, "Cambiar clave", self._change_password, bg=CARD).pack(side=tk.RIGHT)

        tk.Checkbutton(
            sec_box,
            text="Pedir clave al entrar desde afuera",
            variable=self.sec_active_var,
            command=self._toggle_security,
            bg=CARD_2, fg=TEXT, selectcolor=BG, activebackground=CARD_2, activeforeground=TEXT,
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        # Downloader service toggle + main buttons
        svc_row = tk.Frame(left, bg=CARD)
        svc_row.pack(fill=tk.X, pady=(0, 8))
        self.dl_btn = self._btn(svc_row, "Prender descargador HD", self._toggle_downloader, bg=CARD_2)
        self.dl_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        self.web_btn = self._btn(svc_row, "Iniciar servidor web", self._start_addon_if_needed, bg=CARD_2)
        self.web_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self._btn(left, "Abrir Chino TV en esta PC", self._open_local_web, bg=ACCENT, fg="#ffffff", bold=True, pady=8).pack(fill=tk.X, pady=(4, 6))
        self._btn(left, "📺 Conectar Stremio en la TV", self._open_stremio_dialog, bg=CARD_2, pady=6).pack(fill=tk.X)

        # Right column: QR & Remote access
        right = tk.Frame(body, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=16, pady=14)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        tk.Label(right, text="Abrir en tu celular desde cualquier lado", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 10))

        qr_frame = tk.Frame(right, bg="#ffffff", padx=4, pady=4)
        qr_frame.pack(pady=(2, 8))
        self.qr_canvas = tk.Canvas(qr_frame, width=196, height=196, bg="#ffffff", highlightthickness=0)
        self.qr_canvas.pack()

        tk.Label(right, textvariable=self.qr_caption_var, bg=CARD, fg=MUTED, font=("Segoe UI", 9), wraplength=360, justify="center").pack(pady=(0, 8))

        url_row = tk.Frame(right, bg=CARD)
        url_row.pack(fill=tk.X, pady=(0, 10))
        tk.Entry(url_row, textvariable=self.url_var, state="readonly", readonlybackground="#0d131f", fg=BLUE,
                 relief=tk.FLAT, highlightbackground=BORDER, highlightthickness=1, font=("Consolas", 9)).pack(
            side=tk.LEFT, fill=tk.X, expand=True, ipady=5, padx=(0, 6)
        )
        self._btn(url_row, "Copiar", self._copy_url, bg=CARD_2).pack(side=tk.LEFT)

        self.tunnel_btn = self._btn(
            right,
            "🌐 Activar acceso remoto (sin Tailscale)",
            self._toggle_tunnel,
            bg="#1f3b5c",
            fg="#ffffff",
            bold=True,
            pady=7,
        )
        self.tunnel_btn.pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            right,
            text="Tu cuenta de Google y tus videos quedan siempre en tu propia PC.",
            bg=CARD, fg=MUTED, font=("Segoe UI", 8), wraplength=360, justify="center",
        ).pack(side=tk.BOTTOM, pady=(6, 0))

    def _make_pill(self, parent: tk.Widget, text: str) -> tk.Label:
        lbl = tk.Label(parent, text=text, bg=CARD_2, fg=MUTED, font=("Segoe UI", 9, "bold"),
                       padx=10, pady=4, highlightbackground=BORDER, highlightthickness=1)
        lbl.pack(side=tk.LEFT, padx=(0, 8))
        return lbl

    def _btn(self, parent: tk.Widget, text: str, cmd, bg=CARD_2, fg=TEXT, bold=False, pady=4) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=bg,
            fg=fg,
            activebackground=ACCENT_HOVER if bg == ACCENT else "#28354e",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 9, "bold" if bold else "normal"),
            padx=10,
            pady=pady,
        )

    def _refresh_key_label(self) -> None:
        seg = (read_config().get("seguridad") or {})
        has_key = bool(seg.get("clave_hash"))
        active = bool(seg.get("activa") and has_key)
        self.sec_active_var.set(active)
        if not has_key:
            self.key_display_var.set("Sin configurar")
        elif self.session_pin_plain:
            self.key_display_var.set(f"{self.session_pin_plain}  (guardada)")
        else:
            self.key_display_var.set("••••••  (configurada)")

    def _save_cookie_mode(self) -> None:
        conf = read_config()
        dl = dict(conf.get("descargador") or {})
        dl["cookie_mode"] = self.cookie_var.get()
        conf["descargador"] = dl
        write_config(conf)

    def _choose_folder(self) -> None:
        chosen = filedialog.askdirectory(title="Elegir carpeta de videos de Chino TV", initialdir=self.folder_var.get())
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

    def _change_password(self) -> None:
        pwd = simpledialog.askstring(
            "Clave personal de Chino TV",
            "Elegí una clave personal (mínimo 4 caracteres) para entrar desde afuera:",
            show="*",
            parent=self.root,
        )
        if pwd is None:
            return
        try:
            web_app.set_access_password(str(DATOS), pwd, active=True)
            self.session_pin_plain = ""
            self._refresh_key_label()
            messagebox.showinfo("Clave guardada", "Tu clave personal quedó activa. Al entrar desde afuera te la va a pedir.")
        except ValueError as exc:
            messagebox.showwarning("Clave inválida", str(exc))

    def _toggle_security(self) -> None:
        want = bool(self.sec_active_var.get())
        if not want and self.tunnel_proc and self.tunnel_proc.poll() is None:
            self.sec_active_var.set(True)
            messagebox.showwarning(
                "Acceso remoto activo",
                "Mientras el acceso remoto HTTPS esté prendido, la clave personal debe quedar activa por seguridad.",
            )
            return
        seg = (read_config().get("seguridad") or {})
        if want and not seg.get("clave_hash"):
            self._change_password()
            return
        try:
            web_app.set_security_enabled(str(DATOS), want)
            self._refresh_key_label()
        except ValueError as exc:
            self.sec_active_var.set(False)
            messagebox.showwarning("Falta clave", str(exc))

    def _start_addon_if_needed(self) -> None:
        if is_port_open(ADDON_PORT):
            messagebox.showinfo("Chino TV", "El servidor web y de Stremio ya está andando.")
            return
        py = find_python_for_addon()
        server_py = HERE / "server.py"
        if not server_py.is_file():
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
        if is_port_open(DL_PORT) or is_port_open(8765):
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

    def _toggle_tunnel(self) -> None:
        if self.tunnel_proc and self.tunnel_proc.poll() is None:
            kill_proc(self.tunnel_proc)
            self.tunnel_proc = None
            self.tunnel_url = None
            self._update_qr_and_url()
            return

        cf = find_cloudflared()
        if not cf:
            if messagebox.askyesno(
                "Falta cloudflared",
                "Para el acceso remoto sin Tailscale necesitás instalar Cloudflare Tunnel (gratis).\n\n"
                "Comando en PowerShell:\n  winget install Cloudflare.cloudflared\n\n"
                "¿Querés copiar ese comando al portapapeles?",
            ):
                self.root.clipboard_clear()
                self.root.clipboard_append("winget install Cloudflare.cloudflared")
            return

        # Seguridad obligatoria antes de abrir a internet
        seg = (read_config().get("seguridad") or {})
        if not seg.get("clave_hash"):
            pin = f"{secrets.randbelow(900000) + 100000}"
            web_app.set_access_password(str(DATOS), pin, active=True)
            self.session_pin_plain = pin
            self._refresh_key_label()
            messagebox.showinfo(
                "Clave generada automáticamente",
                f"Antes de abrir el acceso remoto generé tu clave personal:\n\n  {pin}\n\n"
                "Podés cambiarla cuando quieras desde 'Cambiar clave'.",
            )
        elif not seg.get("activa"):
            web_app.set_security_enabled(str(DATOS), True)
            self._refresh_key_label()

        if not is_port_open(ADDON_PORT):
            self._start_addon_if_needed()

        self.tunnel_btn.configure(text="Conectando túnel HTTPS...", state=tk.DISABLED)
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

    def _watch_tunnel_output(self, proc: subprocess.Popen) -> None:
        assert proc.stdout is not None
        for line in proc.stdout:
            m = TRYCF_RE.search(line)
            if m and not self.tunnel_url:
                self.tunnel_url = m.group(0).rstrip("/")
                self.root.after(0, self._update_qr_and_url)
        self.root.after(0, self._on_tunnel_exit)

    def _on_tunnel_exit(self) -> None:
        if self.tunnel_proc and self.tunnel_proc.poll() is not None:
            self.tunnel_proc = None
            self.tunnel_url = None
            self._update_qr_and_url()

    def _active_base_url(self) -> tuple[str, str]:
        if self.tunnel_url:
            return self.tunnel_url, "Túnel HTTPS activo sin Tailscale · escaneá desde tu celu (4G/5G o Wi-Fi)"
        if self.tailscale_url:
            return self.tailscale_url, "Conectado por Tailscale · escaneá desde tu celular"
        return f"http://127.0.0.1:{ADDON_PORT}", "Solo en esta PC · activá 'Acceso remoto' para abrir en tu celular sin Tailscale"

    def _update_qr_and_url(self) -> None:
        base, caption = self._active_base_url()
        full_url = f"{base}/app/"
        self.url_var.set(full_url)
        self.qr_caption_var.set(caption)
        if full_url != self.last_qr_url:
            self.last_qr_url = full_url
            draw_qr_on_canvas(self.qr_canvas, full_url)

        tunnel_running = bool(self.tunnel_proc and self.tunnel_proc.poll() is None)
        if tunnel_running and self.tunnel_url:
            self.tunnel_btn.configure(text="Detener acceso remoto HTTPS", state=tk.NORMAL, bg="#7f1d1d")
        elif tunnel_running:
            self.tunnel_btn.configure(text="Conectando túnel HTTPS...", state=tk.DISABLED, bg="#1f3b5c")
        else:
            self.tunnel_btn.configure(text="🌐 Activar acceso remoto (sin Tailscale)", state=tk.NORMAL, bg="#1f3b5c")

    def _poll_status(self) -> None:
        addon_info = probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/estado")
        if addon_info:
            ver = addon_info.get("version", "")
            self.pill_web.configure(text=f"● Web y Stremio v{ver} activos", fg="#7ee787")
            self.web_btn.configure(text="Web activa", state=tk.DISABLED)
        else:
            self.pill_web.configure(text="● Web y Stremio: apagado", fg=AMBER)
            self.web_btn.configure(text="Iniciar servidor web", state=tk.NORMAL)

        dl_up = is_port_open(DL_PORT) or is_port_open(8765)
        if dl_up:
            port_used = DL_PORT if is_port_open(DL_PORT) else 8765
            self.pill_dl.configure(text=f"● Descargador HD activo (:{port_used})", fg="#7ee787")
            if self.dl_proc and self.dl_proc.poll() is None:
                self.dl_btn.configure(text="Detener descargador HD", state=tk.NORMAL)
            else:
                self.dl_btn.configure(text="Descargador ya activo", state=tk.DISABLED)
        else:
            self.pill_dl.configure(text="● Descargador HD: apagado", fg=AMBER)
            self.dl_btn.configure(text="Prender descargador HD", state=tk.NORMAL)

        if self.tunnel_url and self.tunnel_proc and self.tunnel_proc.poll() is None:
            self.pill_tunnel.configure(text="● Acceso remoto HTTPS activo", fg="#7ee787")
        elif self.tailscale_url:
            self.pill_tunnel.configure(text="● Tailscale disponible", fg=BLUE)
        else:
            self.pill_tunnel.configure(text="● Acceso remoto: apagado", fg=MUTED)

        self._update_qr_and_url()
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
        base, _ = self._active_base_url()
        seg = (read_config().get("seguridad") or {})
        stremio_base = base
        if seg.get("activa"):
            tok = web_app.ensure_stremio_token(str(DATOS))
            stremio_base = f"{base}/t/{tok}"
        install_url = f"{stremio_base}/instalar"

        win = tk.Toplevel(self.root)
        win.title("Conectar Stremio en la TV")
        win.geometry("460x430")
        win.configure(bg=BG)
        tk.Label(win, text="📺 Conectar Stremio en tu TV", bg=BG, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(pady=(14, 6))
        tk.Label(
            win,
            text="Abrí este enlace en el celular (con tu sesión de Stremio iniciada) o escaneá el QR para instalar los addons en un toque:",
            bg=BG, fg=MUTED, font=("Segoe UI", 9), wraplength=410, justify="center",
        ).pack(pady=(0, 10))
        qrf = tk.Frame(win, bg="#ffffff", padx=4, pady=4)
        qrf.pack(pady=(0, 10))
        c = tk.Canvas(qrf, width=180, height=180, bg="#ffffff", highlightthickness=0)
        c.pack()
        draw_qr_on_canvas(c, install_url)

        e = tk.Entry(win, bg="#0d131f", fg=BLUE, relief=tk.FLAT, font=("Consolas", 8))
        e.insert(0, install_url)
        e.configure(state="readonly", readonlybackground="#0d131f")
        e.pack(fill=tk.X, padx=18, ipady=5, pady=(0, 10))

        brow = tk.Frame(win, bg=BG)
        brow.pack()
        self._btn(brow, "Abrir en navegador", lambda: webbrowser.open(install_url), bg=ACCENT, fg="#ffffff", bold=True).pack(side=tk.LEFT, padx=6)
        self._btn(
            brow,
            "Copiar enlace",
            lambda: (self.root.clipboard_clear(), self.root.clipboard_append(install_url)),
            bg=CARD_2,
        ).pack(side=tk.LEFT, padx=6)

    def _on_close(self) -> None:
        kill_proc(self.tunnel_proc)
        kill_proc(self.dl_proc)
        kill_proc(self.addon_proc)
        self.root.destroy()


def main() -> None:
    enable_dpi()
    root = tk.Tk()
    ChinoTVPanel(root)
    root.mainloop()


if __name__ == "__main__":
    main()
