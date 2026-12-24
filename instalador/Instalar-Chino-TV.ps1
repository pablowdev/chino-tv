# Instalador automatico de Chino TV para Windows 10/11
# Instala herramientas faltantes (Python 3.13, yt-dlp, FFmpeg, Deno, cloudflared),
# crea el entorno virtual, baja los modelos locales de traduccion Argos (zh->en, en->es)
# y crea los accesos directos en el Escritorio y el Menu Inicio.

param(
    [switch]$NoLaunch
)

$ErrorActionPreference = "Continue"
try {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    $OutputEncoding = [System.Text.Encoding]::UTF8
} catch {}
$env:PYTHONIOENCODING = "utf-8"

$InstDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $InstDir
if (-not (Test-Path (Join-Path $RootDir "server.py"))) {
    $RootDir = $InstDir
}

function Emit-Step([int]$Pct, [string]$Msg) {
    Write-Output "[CHINOTV_STEP:$Pct] $Msg"
}

Write-Output "======================================================"
Write-Output "  Chino TV - Instalador para Windows"
Write-Output "======================================================"
Write-Output "Carpeta del programa: $RootDir"

function Refresh-Path {
    $machine = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $user = [Environment]::GetEnvironmentVariable("Path", "User")
    $wingetLinks = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links"
    $env:Path = "$wingetLinks;$user;$machine"
}

function Find-PythonExe {
    Refresh-Path
    foreach ($cand in @(
        (Join-Path $env:LOCALAPPDATA "Programs\Python\Python313\python.exe"),
        (Join-Path $env:LOCALAPPDATA "Programs\Python\Python314\python.exe"),
        (Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe"),
        (Join-Path $env:LOCALAPPDATA "Programs\Python\Python311\python.exe"),
        "C:\Python314\python.exe",
        "C:\Python313\python.exe",
        "C:\Python312\python.exe",
        "C:\Python311\python.exe"
    )) {
        if (Test-Path $cand) { return $cand }
    }
    $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        try {
            $detected = & py -3 -c "import sys; print(sys.executable)" 2>$null
            if ($detected -and (Test-Path $detected.Trim()) -and ($detected -notlike "*WindowsApps*")) {
                return $detected.Trim()
            }
        } catch {}
    }
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notlike "*WindowsApps*") { return $cmd.Source }
    return $null
}

function Ensure-WingetPkg($Id, $ExeName, $Label, [switch]$PreferUserScope) {
    Refresh-Path
    if ($ExeName -eq "python") {
        if (Find-PythonExe) {
            Write-Output "[OK] $Label ya está instalado."
            return
        }
    } elseif (Get-Command $ExeName -ErrorAction SilentlyContinue) {
        Write-Output "[OK] $Label ya está instalado."
        return
    }
    Write-Output "[..] Instalando $Label..."
    if ($PreferUserScope) {
        & winget install --id $Id --exact --silent --scope user --accept-package-agreements --accept-source-agreements
        if ($LASTEXITCODE -ne 0) {
            & winget install --id $Id --exact --silent --accept-package-agreements --accept-source-agreements
        }
    } else {
        & winget install --id $Id --exact --silent --accept-package-agreements --accept-source-agreements
    }
    Refresh-Path
}

$HasWinget = [bool](Get-Command winget -ErrorAction SilentlyContinue)

Emit-Step 20 "Verificando Python 3.13..."
if (-not (Find-PythonExe)) {
    if (-not $HasWinget) {
        Write-Output "[!] No encontré Python ni winget. Actualizá App Installer en Microsoft Store o instalá Python 3.13 y volvé a abrir Chino-TV-Setup.exe."
        exit 1
    }
    Ensure-WingetPkg "Python.Python.3.13" "python" "Python 3.13" -PreferUserScope
} else {
    Write-Output "[OK] Python ya está instalado."
}

Emit-Step 30 "Verificando descargador de videos (yt-dlp)..."
if ($HasWinget) { Ensure-WingetPkg "yt-dlp.yt-dlp" "yt-dlp" "yt-dlp" }

Emit-Step 40 "Verificando procesador de video (FFmpeg)..."
if ($HasWinget) { Ensure-WingetPkg "Gyan.FFmpeg" "ffmpeg" "FFmpeg" }

Emit-Step 50 "Verificando motor auxiliar (Deno)..."
if ($HasWinget) { Ensure-WingetPkg "DenoLand.Deno" "deno" "Deno" }

# Cloudflare Tunnel portable (sin permisos de administrador)
Emit-Step 58 "Configurando acceso remoto sin Tailscale..."
$CfDir = Join-Path $RootDir "herramientas"
$CfExe = Join-Path $CfDir "cloudflared.exe"
if ((Get-Command "cloudflared" -ErrorAction SilentlyContinue) -or (Test-Path $CfExe)) {
    Write-Output "[OK] Cloudflare Tunnel (sin Tailscale) ya está listo."
} else {
    Write-Output "[..] Descargando Cloudflare Tunnel oficial (portable, sin admin)..."
    New-Item -ItemType Directory -Force -Path $CfDir | Out-Null
    try {
        Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" -OutFile $CfExe
        Write-Output "[OK] Cloudflare Tunnel listo."
    } catch {
        Write-Output "[!] No pude bajar cloudflared automáticamente: $_"
    }
}

$PythonExe = Find-PythonExe
if (-not $PythonExe) {
    Write-Output "[!] Instalé Python recién pero Windows todavía no actualizó la ruta. Cerrá y volvé a abrir Chino-TV-Setup.exe."
    exit 1
}

# Crear entorno virtual e instalar dependencias Python
Emit-Step 66 "Preparando entorno interno de Chino TV..."
$VenvDir = Join-Path $RootDir "venv"
$VenvPy = Join-Path $VenvDir "Scripts\python.exe"
if (-not (Test-Path $VenvPy)) {
    Write-Output "[..] Creando entorno Python local (venv)..."
    & $PythonExe -m venv $VenvDir
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $VenvPy)) {
        Write-Output "[!] No pude crear el entorno Python en $VenvDir."
        exit 1
    }
}

Emit-Step 74 "Instalando librerías de Chino TV (2–3 min la primera vez)..."
& $VenvPy -m pip install --upgrade pip --quiet --disable-pip-version-check
& $VenvPy -m pip install --disable-pip-version-check -r (Join-Path $RootDir "requirements.txt")
if ($LASTEXITCODE -ne 0) {
    Write-Output "[!] Falló la instalación de librerías Python. Revisá tu conexión a internet e intentá de nuevo."
    exit 1
}

# Descargar modelos locales gratuitos de Argos Translate (zh->en y en->es) sin dependencias pesadas
Emit-Step 86 "Descargando traductores locales gratuitos (chino ↔ español)..."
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
    print(f"[..] Bajando modelo {src}->{dst}...")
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

# Crear accesos directos en Escritorio y Menu Inicio (apuntan directo a pythonw para no mostrar consola negra)
Emit-Step 95 "Creando accesos directos en Escritorio y Menú Inicio..."
$VenvPyw = Join-Path $RootDir "venv\Scripts\pythonw.exe"
$PanelPy = Join-Path $RootDir "panel_control.py"
$BatPath = Join-Path $RootDir "Chino-TV.bat"
$IconPath = Join-Path $RootDir "instalador\chino-tv.ico"

function Create-ChinoShortcut([string]$LnkPath) {
    try {
        $Wsh = New-Object -ComObject WScript.Shell
        $Sc = $Wsh.CreateShortcut($LnkPath)
        if ((Test-Path $VenvPyw) -and (Test-Path $PanelPy)) {
            $Sc.TargetPath = $VenvPyw
            $Sc.Arguments = "`"$PanelPy`""
        } else {
            $Sc.TargetPath = $BatPath
            $Sc.Arguments = ""
        }
        $Sc.WorkingDirectory = $RootDir
        $Sc.Description = "Chino TV - Panel de Control"
        if (Test-Path $IconPath) {
            $Sc.IconLocation = "$IconPath,0"
        }
        $Sc.Save()
        Write-Output "[OK] Acceso directo creado: $LnkPath"
    } catch {
        Write-Output "[!] No pude crear el acceso directo $LnkPath : $_"
    }
}

$Desktop = [Environment]::GetFolderPath("Desktop")
Create-ChinoShortcut (Join-Path $Desktop "Chino TV.lnk")

$StartMenu = [Environment]::GetFolderPath("Programs")
if ($StartMenu -and (Test-Path $StartMenu)) {
    Create-ChinoShortcut (Join-Path $StartMenu "Chino TV.lnk")
}

Emit-Step 100 "¡Chino TV ya está listo!"
Write-Output "======================================================"
Write-Output "  ¡Listo! Chino TV quedó instalado."
Write-Output "======================================================"

if (-not $NoLaunch) {
    if ((Test-Path $VenvPyw) -and (Test-Path $PanelPy)) {
        Start-Process -FilePath $VenvPyw -ArgumentList "`"$PanelPy`"" -WorkingDirectory $RootDir
    } elseif (Test-Path $BatPath) {
        Start-Process -FilePath $BatPath -WorkingDirectory $RootDir
    }
}
exit 0
