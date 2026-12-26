import json
import os
import re
import socket
import subprocess
import tempfile
import threading
import time
import uuid
from collections import deque
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import descargador_youtube as core
import subtitulos_helper

HOST = os.environ.get("CHINOTV_DL_HOST", "127.0.0.1")
PORT = int(os.environ.get("CHINOTV_DL_PORT", "8766"))
USER_HOME = Path.home().resolve()
APP_DIR = Path(__file__).resolve().parent
LOCAL_COOKIES_FILE = APP_DIR / "cookies.txt"


def _default_cookie_mode() -> str:
    """Lee el navegador preferido de config.json si el Panel de Control lo guardo."""
    for candidate in (APP_DIR.parent / "config.json", Path(os.environ.get("CHINOTV_DATOS", "")) / "config.json"):
        if candidate.is_file():
            try:
                cfg = json.loads(candidate.read_text(encoding="utf-8"))
                mode = (cfg.get("descargador") or {}).get("cookie_mode")
                if mode in core.COOKIE_OPTIONS:
                    return mode
            except Exception:
                pass
    return "Firefox (sesión del navegador)"

QUICK_FOLDERS = [
    ("Zimu Subtitler (Default)", core.DEFAULT_OUTPUT_DIR),
    ("Videos", str(USER_HOME / "Videos")),
    ("Descargas", str(USER_HOME / "Downloads")),
]


def is_path_allowed(target: Path) -> bool:
    try:
        resolved = target.resolve()
        return resolved == USER_HOME or USER_HOME in resolved.parents
    except Exception:
        return False


def get_local_ips() -> list[tuple[str, str]]:
    """Return list of (label, ip) for LAN and Tailscale interfaces."""
    results: list[tuple[str, str]] = []
    try:
        out = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "Get-NetIPAddress -AddressFamily IPv4 | "
                "Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' -and $_.PrefixOrigin -ne 'WellKnown' } | "
                "ForEach-Object { \"$($_.InterfaceAlias)|$($_.IPAddress)\" }",
            ],
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=subprocess.CREATE_NO_WINDOW,
            timeout=5,
        )
        for line in out.splitlines():
            if "|" in line:
                iface, ip = line.strip().split("|", 1)
                if ip:
                    results.append((iface.strip(), ip.strip()))
    except Exception:
        pass

    if not results:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            results.append(("Red local", s.getsockname()[0]))
            s.close()
        except Exception:
            results.append(("Local", "127.0.0.1"))
    return results


class DownloadManager:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.queue: deque[dict] = deque()
        self.history: deque[dict] = deque(maxlen=15)
        self.current_job: dict | None = None
        self.current_proc: subprocess.Popen | None = None
        self.cancel_requested = False
        self.wakeup = threading.Event()
        self.worker = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker.start()

    def enqueue(self, payload: dict) -> dict:
        url = str(payload.get("url", "")).strip()
        if not url or not re.match(r"^https?://", url, re.IGNORECASE):
            raise ValueError("Ingresa un enlace válido que empiece por http:// o https://")

        output_dir_raw = str(payload.get("output_dir", core.DEFAULT_OUTPUT_DIR)).strip()
        output_dir = Path(output_dir_raw or core.DEFAULT_OUTPUT_DIR).resolve()
        if not is_path_allowed(output_dir):
            raise ValueError(f"Por seguridad, la carpeta debe estar dentro de {USER_HOME}")

        quality = str(payload.get("quality", "Full HD 1080p (MP4 - Recomendado)"))
        if quality not in core.QUALITY_OPTIONS:
            quality = "Full HD 1080p (MP4 - Recomendado)"

        cookie_mode = str(payload.get("cookie_mode") or _default_cookie_mode())
        if cookie_mode not in core.COOKIE_OPTIONS:
            cookie_mode = _default_cookie_mode()

        job = {
            "id": uuid.uuid4().hex[:8],
            "url": url,
            "output_dir": str(output_dir),
            "quality": quality,
            "no_playlist": bool(payload.get("no_playlist", True)),
            "sub_es": bool(payload.get("sub_es", True)),
            "sub_en": bool(payload.get("sub_en", True)),
            "sub_zh": bool(payload.get("sub_zh", True)),
            "sub_auto": bool(payload.get("sub_auto", True)),
            "cookie_mode": cookie_mode,
            "status": "queued",
            "status_text": "En cola...",
            "progress": 0.0,
            "title": "",
            "files": [],
            "video_quality": None,
            "logs": [],
            "created_at": time.strftime("%H:%M:%S"),
            "error": "",
        }

        with self.lock:
            self.queue.append(job)
        self.wakeup.set()
        return job

    def remove_queued(self, job_id: str) -> bool:
        with self.lock:
            for item in list(self.queue):
                if item["id"] == job_id:
                    self.queue.remove(item)
                    return True
        return False

    def cancel_current(self) -> bool:
        with self.lock:
            if self.current_proc and self.current_proc.poll() is None:
                self.cancel_requested = True
                if self.current_job:
                    self.current_job["status_text"] = "Cancelando..."
                core.kill_process_tree(self.current_proc)
                return True
        return False

    def get_snapshot(self) -> dict:
        env = core.build_augmented_env()
        with self.lock:
            current = dict(self.current_job) if self.current_job else None
            if current:
                current["logs"] = list(current["logs"][-100:])
                current["files"] = list(current["files"])
            queued = [
                {
                    "id": j["id"],
                    "url": j["url"],
                    "output_dir": j["output_dir"],
                    "quality": j["quality"],
                    "created_at": j["created_at"],
                }
                for j in self.queue
            ]
            history = [
                {
                    "id": j["id"],
                    "url": j["url"],
                    "title": j["title"],
                    "output_dir": j["output_dir"],
                    "status": j["status"],
                    "status_text": j["status_text"],
                    "files": list(j["files"]),
                    "video_quality": j.get("video_quality"),
                    "created_at": j["created_at"],
                    "error": j["error"],
                }
                for j in self.history
            ]

        return {
            "current": current,
            "queue": queued,
            "history": history,
            "default_dir": core.DEFAULT_OUTPUT_DIR,
            "cookies_txt_present": LOCAL_COOKIES_FILE.is_file(),
            "tools": {
                "yt_dlp": bool(core.find_executable("yt-dlp", env)),
                "ffmpeg": bool(core.find_executable("ffmpeg", env)),
                "deno": bool(core.find_executable("deno", env)),
            },
        }

    def _build_command(self, job: dict, env: dict, manifest_file: str, download_dir: str | None = None) -> list[str]:
        yt_dlp = core.find_executable("yt-dlp", env)
        if not yt_dlp:
            raise FileNotFoundError("No se encontró yt-dlp en la PC.")
        ffmpeg = core.find_executable("ffmpeg", env)

        cmd = [
            yt_dlp,
            "--newline",
            "--windows-filenames",
            "-P",
            download_dir or job["output_dir"],
            "-o",
            core.OUTPUT_TEMPLATE,
            "--print-to-file",
            "after_move:%(filepath)s",
            manifest_file,
        ]

        if ffmpeg:
            cmd.extend(["--ffmpeg-location", str(Path(ffmpeg).parent)])

        deno = core.find_executable("deno", env)
        if deno:
            cmd.extend(["--js-runtimes", f"deno:{deno}"])

        if job["no_playlist"]:
            cmd.append("--no-playlist")

        cookie_spec = core.COOKIE_OPTIONS.get(job["cookie_mode"])
        if cookie_spec:
            ctype, cval = cookie_spec
            if ctype == "browser" and cval:
                cmd.extend(["--cookies-from-browser", cval])
            elif ctype == "file":
                if not LOCAL_COOKIES_FILE.is_file():
                    raise FileNotFoundError(
                        f"No existe {LOCAL_COOKIES_FILE}. Guarda tu archivo cookies.txt en la carpeta del programa."
                    )
                cmd.extend(["--cookies", str(LOCAL_COOKIES_FILE)])

        cmd.extend(core.QUALITY_OPTIONS[job["quality"]])

        if job["sub_es"] or job["sub_en"] or job["sub_zh"]:
            cmd.append("--write-subs")
            if job["sub_auto"]:
                cmd.append("--write-auto-subs")
            cmd.extend(
                [
                    "--sub-langs",
                    core.build_ytdlp_sub_langs(
                        job["sub_es"], job["sub_en"], job["sub_zh"], job["sub_auto"]
                    ),
                    "--sub-format",
                    "vtt/best",
                    "--convert-subs",
                    "srt",
                    "--sleep-subtitles",
                    "1",
                ]
            )

        cmd.extend(["--", job["url"]])
        return cmd

    def _worker_loop(self) -> None:
        progress_re = re.compile(r"\[download\]\s+(\d+(?:\.\d+)?)%")
        dest_re = re.compile(r"Destination:\s+(.+)$")
        merge_re = re.compile(r'Merging formats into "(.+)"')
        sub_re = re.compile(r"Writing video subtitles to:\s+(.+)$")

        while True:
            job = None
            with self.lock:
                if self.queue:
                    job = self.queue.popleft()
                    job["status"] = "running"
                    job["status_text"] = "Preparando descarga..."
                    self.current_job = job
                    self.cancel_requested = False

            if job is None:
                self.wakeup.wait(timeout=1.0)
                self.wakeup.clear()
                continue

            manifest_file = None
            staging_dir = None
            final_output_dir = job["output_dir"]
            try:
                os.makedirs(final_output_dir, exist_ok=True)
                staging_dir = core.create_staging_dir(final_output_dir)
                env = core.build_augmented_env()
                tmp_fd, manifest_file = tempfile.mkstemp(prefix="ytdlp_mob_", suffix=".txt")
                os.close(tmp_fd)
                cmd = self._build_command(job, env, manifest_file, download_dir=str(staging_dir))

                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    env=env,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
                with self.lock:
                    self.current_proc = proc

                assert proc.stdout is not None
                for raw_bytes in proc.stdout:
                    try:
                        line = raw_bytes.decode("utf-8")
                    except UnicodeDecodeError:
                        line = raw_bytes.decode("cp1252", errors="replace")
                    line = line.rstrip("\r\n")
                    if not line:
                        continue

                    with self.lock:
                        job["logs"].append(line)
                        if len(job["logs"]) > 200:
                            job["logs"] = job["logs"][-200:]

                        m_prog = progress_re.search(line)
                        if m_prog:
                            pct = float(m_prog.group(1))
                            job["progress"] = pct
                            job["status_text"] = f"Descargando... {pct:.1f}%"
                        elif "Writing video subtitles to:" in line:
                            job["status_text"] = "Descargando subtítulos..."
                        elif "[SubtitlesConvertor]" in line:
                            job["status_text"] = "Convirtiendo subtítulos a .srt..."
                        elif "[Merger]" in line or "Merging formats" in line:
                            job["status_text"] = "Uniendo video HD y audio en MP4..."
                        elif "Sign in to confirm" in line:
                            job["logs"].append(
                                "SUGERENCIA: YouTube pidió confirmar sesión. Prueba elegir Firefox o cookies.txt en 'Sesión YouTube'."
                            )

                rc = proc.wait()

                # Post-process subtitles locally (zh-TW -> zh-Hans and translate missing ES/EN)
                saved_videos: list[Path] = []
                if rc == 0 and not self.cancel_requested and manifest_file and Path(manifest_file).is_file():
                    for ln in Path(manifest_file).read_text(encoding="utf-8", errors="replace").splitlines():
                        p = Path(ln.strip())
                        if p.is_file():
                            saved_videos.append(p)

                all_saved_files: list[str] = []
                final_videos: list[Path] = []
                last_quality: dict | None = None
                if rc == 0 and not self.cancel_requested and saved_videos:
                    def _sub_log(msg: str) -> None:
                        with self.lock:
                            job["logs"].append(msg)
                            job["status_text"] = msg.replace("[Subtítulos] ", "")

                    for vp in saved_videos:
                        if job["sub_auto"] and (job["sub_es"] or job["sub_en"] or job["sub_zh"]):
                            srts = subtitulos_helper.ensure_requested_subtitles(
                                vp.parent,
                                vp.stem,
                                want_es=job["sub_es"],
                                want_en=job["sub_en"],
                                want_zh=job["sub_zh"],
                                log_cb=_sub_log,
                            )
                        else:
                            srts = [p.name for p in sorted(vp.parent.glob("*.srt"))]
                        final_vp = core.finalize_staged_video(vp, final_output_dir)
                        final_videos.append(final_vp)
                        all_saved_files.append(final_vp.name)
                        all_saved_files.extend(srts)
                        qinfo = core.probe_video_quality(final_vp, env)
                        if qinfo:
                            last_quality = qinfo
                        qmsg = core.format_quality_log(qinfo)
                        with self.lock:
                            job["logs"].append(f"[Entrega] Video completo movido a: {final_vp.parent}")
                            if qmsg:
                                job["logs"].append(qmsg)

                with self.lock:
                    self.current_proc = None
                    if self.cancel_requested:
                        job["status"] = "cancelled"
                        job["status_text"] = "Cancelado"
                    elif rc == 0:
                        job["status"] = "done"
                        job["progress"] = 100.0
                        job["video_quality"] = last_quality
                        if last_quality and last_quality.get("low_res"):
                            job["status_text"] = f"Completado · ⚠ {last_quality['tag']} (baja calidad)"
                        elif last_quality:
                            job["status_text"] = f"Completado · {last_quality['tag']}"
                        else:
                            job["status_text"] = "Completado"
                        if final_videos:
                            job["title"] = final_videos[-1].stem
                            job["output_dir"] = str(final_videos[-1].parent)
                        job["files"] = list(dict.fromkeys(all_saved_files))
                    else:
                        job["status"] = "error"
                        job["status_text"] = f"Error (código {rc})"
                        last_err = next(
                            (l for l in reversed(job["logs"]) if "ERROR:" in l),
                            "Revisa el registro para ver el detalle.",
                        )
                        job["error"] = last_err
                    self.history.appendleft(job)
                    self.current_job = None
            except Exception as exc:
                with self.lock:
                    self.current_proc = None
                    job["status"] = "error"
                    job["status_text"] = "Error"
                    job["error"] = str(exc)
                    job["logs"].append(f"ERROR: {exc}")
                    self.history.appendleft(job)
                    self.current_job = None
            finally:
                if manifest_file:
                    try:
                        os.unlink(manifest_file)
                    except OSError:
                        pass
                core.cleanup_staging_dir(staging_dir, final_output_dir)


MANAGER = DownloadManager()

MANIFEST_JSON = json.dumps(
    {
        "name": "YouTube HD PC",
        "short_name": "YouTube PC",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0f172a",
        "theme_color": "#0f172a",
        "icons": [
            {
                "src": "/icon.svg",
                "sizes": "any",
                "type": "image/svg+xml",
                "purpose": "any maskable",
            }
        ],
    },
    ensure_ascii=False,
)

ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <rect width="128" height="128" rx="28" fill="#0f172a"/>
  <rect x="16" y="28" width="96" height="68" rx="18" fill="#ef4444"/>
  <polygon points="54,48 54,76 80,62" fill="#ffffff"/>
  <rect x="34" y="102" width="60" height="8" rx="4" fill="#38bdf8"/>
</svg>"""

HTML_PAGE = r"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1">
  <meta name="theme-color" content="#0f172a">
  <title>YouTube HD → PC</title>
  <link rel="manifest" href="/manifest.json">
  <link rel="icon" href="/icon.svg" type="image/svg+xml">
  <style>
    :root {
      --bg: #0f172a;
      --card: #1e293b;
      --card-2: #0b1222;
      --border: #334155;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #ef4444;
      --accent-hover: #dc2626;
      --blue: #38bdf8;
      --green: #22c55e;
      --amber: #f59e0b;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 14px 14px 40px;
      line-height: 1.4;
    }
    .wrap { max-width: 600px; margin: 0 auto; }
    header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 14px;
    }
    h1 {
      font-size: 1.2rem;
      margin: 0;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .badge {
      font-size: 0.72rem;
      padding: 3px 8px;
      border-radius: 999px;
      background: #14532d;
      color: #86efac;
      font-weight: 600;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 14px;
      margin-bottom: 12px;
    }
    label.title {
      display: block;
      font-size: 0.82rem;
      color: var(--muted);
      font-weight: 600;
      margin-bottom: 6px;
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }
    input[type="text"], input[type="url"], select {
      width: 100%;
      background: var(--card-2);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 11px 12px;
      font-size: 0.96rem;
      outline: none;
    }
    input:focus, select:focus { border-color: var(--blue); }
    .row { display: flex; gap: 8px; align-items: center; }
    .row > .grow { flex: 1; }
    button {
      border: none;
      border-radius: 10px;
      padding: 11px 14px;
      font-size: 0.92rem;
      font-weight: 600;
      cursor: pointer;
      color: var(--text);
      background: #334155;
      touch-action: manipulation;
    }
    button:active { transform: scale(0.98); }
    button.primary {
      width: 100%;
      background: var(--accent);
      padding: 14px;
      font-size: 1rem;
      margin-top: 6px;
    }
    button.primary:hover { background: var(--accent-hover); }
    button.secondary { background: #263449; border: 1px solid var(--border); }
    button.danger { background: #7f1d1d; color: #fecaca; }
    button.sm { padding: 7px 10px; font-size: 0.82rem; border-radius: 8px; }
    .chips {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 8px;
    }
    .chip {
      background: #263449;
      border: 1px solid var(--border);
      color: #cbd5e1;
      padding: 5px 10px;
      border-radius: 999px;
      font-size: 0.8rem;
      cursor: pointer;
    }
    .checks {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      margin: 8px 0;
    }
    .check-pill {
      display: flex;
      align-items: center;
      gap: 6px;
      background: var(--card-2);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 9px 10px;
      font-size: 0.86rem;
      cursor: pointer;
    }
    .check-line {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 0.86rem;
      color: #cbd5e1;
      margin-top: 8px;
      cursor: pointer;
    }
    input[type="checkbox"] {
      width: 18px;
      height: 18px;
      accent-color: var(--blue);
      margin: 0;
    }
    .progress-track {
      width: 100%;
      height: 10px;
      background: var(--card-2);
      border-radius: 999px;
      overflow: hidden;
      margin: 10px 0 6px;
    }
    .progress-fill {
      height: 100%;
      width: 0%;
      background: linear-gradient(90deg, var(--blue), var(--green));
      transition: width 0.25s ease;
    }
    .muted { color: var(--muted); font-size: 0.84rem; }
    .log-box {
      background: #020617;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px;
      font-family: ui-monospace, Consolas, monospace;
      font-size: 0.75rem;
      max-height: 170px;
      overflow-y: auto;
      white-space: pre-wrap;
      word-break: break-word;
      color: #cbd5e1;
      margin-top: 8px;
    }
    .item {
      border-top: 1px solid var(--border);
      padding: 10px 0;
    }
    .item:first-child { border-top: none; padding-top: 2px; }
    .status-done { color: var(--green); font-weight: 700; }
    .status-error { color: #f87171; font-weight: 700; }
    .status-cancelled { color: var(--amber); font-weight: 700; }
    .files-list {
      margin-top: 4px;
      font-size: 0.78rem;
      color: #93c5fd;
      word-break: break-word;
    }
    .toast {
      position: fixed;
      bottom: 16px;
      left: 50%;
      transform: translateX(-50%);
      background: #0ea5e9;
      color: #082f49;
      font-weight: 700;
      padding: 10px 16px;
      border-radius: 999px;
      box-shadow: 0 8px 24px rgba(0,0,0,0.45);
      display: none;
      z-index: 50;
      max-width: 90%;
      text-align: center;
    }
    /* Modal folder browser */
    .modal-bg {
      position: fixed;
      inset: 0;
      background: rgba(2, 6, 23, 0.82);
      display: none;
      align-items: flex-end;
      justify-content: center;
      z-index: 40;
      padding: 12px;
    }
    .modal {
      width: 100%;
      max-width: 560px;
      max-height: 82vh;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .folder-list {
      overflow-y: auto;
      max-height: 44vh;
      border: 1px solid var(--border);
      border-radius: 10px;
      background: var(--card-2);
    }
    .folder-row {
      padding: 11px 12px;
      border-bottom: 1px solid #1e293b;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 0.92rem;
    }
    .folder-row:last-child { border-bottom: none; }
    .folder-row:hover { background: #1e293b; }
    details summary {
      cursor: pointer;
      color: var(--muted);
      font-size: 0.85rem;
      font-weight: 600;
      user-select: none;
    }
    @media (max-width: 420px) {
      .checks { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>📺 YouTube HD → PC</h1>
    <span class="badge" id="connBadge">Conectado</span>
  </header>

  <div class="card">
    <label class="title" for="urlInput">1. Enlace de YouTube</label>
    <div class="row">
      <input id="urlInput" class="grow" type="url" placeholder="Pega aquí el link de YouTube..." autocomplete="off">
      <button type="button" class="secondary" onclick="pasteUrl()">Pegar</button>
      <button type="button" class="secondary" onclick="document.getElementById('urlInput').value=''">✕</button>
    </div>

    <div style="margin-top: 12px;">
      <label class="title" for="dirInput">2. Guardar en carpeta de la PC</label>
      <div class="row">
        <input id="dirInput" class="grow" type="text" value="">
        <button type="button" class="secondary" onclick="openFolderModal()">Explorar</button>
      </div>
      <div class="chips" id="quickChips"></div>
    </div>

    <div style="margin-top: 12px;">
      <label class="title">3. Subtítulos separados (.srt)</label>
      <div class="checks">
        <label class="check-pill"><input type="checkbox" id="subEs" checked> Español</label>
        <label class="check-pill"><input type="checkbox" id="subEn" checked> Inglés</label>
        <label class="check-pill"><input type="checkbox" id="subZh" checked> Chino simp.</label>
      </div>
      <label class="check-line">
        <input type="checkbox" id="subAuto" checked>
        Incluir subtítulos automáticos si no hay oficiales
      </label>
    </div>

    <details style="margin-top: 12px;">
      <summary>Opciones avanzadas (calidad, playlist, sesión)</summary>
      <div style="margin-top: 10px;">
        <label class="title" for="qualitySelect">Calidad de video</label>
        <select id="qualitySelect">
          <option value="Full HD 1080p (MP4 - Recomendado)">Full HD 1080p (MP4 - Recomendado)</option>
          <option value="Máxima calidad disponible (hasta 4K)">Máxima calidad disponible (hasta 4K)</option>
          <option value="HD 720p (MP4 - más liviano)">HD 720p (MP4 - más liviano)</option>
        </select>
        <label class="check-line">
          <input type="checkbox" id="noPlaylist" checked>
          Solo este video (ignorar playlist si el link tiene una)
        </label>
        <div style="margin-top: 10px;">
          <label class="title" for="cookieSelect">Sesión YouTube (si pide verificar)</label>
          <select id="cookieSelect">
            <option value="Firefox (sesión del navegador)" selected>Firefox (sesión de la PC)</option>
            <option value="Ninguna (por defecto)">Ninguna (sin cookies)</option>
            <option value="Edge (sesión del navegador)">Edge (sesión de la PC)</option>
            <option value="Chrome (sesión del navegador)">Chrome (sesión de la PC)</option>
            <option value="Brave (sesión del navegador)">Brave (sesión de la PC)</option>
            <option value="Archivo cookies.txt...">Archivo cookies.txt (en carpeta del programa)</option>
          </select>
        </div>
      </div>
    </details>

    <button type="button" class="primary" id="downloadBtn" onclick="startDownload()">
      ⬇ Descargar en mi PC
    </button>
  </div>

  <div class="card" id="activeCard" style="display:none;">
    <div class="row" style="justify-content:space-between;">
      <strong id="activeStatus">Descargando...</strong>
      <button type="button" class="danger sm" onclick="cancelDownload()">Cancelar</button>
    </div>
    <div class="muted" id="activeMeta" style="margin-top:4px; word-break:break-all;"></div>
    <div class="progress-track"><div class="progress-fill" id="progressFill"></div></div>
    <details>
      <summary>Ver registro técnico</summary>
      <div class="log-box" id="logBox"></div>
    </details>
  </div>

  <div class="card" id="queueCard" style="display:none;">
    <label class="title">En cola</label>
    <div id="queueList"></div>
  </div>

  <div class="card" id="historyCard" style="display:none;">
    <label class="title">Últimas descargas</label>
    <div id="historyList"></div>
  </div>
</div>

<!-- Folder browser modal -->
<div class="modal-bg" id="folderModal">
  <div class="modal">
    <div class="row" style="justify-content:space-between;">
      <strong>Elegir carpeta en la PC</strong>
      <button type="button" class="secondary sm" onclick="closeFolderModal()">Cerrar</button>
    </div>
    <div class="muted" id="modalCurrentPath" style="word-break:break-all;"></div>
    <div class="folder-list" id="folderList"></div>
    <div class="row">
      <input id="newFolderName" class="grow" type="text" placeholder="Nueva subcarpeta (ej: Serie 1)">
      <button type="button" class="secondary sm" onclick="createSubfolder()">+ Crear</button>
    </div>
    <button type="button" class="primary" style="margin-top:0;" onclick="selectModalFolder()">
      Usar esta carpeta
    </button>
  </div>
</div>

<div class="toast" id="toast"></div>

<script>
  const QUICK_FOLDERS = __QUICK_FOLDERS_JSON__;
  let defaultDir = __DEFAULT_DIR_JSON__;
  let modalPath = defaultDir;

  function showToast(msg) {
    const t = document.getElementById("toast");
    t.textContent = msg;
    t.style.display = "block";
    clearTimeout(t._timer);
    t._timer = setTimeout(() => { t.style.display = "none"; }, 2600);
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, c => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    }[c]));
  }

  function init() {
    const savedDir = localStorage.getItem("yt_pc_output_dir");
    document.getElementById("dirInput").value = savedDir || defaultDir;

    const savedCookie = localStorage.getItem("yt_pc_cookie_mode_v2");
    if (savedCookie) document.getElementById("cookieSelect").value = savedCookie;

    const params = new URLSearchParams(window.location.search);
    const sharedUrl = params.get("url") || params.get("text");
    if (sharedUrl) {
      const m = sharedUrl.match(/https?:\/\/\S+/);
      document.getElementById("urlInput").value = m ? m[0] : sharedUrl;
    }

    const chips = document.getElementById("quickChips");
    QUICK_FOLDERS.forEach(([label, path]) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip";
      btn.textContent = label;
      btn.onclick = () => {
        document.getElementById("dirInput").value = path;
        localStorage.setItem("yt_pc_output_dir", path);
        showToast("Carpeta: " + label);
      };
      chips.appendChild(btn);
    });

    pollStatus();
    setInterval(pollStatus, 1500);
  }

  async function pasteUrl() {
    try {
      const text = await navigator.clipboard.readText();
      if (text) {
        const m = text.match(/https?:\/\/\S+/);
        document.getElementById("urlInput").value = m ? m[0] : text.trim();
        showToast("Enlace pegado");
      }
    } catch (e) {
      document.getElementById("urlInput").focus();
      showToast("Mantén pulsado el campo y toca Pegar");
    }
  }

  async function startDownload() {
    const url = document.getElementById("urlInput").value.trim();
    const output_dir = document.getElementById("dirInput").value.trim() || defaultDir;
    const cookie_mode = document.getElementById("cookieSelect").value;
    if (!url) {
      showToast("Pega primero un enlace de YouTube");
      document.getElementById("urlInput").focus();
      return;
    }
    localStorage.setItem("yt_pc_output_dir", output_dir);
    localStorage.setItem("yt_pc_cookie_mode_v2", cookie_mode);

    const payload = {
      url,
      output_dir,
      quality: document.getElementById("qualitySelect").value,
      no_playlist: document.getElementById("noPlaylist").checked,
      sub_es: document.getElementById("subEs").checked,
      sub_en: document.getElementById("subEn").checked,
      sub_zh: document.getElementById("subZh").checked,
      sub_auto: document.getElementById("subAuto").checked,
      cookie_mode,
    };

    try {
      const res = await fetch("/api/download", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) {
        showToast(data.error || "Error al iniciar descarga");
        return;
      }
      document.getElementById("urlInput").value = "";
      showToast("¡Enviado a tu PC!");
      pollStatus();
    } catch (e) {
      showToast("No se pudo conectar con la PC");
    }
  }

  async function cancelDownload() {
    await fetch("/api/cancel", { method: "POST" });
    showToast("Cancelando descarga...");
    pollStatus();
  }

  async function removeQueued(id) {
    await fetch("/api/queue/remove", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id }),
    });
    pollStatus();
  }

  async function pollStatus() {
    const badge = document.getElementById("connBadge");
    try {
      const res = await fetch("/api/status");
      const data = await res.json();
      badge.textContent = "PC conectada";
      badge.style.background = "#14532d";
      badge.style.color = "#86efac";

      // Active job
      const activeCard = document.getElementById("activeCard");
      if (data.current) {
        activeCard.style.display = "block";
        document.getElementById("activeStatus").textContent = data.current.status_text;
        document.getElementById("activeMeta").textContent =
          (data.current.title || data.current.url) + " → " + data.current.output_dir;
        document.getElementById("progressFill").style.width =
          Math.max(4, Math.min(100, data.current.progress || 0)) + "%";
        const logBox = document.getElementById("logBox");
        logBox.textContent = (data.current.logs || []).join("\n");
        logBox.scrollTop = logBox.scrollHeight;
      } else {
        activeCard.style.display = "none";
      }

      // Queue
      const queueCard = document.getElementById("queueCard");
      const queueList = document.getElementById("queueList");
      if (data.queue && data.queue.length > 0) {
        queueCard.style.display = "block";
        queueList.innerHTML = data.queue.map(q => `
          <div class="item row" style="justify-content:space-between;">
            <div class="grow" style="min-width:0;">
              <div style="font-size:0.86rem; word-break:break-all;">${escapeHtml(q.url)}</div>
              <div class="muted">${escapeHtml(q.output_dir)}</div>
            </div>
            <button type="button" class="secondary sm" onclick="removeQueued('${q.id}')">Quitar</button>
          </div>
        `).join("");
      } else {
        queueCard.style.display = "none";
      }

      // History
      const historyCard = document.getElementById("historyCard");
      const historyList = document.getElementById("historyList");
      if (data.history && data.history.length > 0) {
        historyCard.style.display = "block";
        historyList.innerHTML = data.history.map(h => {
          const cls = h.status === "done" ? "status-done" : (h.status === "error" ? "status-error" : "status-cancelled");
          const filesHtml = h.files && h.files.length
            ? `<div class="files-list">Archivos: ${h.files.map(escapeHtml).join(" · ")}</div>`
            : "";
          const errHtml = h.error ? `<div class="status-error" style="font-size:0.8rem; margin-top:4px;">${escapeHtml(h.error)}</div>` : "";
          return `
            <div class="item">
              <div class="row" style="justify-content:space-between;">
                <span class="${cls}">${escapeHtml(h.status_text)}</span>
                <span class="muted">${escapeHtml(h.created_at)}</span>
              </div>
              <div style="font-size:0.9rem; margin-top:2px; word-break:break-word;">${escapeHtml(h.title || h.url)}</div>
              <div class="muted">${escapeHtml(h.output_dir)}</div>
              ${filesHtml}
              ${errHtml}
            </div>
          `;
        }).join("");
      } else {
        historyCard.style.display = "none";
      }
    } catch (e) {
      badge.textContent = "Sin conexión";
      badge.style.background = "#7f1d1d";
      badge.style.color = "#fecaca";
    }
  }

  async function openFolderModal() {
    modalPath = document.getElementById("dirInput").value.trim() || defaultDir;
    document.getElementById("folderModal").style.display = "flex";
    await loadFolders(modalPath);
  }

  function closeFolderModal() {
    document.getElementById("folderModal").style.display = "none";
  }

  async function loadFolders(path) {
    const list = document.getElementById("folderList");
    list.innerHTML = '<div class="folder-row muted">Cargando carpetas...</div>';
    try {
      const res = await fetch("/api/folders?path=" + encodeURIComponent(path));
      const data = await res.json();
      if (!res.ok) {
        showToast(data.error || "No se pudo leer la carpeta");
        return;
      }
      modalPath = data.current;
      document.getElementById("modalCurrentPath").textContent = modalPath;
      list.innerHTML = "";
      if (data.parent) {
        const upRow = document.createElement("div");
        upRow.className = "folder-row";
        upRow.textContent = "⬆ .. (Subir)";
        upRow.onclick = () => loadFolders(data.parent);
        list.appendChild(upRow);
      }
      if (data.folders.length === 0) {
        const emptyRow = document.createElement("div");
        emptyRow.className = "folder-row muted";
        emptyRow.textContent = "(Sin subcarpetas)";
        list.appendChild(emptyRow);
      } else {
        data.folders.forEach(f => {
          const row = document.createElement("div");
          row.className = "folder-row";
          row.textContent = "📁 " + f.name;
          row.onclick = () => loadFolders(f.path);
          list.appendChild(row);
        });
      }
    } catch (e) {
      list.innerHTML = '<div class="folder-row muted">Error al cargar carpetas.</div>';
    }
  }

  async function createSubfolder() {
    const input = document.getElementById("newFolderName");
    const name = input.value.trim();
    if (!name) return;
    const res = await fetch("/api/folders/create", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ parent: modalPath, name }),
    });
    const data = await res.json();
    if (!res.ok) {
      showToast(data.error || "No se pudo crear la carpeta");
      return;
    }
    input.value = "";
    showToast("Carpeta creada");
    await loadFolders(data.path);
  }

  function selectModalFolder() {
    document.getElementById("dirInput").value = modalPath;
    localStorage.setItem("yt_pc_output_dir", modalPath);
    closeFolderModal();
    showToast("Carpeta seleccionada");
  }

  init();
</script>
</body>
</html>
"""


class RequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        # Keep console output clean and readable
        return

    def _send_bytes(self, content: bytes, content_type: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def _send_json(self, data: dict, status: int = 200) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self._send_bytes(raw, "application/json; charset=utf-8", status)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 1_000_000:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            html = HTML_PAGE.replace(
                "__QUICK_FOLDERS_JSON__", json.dumps(QUICK_FOLDERS, ensure_ascii=False)
            ).replace(
                "__DEFAULT_DIR_JSON__", json.dumps(core.DEFAULT_OUTPUT_DIR, ensure_ascii=False)
            )
            self._send_bytes(html.encode("utf-8"), "text/html; charset=utf-8")
            return

        if path == "/manifest.json":
            self._send_bytes(MANIFEST_JSON.encode("utf-8"), "application/manifest+json; charset=utf-8")
            return

        if path == "/icon.svg":
            self._send_bytes(ICON_SVG.encode("utf-8"), "image/svg+xml")
            return

        if path == "/api/status":
            self._send_json(MANAGER.get_snapshot())
            return

        if path == "/api/folders":
            qs = parse_qs(parsed.query)
            req_path = (qs.get("path") or [core.DEFAULT_OUTPUT_DIR])[0]
            target = Path(req_path)
            if not target.exists():
                target = Path(core.DEFAULT_OUTPUT_DIR)
            if not target.exists():
                target = USER_HOME / "Videos"
            target = target.resolve()

            if not is_path_allowed(target):
                target = USER_HOME

            parent = str(target.parent) if target != USER_HOME and is_path_allowed(target.parent) else None
            folders = []
            try:
                for entry in sorted(target.iterdir(), key=lambda p: p.name.lower()):
                    if entry.is_dir() and not entry.name.startswith("."):
                        folders.append({"name": entry.name, "path": str(entry)})
            except PermissionError:
                pass

            self._send_json({"current": str(target), "parent": parent, "folders": folders})
            return

        self._send_json({"error": "No encontrado"}, status=HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json()
        except Exception:
            self._send_json({"error": "JSON inválido"}, status=HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/download":
            try:
                job = MANAGER.enqueue(body)
                self._send_json({"ok": True, "job": job})
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/cancel":
            cancelled = MANAGER.cancel_current()
            self._send_json({"ok": True, "cancelled": cancelled})
            return

        if path == "/api/queue/remove":
            removed = MANAGER.remove_queued(str(body.get("id", "")))
            self._send_json({"ok": True, "removed": removed})
            return

        if path == "/api/folders/create":
            parent_raw = str(body.get("parent", core.DEFAULT_OUTPUT_DIR)).strip()
            name = str(body.get("name", "")).strip()
            if not name or any(ch in name for ch in r'\/:*?"<>|'):
                self._send_json(
                    {"error": "Nombre de carpeta inválido."}, status=HTTPStatus.BAD_REQUEST
                )
                return
            parent = Path(parent_raw).resolve()
            new_dir = (parent / name).resolve()
            if not is_path_allowed(new_dir):
                self._send_json(
                    {"error": f"Solo se permite crear carpetas dentro de {USER_HOME}"},
                    status=HTTPStatus.FORBIDDEN,
                )
                return
            try:
                new_dir.mkdir(parents=True, exist_ok=True)
                self._send_json({"ok": True, "path": str(new_dir)})
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        self._send_json({"error": "No encontrado"}, status=HTTPStatus.NOT_FOUND)


def main() -> None:
    os.makedirs(core.DEFAULT_OUTPUT_DIR, exist_ok=True)
    server = ThreadingHTTPServer((HOST, PORT), RequestHandler)

    print("=" * 62)
    print("  Descargador de YouTube HD -> PC (Servicio local Zimu Subtitler)")
    print("=" * 62)
    print(f"  Escuchando solo en esta PC: http://{HOST}:{PORT}")
    print(f"  Carpeta por defecto: {core.DEFAULT_OUTPUT_DIR}")
    print("  Usalo desde Zimu Subtitler Web (/app/) en tu PC o celular.")
    if HOST == "0.0.0.0":
        for iface, ip in get_local_ips():
            print(f"    - [{iface}]  http://{ip}:{PORT}")
    print("-" * 62)
    print("  Deja esta ventana abierta (o usa Chino-TV.bat) para descargar.")
    print("  Presiona Ctrl+C para detener el servidor.")
    print("=" * 62)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
