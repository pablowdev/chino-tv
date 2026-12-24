# Instalador automatico de Chino TV para Windows 10/11
# Instala herramientas faltantes (Python 3.13, yt-dlp, FFmpeg, Deno, cloudflared),
# crea el entorno virtual, baja los modelos locales de traduccion Argos (zh->en, en->es)
# y crea el acceso directo en el Escritorio.

$ErrorActionPreference = "Continue"
$InstDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $InstDir
if (-not (Test-Path (Join-Path $RootDir "server.py"))) {
    $RootDir = $InstDir
}

Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "  Chino TV - Instalador para Windows (1 clic)" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "Carpeta del programa: $RootDir`n"

function Refresh-Path {
    $machine = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $user = [Environment]::GetEnvironmentVariable("Path", "User")
    $wingetLinks = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links"
    $env:Path = "$wingetLinks;$user;$machine"
}

function Ensure-WingetPkg($Id, $ExeName, $Label) {
    Refresh-Path
    if (Get-Command $ExeName -ErrorAction SilentlyContinue) {
        Write-Host "[OK] $Label ya está instalado." -ForegroundColor Green
        return
    }
    Write-Host "[..] Instalando $Label..." -ForegroundColor Yellow
    winget install --id $Id --exact --silent --accept-package-agreements --accept-source-agreements
    Refresh-Path
}

if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "[!] No encontré winget. Asegurate de tener Windows 10/11 actualizado con App Installer." -ForegroundColor Red
    exit 1
}

Ensure-WingetPkg "Python.Python.3.13" "python" "Python 3.13"
Ensure-WingetPkg "yt-dlp.yt-dlp" "yt-dlp" "yt-dlp"
Ensure-WingetPkg "Gyan.FFmpeg" "ffmpeg" "FFmpeg"
Ensure-WingetPkg "DenoLand.Deno" "deno" "Deno"

# Cloudflare Tunnel portable (sin permisos de administrador)
$CfDir = Join-Path $RootDir "herramientas"
$CfExe = Join-Path $CfDir "cloudflared.exe"
if ((Get-Command "cloudflared" -ErrorAction SilentlyContinue) -or (Test-Path $CfExe)) {
    Write-Host "[OK] Cloudflare Tunnel (sin Tailscale) ya está listo." -ForegroundColor Green
} else {
    Write-Host "[..] Descargando Cloudflare Tunnel oficial (portable, sin admin)..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Force -Path $CfDir | Out-Null
    try {
        Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" -OutFile $CfExe
        Write-Host "[OK] Cloudflare Tunnel listo." -ForegroundColor Green
    } catch {
        Write-Host "[!] No pude bajar cloudflared automáticamente: $_" -ForegroundColor Yellow
    }
}

# Buscar Python real (evitar el stub vacio de WindowsApps)
$PythonExe = $null
foreach ($cand in @(
    (Join-Path $env:LOCALAPPDATA "Programs\Python\Python313\python.exe"),
    "C:\Python314\python.exe",
    "C:\Python313\python.exe"
)) {
    if (Test-Path $cand) { $PythonExe = $cand; break }
}
if (-not $PythonExe) {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notlike "*WindowsApps*") { $PythonExe = $cmd.Source }
}
if (-not $PythonExe) {
    Write-Host "[!] Instalé Python recién: cerrá esta ventana y volvé a hacer doble clic en Instalar-Chino-TV.bat." -ForegroundColor Yellow
    exit 1
}

# Crear entorno virtual e instalar dependencias Python
$VenvDir = Join-Path $RootDir "venv"
$VenvPy = Join-Path $VenvDir "Scripts\python.exe"
if (-not (Test-Path $VenvPy)) {
    Write-Host "`n[..] Creando entorno Python local (venv)..." -ForegroundColor Yellow
    & $PythonExe -m venv $VenvDir
}

Write-Host "[..] Instalando librerías de Chino TV (puede tardar 2-3 minutos la primera vez)..." -ForegroundColor Yellow
& $VenvPy -m pip install --upgrade pip --quiet
& $VenvPy -m pip install -r (Join-Path $RootDir "requirements.txt")

# Descargar modelos locales gratuitos de Argos Translate (zh->en y en->es) sin dependencias pesadas
Write-Host "`n[..] Verificando modelos locales de traducción (zh->en y en->es)..." -ForegroundColor Yellow
$ArgosScript = @'
import json, os, urllib.request, zipfile, tempfile
from pathlib import Path

root = Path.home() / ".local" / "share" / "argos-translate" / "packages"
root.mkdir(parents=True, exist_ok=True)

have = set()
for d in root.iterdir():
    m = d / "metadata.json"
    if m.is_file():
        try:
            meta = json.loads(m.read_text(encoding="utf-8"))
            have.add((meta.get("from_code"), meta.get("to_code")))
        except Exception:
            pass

needed = [p for p in (("zh", "en"), ("en", "es")) if p not in have]
if not needed:
    print("[OK] Modelos locales de traducción ya instalados.")
    raise SystemExit(0)

index = json.loads(urllib.request.urlopen(
    "https://raw.githubusercontent.com/argosopentech/argospm-index/main/index.json", timeout=30
).read().decode("utf-8"))

for src, dst in needed:
    pkg = next((x for x in index if x.get("from_code") == src and x.get("to_code") == dst and x.get("links")), None)
    if not pkg:
        print(f"[!] No encontré el paquete {src}->{dst} en el índice.")
        continue
    url = pkg["links"][0]
    print(f"[..] Bajando modelo {src}->{dst} ({url})...")
    with tempfile.NamedTemporaryFile(suffix=".argosmodel", delete=False) as tf:
        tmp = tf.name
    try:
        urllib.request.urlretrieve(url, tmp)
        with zipfile.ZipFile(tmp, "r") as zf:
            zf.extractall(root)
        print(f"[OK] Modelo {src}->{dst} listo.")
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass
'@
& $VenvPy -c $ArgosScript

# Crear acceso directo en el Escritorio
$BatPath = Join-Path $RootDir "Chino-TV.bat"
if (Test-Path $BatPath) {
    try {
        $Desktop = [Environment]::GetFolderPath("Desktop")
        $LnkPath = Join-Path $Desktop "Chino TV.lnk"
        $Wsh = New-Object -ComObject WScript.Shell
        $Sc = $Wsh.CreateShortcut($LnkPath)
        $Sc.TargetPath = $BatPath
        $Sc.WorkingDirectory = $RootDir
        $Sc.Description = "Chino TV - Panel de Control"
        $Sc.Save()
        Write-Host "`n[OK] Acceso directo creado en tu Escritorio: Chino TV" -ForegroundColor Green
    } catch {
        Write-Host "[!] No pude crear el acceso directo en el Escritorio: $_" -ForegroundColor Yellow
    }
}

Write-Host "`n======================================================" -ForegroundColor Green
Write-Host "  ¡Listo! Abriendo el Panel de Control de Chino TV..." -ForegroundColor Green
Write-Host "======================================================" -ForegroundColor Green
Start-Process -FilePath $BatPath -WorkingDirectory $RootDir
