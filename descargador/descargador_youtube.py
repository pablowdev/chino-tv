import ctypes
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
import uuid
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

import subtitulos_helper

# Quien ya tenia videos en Videos\Chino TV, el nombre anterior de la app, los sigue teniendo ahi (igual que server.py)
DEFAULT_OUTPUT_DIR = str(next((d for d in [Path.home() / "Videos" / "Chino TV"] if d.is_dir()), Path.home() / "Videos" / "Zimu Subtitler"))

QUALITY_OPTIONS = {
    "Full HD 1080p (MP4 - Recomendado)": [
        "-f",
        "bv*[height<=1080]+ba/b[height<=1080]/b",
        "-S",
        "res:1080,vcodec:h264,acodec:m4a",
        "--merge-output-format",
        "mp4",
    ],
    "Máxima calidad disponible (hasta 4K)": [
        "-f",
        "bv*+ba/b",
        "-S",
        "res,vcodec:h264,acodec:m4a",
        "--merge-output-format",
        "mp4",
    ],
    "HD 720p (MP4 - más liviano)": [
        "-f",
        "bv*[height<=720]+ba/b[height<=720]/b",
        "-S",
        "res:720,vcodec:h264,acodec:m4a",
        "--merge-output-format",
        "mp4",
    ],
}

SUBTITLE_LANG_GROUPS = {
    "es": "es,es-419,es-ES,es-MX,es-US,es-orig",
    "en": "en,en-US,en-GB,en-orig",
    "zh": "zh-Hans,zh-CN,zh-SG,zh-Hans-orig,zh,zh-TW,zh-Hant,zh-HK,zh-Hant-orig",
}

OUTPUT_TEMPLATE = "%(title).80s/%(title).80s.%(ext)s"
STAGING_DIR_NAME = "_descargando"


def create_staging_dir(output_dir: str | Path) -> Path:
    """Create an isolated staging folder inside <output_dir>/_descargando/ so the addon ignores partial files."""
    staging = Path(output_dir) / STAGING_DIR_NAME / f"job_{uuid.uuid4().hex[:8]}"
    staging.mkdir(parents=True, exist_ok=True)
    return staging


def finalize_staged_video(staged_video: Path, final_output_dir: str | Path) -> Path:
    """Move a completed video folder (MP4 + all .srt) from _descargando/ into final_output_dir."""
    final_root = Path(final_output_dir)
    final_root.mkdir(parents=True, exist_ok=True)
    src_folder = staged_video.parent

    # Normal case: video lives inside <staging>/<title>/<title>.mp4
    if src_folder.parent.name.startswith("job_") and src_folder.parent.parent.name == STAGING_DIR_NAME:
        dest_folder = final_root / src_folder.name
        if not dest_folder.exists():
            shutil.move(str(src_folder), str(dest_folder))
        else:
            items = sorted(src_folder.iterdir(), key=lambda p: (0 if p.suffix.lower() == ".srt" else 1, p.name))
            for item in items:
                target = dest_folder / item.name
                if item.is_dir():
                    if target.exists():
                        shutil.rmtree(target, ignore_errors=True)
                    shutil.move(str(item), str(target))
                else:
                    try:
                        os.replace(str(item), str(target))
                    except OSError:
                        shutil.move(str(item), str(target))
            shutil.rmtree(src_folder, ignore_errors=True)
        return dest_folder / staged_video.name

    # Fallback if yt-dlp saved directly in staging root
    dest_video = final_root / staged_video.name
    for srt in sorted(src_folder.glob(f"{staged_video.stem}*.srt")):
        try:
            os.replace(str(srt), str(final_root / srt.name))
        except OSError:
            shutil.move(str(srt), str(final_root / srt.name))
    try:
        os.replace(str(staged_video), str(dest_video))
    except OSError:
        shutil.move(str(staged_video), str(dest_video))
    return dest_video


def cleanup_staging_dir(staging_dir: Path | None, final_output_dir: str | Path) -> None:
    """Remove per-job staging dir and remove _descargando/ itself if empty."""
    if staging_dir and staging_dir.exists():
        shutil.rmtree(staging_dir, ignore_errors=True)
    staging_parent = Path(final_output_dir) / STAGING_DIR_NAME
    if staging_parent.is_dir():
        try:
            if not any(staging_parent.iterdir()):
                staging_parent.rmdir()
        except OSError:
            pass


def build_ytdlp_sub_langs(want_es: bool, want_en: bool, want_zh: bool, include_auto: bool) -> str:
    """Request official/original subtitle tracks (avoiding tlang= auto-translations that trigger HTTP 429)."""
    parts = []
    if want_es:
        parts.append(SUBTITLE_LANG_GROUPS["es"])
    if want_en:
        parts.append(SUBTITLE_LANG_GROUPS["en"])
    if want_zh:
        parts.append(SUBTITLE_LANG_GROUPS["zh"])
    # Include Traditional Chinese & original audio captions as reliable source tracks for local translation
    if include_auto:
        parts.append("zh-TW,zh-Hant,.*-orig")
    return ",".join(parts)

COOKIE_OPTIONS = {
    "Ninguna (por defecto)": None,
    "Firefox (sesión del navegador)": ("browser", "firefox"),
    "Edge (sesión del navegador)": ("browser", "edge"),
    "Chrome (sesión del navegador)": ("browser", "chrome"),
    "Brave (sesión del navegador)": ("browser", "brave"),
    "Archivo cookies.txt...": ("file", None),
}


def enable_dpi_awareness() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def build_augmented_env() -> dict:
    """Include WinGet Links and package bin dirs so freshly installed tools work immediately."""
    env = os.environ.copy()
    local_app_data = env.get("LOCALAPPDATA", "")
    extra_dirs = []

    if local_app_data:
        winget_links = Path(local_app_data) / "Microsoft" / "WinGet" / "Links"
        if winget_links.is_dir():
            extra_dirs.append(str(winget_links))

        winget_packages = Path(local_app_data) / "Microsoft" / "WinGet" / "Packages"
        if winget_packages.is_dir():
            for pattern in ("*yt-dlp*", "*FFmpeg*", "*Deno*"):
                for pkg_dir in winget_packages.glob(pattern):
                    if pkg_dir.is_dir():
                        extra_dirs.append(str(pkg_dir))
                        for exe_name in ("yt-dlp.exe", "ffmpeg.exe", "deno.exe"):
                            for match in pkg_dir.rglob(exe_name):
                                extra_dirs.append(str(match.parent))

    current_path = env.get("PATH", "")
    existing = {p.lower() for p in current_path.split(os.pathsep) if p}
    additions = [d for d in dict.fromkeys(extra_dirs) if d.lower() not in existing]
    if additions:
        env["PATH"] = os.pathsep.join(additions) + os.pathsep + current_path

    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def find_executable(name: str, env: dict) -> str | None:
    return shutil.which(name, path=env.get("PATH"))


def probe_video_quality(video_path: Path, env: dict | None = None) -> dict | None:
    """Inspect saved video resolution and codec using ffprobe."""
    use_env = env or build_augmented_env()
    ffprobe = find_executable("ffprobe", use_env)
    if not ffprobe or not video_path.is_file():
        return None
    try:
        out = subprocess.check_output(
            [
                ffprobe,
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height,codec_name",
                "-of",
                "json",
                str(video_path),
            ],
            env=use_env,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            timeout=20,
        ).strip()
        if not out:
            return None
        streams = json.loads(out).get("streams") or []
        if not streams:
            return None
        st = streams[0]
        width = int(st.get("width") or 0)
        height = int(st.get("height") or 0)
        codec = str(st.get("codec_name") or "desconocido")
        if width <= 0 or height <= 0:
            return None
        tag = f"{height}p"
        label = f"{tag} ({width}x{height} · {codec})"
        return {
            "width": width,
            "height": height,
            "codec": codec,
            "tag": tag,
            "label": label,
            "low_res": height < 720,
        }
    except Exception:
        return None


def format_quality_log(info: dict | None) -> str | None:
    if not info:
        return None
    if info.get("low_res"):
        return f"[Calidad] ⚠ Atención: el video bajó en {info['label']} (menor a 720p; puede verse borroso en la tele)."
    return f"[Calidad] Video guardado en {info['label']}."


def kill_process_tree(proc: subprocess.Popen) -> None:
    try:
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
            timeout=5,
        )
    except Exception:
        try:
            proc.terminate()
        except Exception:
            pass


class YouTubeDownloaderApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Descargador de YouTube HD + Subtítulos")
        self.root.geometry("780x670")
        self.root.minsize(700, 580)

        self.env = build_augmented_env()
        self.process: subprocess.Popen | None = None
        self.cancel_requested = False
        self.is_running = False
        self.msg_queue: queue.Queue = queue.Queue()

        self.url_var = tk.StringVar()
        self.output_dir_var = tk.StringVar(value=DEFAULT_OUTPUT_DIR)
        self.quality_var = tk.StringVar(value="Full HD 1080p (MP4 - Recomendado)")
        self.no_playlist_var = tk.BooleanVar(value=True)
        self.cookie_mode_var = tk.StringVar(value="Firefox (sesión del navegador)")
        self.cookie_file_var = tk.StringVar(value="")

        self.sub_es_var = tk.BooleanVar(value=True)
        self.sub_en_var = tk.BooleanVar(value=True)
        self.sub_zh_var = tk.BooleanVar(value=True)
        self.sub_auto_var = tk.BooleanVar(value=True)

        self.status_var = tk.StringVar(value="Listo para descargar.")
        self.progress_var = tk.DoubleVar(value=0.0)

        self._setup_style()
        self._build_ui()
        self._check_tools_on_startup()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.after(100, self._poll_queue)

    def _setup_style(self) -> None:
        style = ttk.Style(self.root)
        for theme in ("vista", "xpnative", "clam"):
            if theme in style.theme_names():
                style.theme_use(theme)
                break
        style.configure("Header.TLabel", font=("Segoe UI", 13, "bold"))
        style.configure("Section.TLabelframe.Label", font=("Segoe UI", 9, "bold"))
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 6))

    def _build_ui(self) -> None:
        main = ttk.Frame(self.root, padding=14)
        main.pack(fill=tk.BOTH, expand=True)

        # Header
        header_frame = ttk.Frame(main)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(
            header_frame,
            text="Descargador de YouTube HD + Subtítulos (.srt)",
            style="Header.TLabel",
        ).pack(side=tk.LEFT)

        # URL section
        url_frame = ttk.LabelFrame(
            main, text="1. Enlace del video de YouTube", padding=10, style="Section.TLabelframe"
        )
        url_frame.pack(fill=tk.X, pady=(0, 10))

        url_row = ttk.Frame(url_frame)
        url_row.pack(fill=tk.X)

        self.url_entry = ttk.Entry(url_row, textvariable=self.url_var, font=("Segoe UI", 10))
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        self.url_entry.bind("<Return>", lambda _e: self.start_download())

        ttk.Button(url_row, text="Pegar", command=self.paste_url, width=9).pack(
            side=tk.LEFT, padx=(0, 4)
        )
        ttk.Button(url_row, text="Limpiar", command=lambda: self.url_var.set(""), width=9).pack(
            side=tk.LEFT
        )

        # Destination folder section
        dir_frame = ttk.LabelFrame(
            main, text="2. Carpeta donde guardar", padding=10, style="Section.TLabelframe"
        )
        dir_frame.pack(fill=tk.X, pady=(0, 10))

        dir_row = ttk.Frame(dir_frame)
        dir_row.pack(fill=tk.X)

        self.dir_entry = ttk.Entry(dir_row, textvariable=self.output_dir_var, font=("Segoe UI", 10))
        self.dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        ttk.Button(dir_row, text="Cambiar carpeta...", command=self.choose_folder).pack(
            side=tk.LEFT, padx=(0, 4)
        )
        ttk.Button(dir_row, text="Default", command=self.reset_default_folder, width=8).pack(
            side=tk.LEFT, padx=(0, 4)
        )
        ttk.Button(dir_row, text="Abrir", command=self.open_output_folder, width=8).pack(
            side=tk.LEFT
        )

        # Options section
        opt_frame = ttk.LabelFrame(
            main, text="3. Calidad y subtítulos por separado", padding=10, style="Section.TLabelframe"
        )
        opt_frame.pack(fill=tk.X, pady=(0, 10))

        quality_row = ttk.Frame(opt_frame)
        quality_row.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(quality_row, text="Calidad de video:").pack(side=tk.LEFT, padx=(0, 8))
        quality_combo = ttk.Combobox(
            quality_row,
            textvariable=self.quality_var,
            values=list(QUALITY_OPTIONS.keys()),
            state="readonly",
            width=36,
        )
        quality_combo.pack(side=tk.LEFT)

        ttk.Checkbutton(
            quality_row,
            text="Solo este video (ignorar playlist)",
            variable=self.no_playlist_var,
        ).pack(side=tk.RIGHT)

        subs_row = ttk.Frame(opt_frame)
        subs_row.pack(fill=tk.X, pady=(0, 4))

        ttk.Label(subs_row, text="Subtítulos (.srt):").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Checkbutton(subs_row, text="Español", variable=self.sub_es_var).pack(
            side=tk.LEFT, padx=(0, 12)
        )
        ttk.Checkbutton(subs_row, text="Inglés", variable=self.sub_en_var).pack(
            side=tk.LEFT, padx=(0, 12)
        )
        ttk.Checkbutton(subs_row, text="Chino simplificado", variable=self.sub_zh_var).pack(
            side=tk.LEFT, padx=(0, 12)
        )

        auto_row = ttk.Frame(opt_frame)
        auto_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Checkbutton(
            auto_row,
            text="Incluir subtítulos automáticos de YouTube si el video no tiene oficiales",
            variable=self.sub_auto_var,
        ).pack(side=tk.LEFT)

        cookie_row = ttk.Frame(opt_frame)
        cookie_row.pack(fill=tk.X)
        ttk.Label(cookie_row, text="Sesión YouTube (opcional):").pack(side=tk.LEFT, padx=(0, 8))
        cookie_combo = ttk.Combobox(
            cookie_row,
            textvariable=self.cookie_mode_var,
            values=list(COOKIE_OPTIONS.keys()),
            state="readonly",
            width=30,
        )
        cookie_combo.pack(side=tk.LEFT, padx=(0, 6))
        cookie_combo.bind("<<ComboboxSelected>>", self._on_cookie_mode_change)

        self.cookie_file_btn = ttk.Button(
            cookie_row,
            text="Elegir cookies.txt...",
            command=self.choose_cookie_file,
            state=tk.DISABLED,
        )
        self.cookie_file_btn.pack(side=tk.LEFT, padx=(0, 6))

        self.cookie_file_label = ttk.Label(cookie_row, text="", foreground="#555555")
        self.cookie_file_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Action buttons
        btn_row = ttk.Frame(main)
        btn_row.pack(fill=tk.X, pady=(0, 10))

        self.download_btn = ttk.Button(
            btn_row, text="Descargar video", style="Action.TButton", command=self.start_download
        )
        self.download_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.cancel_btn = ttk.Button(
            btn_row, text="Cancelar", command=self.cancel_download, state=tk.DISABLED
        )
        self.cancel_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.update_btn = ttk.Button(
            btn_row, text="Actualizar yt-dlp", command=self.update_ytdlp
        )
        self.update_btn.pack(side=tk.RIGHT)

        # Progress bar + status
        prog_frame = ttk.Frame(main)
        prog_frame.pack(fill=tk.X, pady=(0, 8))

        self.progress_bar = ttk.Progressbar(
            prog_frame, variable=self.progress_var, maximum=100, mode="determinate"
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 4))

        ttk.Label(prog_frame, textvariable=self.status_var).pack(anchor=tk.W)

        # Log area
        log_frame = ttk.LabelFrame(
            main, text="Registro de descarga", padding=8, style="Section.TLabelframe"
        )
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=12,
            wrap=tk.WORD,
            font=("Consolas", 9),
            state=tk.DISABLED,
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

        self.url_entry.focus_set()

    def _log(self, text: str) -> None:
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, text + "\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _clear_log(self) -> None:
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.delete("1.0", tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _check_tools_on_startup(self) -> None:
        yt_dlp = find_executable("yt-dlp", self.env)
        ffmpeg = find_executable("ffmpeg", self.env)
        if yt_dlp and ffmpeg:
            self._log(f"Herramientas listas: yt-dlp y ffmpeg detectados.")
            self._log(f"Carpeta por defecto: {DEFAULT_OUTPUT_DIR}")
        else:
            missing = []
            if not yt_dlp:
                missing.append("yt-dlp")
            if not ffmpeg:
                missing.append("ffmpeg")
            self._log(f"ADVERTENCIA: No se encontró: {', '.join(missing)}.")
            self.status_var.set("Faltan herramientas requeridas.")

    def paste_url(self) -> None:
        try:
            text = self.root.clipboard_get().strip()
            if text:
                self.url_var.set(text)
        except tk.TclError:
            pass

    def choose_folder(self) -> None:
        current = self.output_dir_var.get().strip()
        initial = current if current and os.path.isdir(current) else DEFAULT_OUTPUT_DIR
        if not os.path.isdir(initial):
            initial = str(Path.home() / "Videos")
        chosen = filedialog.askdirectory(
            title="Elegir carpeta donde guardar el video",
            initialdir=initial,
        )
        if chosen:
            self.output_dir_var.set(os.path.normpath(chosen))

    def reset_default_folder(self) -> None:
        self.output_dir_var.set(DEFAULT_OUTPUT_DIR)

    def open_output_folder(self) -> None:
        folder = self.output_dir_var.get().strip() or DEFAULT_OUTPUT_DIR
        try:
            os.makedirs(folder, exist_ok=True)
            os.startfile(folder)
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo abrir la carpeta:\n{exc}")

    def _on_cookie_mode_change(self, _event=None) -> None:
        spec = COOKIE_OPTIONS.get(self.cookie_mode_var.get())
        if spec and spec[0] == "file":
            self.cookie_file_btn.configure(state=tk.NORMAL)
            if not self.cookie_file_var.get():
                self.choose_cookie_file()
        else:
            self.cookie_file_btn.configure(state=tk.DISABLED)
            self.cookie_file_label.configure(text="")

    def choose_cookie_file(self) -> None:
        path = filedialog.askopenfilename(
            title="Seleccionar archivo cookies.txt de YouTube",
            filetypes=[("Archivo de cookies", "*.txt"), ("Todos los archivos", "*.*")],
        )
        if path:
            self.cookie_file_var.set(path)
            self.cookie_file_label.configure(text=Path(path).name)

    def _set_running_state(self, running: bool) -> None:
        self.is_running = running
        self.download_btn.configure(state=tk.DISABLED if running else tk.NORMAL)
        self.update_btn.configure(state=tk.DISABLED if running else tk.NORMAL)
        self.cancel_btn.configure(state=tk.NORMAL if running else tk.DISABLED)

    def _build_command(self, url: str, output_dir: str, manifest_file: str | None = None) -> list[str]:
        self.env = build_augmented_env()
        yt_dlp = find_executable("yt-dlp", self.env)
        if not yt_dlp:
            raise FileNotFoundError(
                "No se encontró yt-dlp en el sistema. Instálalo con: winget install yt-dlp.yt-dlp"
            )

        ffmpeg = find_executable("ffmpeg", self.env)

        cmd = [
            yt_dlp,
            "--newline",
            "--windows-filenames",
            "-P",
            output_dir,
            "-o",
            OUTPUT_TEMPLATE,
        ]

        if manifest_file:
            cmd.extend(["--print-to-file", "after_move:%(filepath)s", manifest_file])

        if ffmpeg:
            cmd.extend(["--ffmpeg-location", str(Path(ffmpeg).parent)])

        deno = find_executable("deno", self.env)
        if deno:
            cmd.extend(["--js-runtimes", f"deno:{deno}"])

        if self.no_playlist_var.get():
            cmd.append("--no-playlist")

        cookie_spec = COOKIE_OPTIONS.get(self.cookie_mode_var.get())
        if cookie_spec:
            ctype, cval = cookie_spec
            if ctype == "browser" and cval:
                cmd.extend(["--cookies-from-browser", cval])
            elif ctype == "file":
                cookie_path = self.cookie_file_var.get().strip()
                if not cookie_path or not os.path.isfile(cookie_path):
                    raise FileNotFoundError(
                        "Seleccionaste 'Archivo cookies.txt...', pero no elegiste un archivo válido."
                    )
                cmd.extend(["--cookies", cookie_path])

        quality_args = QUALITY_OPTIONS[self.quality_var.get()]
        cmd.extend(quality_args)

        want_es = self.sub_es_var.get()
        want_en = self.sub_en_var.get()
        want_zh = self.sub_zh_var.get()
        include_auto = self.sub_auto_var.get()

        if want_es or want_en or want_zh:
            cmd.append("--write-subs")
            if include_auto:
                cmd.append("--write-auto-subs")
            cmd.extend(
                [
                    "--sub-langs",
                    build_ytdlp_sub_langs(want_es, want_en, want_zh, include_auto),
                    "--sub-format",
                    "vtt/best",
                    "--convert-subs",
                    "srt",
                    "--sleep-subtitles",
                    "1",
                ]
            )

        cmd.extend(["--", url])
        return cmd

    def start_download(self) -> None:
        if self.is_running:
            return

        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Falta el enlace", "Pega primero un enlace de YouTube.")
            self.url_entry.focus_set()
            return

        output_dir = self.output_dir_var.get().strip() or DEFAULT_OUTPUT_DIR
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as exc:
            messagebox.showerror("Carpeta inválida", f"No se pudo crear la carpeta:\n{exc}")
            return

        tmp_fd, manifest_file = tempfile.mkstemp(prefix="ytdlp_saved_", suffix=".txt")
        os.close(tmp_fd)
        staging_dir = create_staging_dir(output_dir)
        try:
            cmd = self._build_command(url, str(staging_dir), manifest_file=manifest_file)
        except FileNotFoundError as exc:
            try:
                os.unlink(manifest_file)
            except OSError:
                pass
            cleanup_staging_dir(staging_dir, output_dir)
            messagebox.showerror("Falta yt-dlp", str(exc))
            return

        sub_prefs = (
            self.sub_es_var.get(),
            self.sub_en_var.get(),
            self.sub_zh_var.get(),
            self.sub_auto_var.get(),
        )

        self._clear_log()
        self._log(f"Guardando en: {output_dir}")
        self._log(f"Enlace: {url}")
        self._log("-" * 60)

        self.cancel_requested = False
        self.progress_var.set(0.0)
        self.progress_bar.configure(mode="indeterminate")
        self.progress_bar.start(12)
        self.status_var.set("Obteniendo información del video...")
        self._set_running_state(True)

        thread = threading.Thread(
            target=self._run_subprocess,
            args=(cmd, "download", manifest_file, sub_prefs, staging_dir, output_dir),
            daemon=True,
        )
        thread.start()

    def update_ytdlp(self) -> None:
        if self.is_running:
            return

        self.env = build_augmented_env()
        winget = find_executable("winget", self.env)
        yt_dlp = find_executable("yt-dlp", self.env)

        if winget:
            cmd = [
                winget,
                "upgrade",
                "--id",
                "yt-dlp.yt-dlp",
                "--exact",
                "--accept-source-agreements",
                "--accept-package-agreements",
            ]
        elif yt_dlp:
            cmd = [yt_dlp, "-U"]
        else:
            messagebox.showerror("Error", "No se encontró winget ni yt-dlp.")
            return

        self._clear_log()
        self._log("Buscando actualizaciones de yt-dlp...")
        self.cancel_requested = False
        self.progress_bar.configure(mode="indeterminate")
        self.progress_bar.start(12)
        self.status_var.set("Actualizando yt-dlp...")
        self._set_running_state(True)

        thread = threading.Thread(
            target=self._run_subprocess, args=(cmd, "update"), daemon=True
        )
        thread.start()

    def cancel_download(self) -> None:
        if self.process and self.process.poll() is None:
            self.cancel_requested = True
            self.status_var.set("Cancelando...")
            kill_process_tree(self.process)

    def _run_subprocess(
        self,
        cmd: list[str],
        mode: str,
        manifest_file: str | None = None,
        sub_prefs: tuple[bool, bool, bool, bool] | None = None,
        staging_dir: Path | None = None,
        final_output_dir: str | None = None,
    ) -> None:
        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                env=self.env,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            self.process = proc

            assert proc.stdout is not None
            for raw_bytes in proc.stdout:
                try:
                    line = raw_bytes.decode("utf-8")
                except UnicodeDecodeError:
                    line = raw_bytes.decode("cp1252", errors="replace")
                line = line.rstrip("\r\n")
                if line:
                    self.msg_queue.put(("line", line))

            returncode = proc.wait()

            if (
                mode == "download"
                and returncode == 0
                and not self.cancel_requested
                and manifest_file
                and sub_prefs
            ):
                want_es, want_en, want_zh, include_auto = sub_prefs
                mpath = Path(manifest_file)
                if mpath.is_file():
                    saved_lines = [
                        ln.strip()
                        for ln in mpath.read_text(encoding="utf-8", errors="replace").splitlines()
                        if ln.strip()
                    ]
                    for fp in saved_lines:
                        vp = Path(fp)
                        if vp.is_file():
                            if include_auto and (want_es or want_en or want_zh):
                                subtitulos_helper.ensure_requested_subtitles(
                                    vp.parent,
                                    vp.stem,
                                    want_es=want_es,
                                    want_en=want_en,
                                    want_zh=want_zh,
                                    log_cb=lambda msg: self.msg_queue.put(("line", msg)),
                                )
                            if final_output_dir:
                                final_vp = finalize_staged_video(vp, final_output_dir)
                                self.msg_queue.put(("line", f"[Entrega] Video completo movido a: {final_vp.parent}"))
                                qmsg = format_quality_log(probe_video_quality(final_vp, self.env))
                                if qmsg:
                                    self.msg_queue.put(("line", qmsg))

            self.msg_queue.put(("done", (returncode, mode)))
        except Exception as exc:
            self.msg_queue.put(("error", str(exc)))
        finally:
            self.process = None
            if manifest_file:
                try:
                    os.unlink(manifest_file)
                except OSError:
                    pass
            if staging_dir and final_output_dir:
                cleanup_staging_dir(staging_dir, final_output_dir)

    def _poll_queue(self) -> None:
        progress_re = re.compile(r"\[download\]\s+(\d+(?:\.\d+)?)%")
        try:
            while True:
                kind, payload = self.msg_queue.get_nowait()
                if kind == "line":
                    self._log(payload)
                    m = progress_re.search(payload)
                    if m:
                        pct = float(m.group(1))
                        if str(self.progress_bar.cget("mode")) != "determinate":
                            self.progress_bar.stop()
                            self.progress_bar.configure(mode="determinate")
                        self.progress_var.set(pct)
                        self.status_var.set(f"Descargando... {pct:.1f}%")
                    elif "Writing video subtitles to:" in payload:
                        self.status_var.set("Descargando subtítulos...")
                    elif "[SubtitlesConvertor]" in payload:
                        self.status_var.set("Convirtiendo subtítulos a .srt...")
                    elif "[Subtítulos]" in payload:
                        self.status_var.set(payload.replace("[Subtítulos] ", ""))
                    elif "[Merger]" in payload or "Merging formats" in payload:
                        self.status_var.set("Uniendo video HD y audio en MP4...")
                    elif "Sign in to confirm" in payload:
                        self._log(
                            "SUGERENCIA: YouTube pidió iniciar sesión. En 'Sesión YouTube (opcional)' "
                            "elige tu navegador (por ejemplo Firefox) o un archivo cookies.txt exportado."
                        )
                elif kind == "done":
                    returncode, mode = payload
                    self.progress_bar.stop()
                    self.progress_bar.configure(mode="determinate")
                    self._set_running_state(False)

                    if self.cancel_requested:
                        self.progress_var.set(0.0)
                        self.status_var.set("Operación cancelada por el usuario.")
                        self._log("\n[Cancelado]")
                    elif mode == "update":
                        self.progress_var.set(100.0)
                        self.status_var.set("Actualización finalizada.")
                    elif returncode == 0:
                        self.progress_var.set(100.0)
                        self.status_var.set("¡Descarga completada con éxito!")
                        self._log("\n¡Listo! Video y subtítulos guardados en la carpeta seleccionada.")
                    else:
                        self.status_var.set(f"Error en la descarga (código {returncode}). Revisa el registro.")
                        messagebox.showerror(
                            "Error en la descarga",
                            "Hubo un problema al descargar el video. Revisa los detalles en el registro.",
                        )
                elif kind == "error":
                    self.progress_bar.stop()
                    self.progress_bar.configure(mode="determinate")
                    self._set_running_state(False)
                    self.status_var.set("Error inesperado.")
                    self._log(f"ERROR: {payload}")
                    messagebox.showerror("Error", payload)
        except queue.Empty:
            pass

        self.root.after(80, self._poll_queue)

    def _on_close(self) -> None:
        if self.is_running and self.process and self.process.poll() is None:
            if not messagebox.askyesno(
                "Descarga en curso",
                "Hay una descarga en progreso. ¿Quieres cancelarla y salir?",
            ):
                return
            kill_process_tree(self.process)
        self.root.destroy()


def main() -> None:
    enable_dpi_awareness()
    root = tk.Tk()
    YouTubeDownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
