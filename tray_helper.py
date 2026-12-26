"""
Utilidades nativas de Windows (100% biblioteca estandar, sin paquetes extra) para Zimu Subtitler:
- Icono en el area de notificaciones (system tray) al cerrar la ventana.
- Inicio automatico con Windows (HKCU\\...\\Run con --minimized, sin permisos de administrador).
- Modo 'Mantener PC despierta' (SetThreadExecutionState sin impedir que el monitor se apague).
- Mensajes entre instancias para restaurar desde el tray o cerrar limpio al actualizar.
"""
from __future__ import annotations

import ctypes
import os
import sys
import threading
from ctypes import wintypes
from pathlib import Path
from typing import Callable

IS_WINDOWS = os.name == "nt"

RUN_REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE_NAME = "ChinoTV"
TRAY_WINDOW_CLASS = "ChinoTVTrayWindowClass"
RESTORE_MSG_NAME = "ChinoTV_Panel_Restore_v1"
QUIT_MSG_NAME = "ChinoTV_Panel_Quit_v1"

# Constantes SetThreadExecutionState (mantiene la PC encendida pero deja apagar el monitor)
ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001

# Constantes Win32 para System Tray y menu contextual
WM_NULL = 0x0000
WM_DESTROY = 0x0002
WM_CLOSE = 0x0010
WM_COMMAND = 0x0111
WM_USER = 0x0400
WM_TRAYICON = WM_USER + 20

WM_LBUTTONUP = 0x0202
WM_LBUTTONDBLCLK = 0x0203
WM_RBUTTONUP = 0x0205
WM_CONTEXTMENU = 0x007B

NIM_ADD = 0x00000000
NIM_MODIFY = 0x00000001
NIM_DELETE = 0x00000002

NIF_MESSAGE = 0x00000001
NIF_ICON = 0x00000002
NIF_TIP = 0x00000004
NIF_INFO = 0x00000010
NIIF_INFO = 0x00000001

IMAGE_ICON = 1
LR_LOADFROMFILE = 0x00000010
LR_DEFAULTSIZE = 0x00000040
IDI_APPLICATION = 32512

MF_STRING = 0x00000000
MF_CHECKED = 0x00000008
MF_SEPARATOR = 0x00000800
TPM_LEFTALIGN = 0x0000
TPM_BOTTOMALIGN = 0x0020
TPM_RIGHTBUTTON = 0x0002

CMD_OPEN_PANEL = 1001
CMD_OPEN_BROWSER = 1002
CMD_TOGGLE_AWAKE = 1003
CMD_QUIT_APP = 1004


# -------------------------------------------------------------------- inicio con Windows
def idle_seconds() -> float:
    """Cuanto hace que nadie toca el mouse ni el teclado de esta PC."""
    if not IS_WINDOWS:
        return 0.0

    class LastInput(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]

    info = LastInput(ctypes.sizeof(LastInput), 0)
    if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
        return 0.0
    return ((ctypes.windll.kernel32.GetTickCount() - info.dwTime) & 0xFFFFFFFF) / 1000


def build_autostart_command(panel_script: Path, python_exe: str | None = None) -> str:
    """Arma el comando con pythonw.exe (sin consola negra) para iniciar minimizado al tray."""
    py = Path(python_exe or sys.executable)
    if py.name.lower() == "python.exe":
        pyw = py.with_name("pythonw.exe")
        if pyw.is_file():
            py = pyw
    return f'"{py}" "{panel_script.resolve()}" --minimized'


def is_autostart_enabled(value_name: str = RUN_VALUE_NAME) -> bool:
    if not IS_WINDOWS:
        return False
    import winreg  # noqa: PLC0415

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_REG_PATH, 0, winreg.KEY_READ) as key:
            val, _typ = winreg.QueryValueEx(key, value_name)
            return bool(str(val or "").strip())
    except OSError:
        return False


def set_autostart_enabled(enabled: bool, command: str | None = None, value_name: str = RUN_VALUE_NAME) -> bool:
    """Activa o desactiva el inicio automatico con Windows en HKCU\\...\\Run."""
    if not IS_WINDOWS:
        return False
    import winreg  # noqa: PLC0415

    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_REG_PATH, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            if not command:
                raise ValueError("Falta el comando de inicio automático.")
            winreg.SetValueEx(key, value_name, 0, winreg.REG_SZ, command)
            return True
        try:
            winreg.DeleteValue(key, value_name)
        except FileNotFoundError:
            pass
        return False


# -------------------------------------------------------------------- mantener PC despierta
class KeepAwakeController:
    """Impide que Windows entre en suspension mientras esta activo (el monitor si puede apagarse)."""

    def __init__(self) -> None:
        self.active: bool = False

    def set_enabled(self, enabled: bool) -> bool:
        self.active = bool(enabled)
        self.apply()
        return self.active

    def apply(self) -> bool:
        """Aplica el estado actual en el hilo que lo llama (llamar desde el hilo principal)."""
        if not IS_WINDOWS:
            return self.active
        try:
            k32 = ctypes.windll.kernel32
            k32.SetThreadExecutionState.argtypes = [wintypes.DWORD]
            k32.SetThreadExecutionState.restype = wintypes.DWORD
            flags = (ES_CONTINUOUS | ES_SYSTEM_REQUIRED) if self.active else ES_CONTINUOUS
            res = k32.SetThreadExecutionState(flags)
            return bool(res)
        except Exception:
            return False

    def release(self) -> None:
        self.active = False
        self.apply()


# -------------------------------------------------------------------- mensajeria entre instancias
def signal_existing_tray_instance(quit_app: bool = False, window_class: str = TRAY_WINDOW_CLASS) -> bool:
    """Busca una instancia viva de Zimu Subtitler (incluso oculta en el tray) y le pide restaurar o salir."""
    if not IS_WINDOWS:
        return False
    try:
        user32 = ctypes.windll.user32
        user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
        user32.FindWindowW.restype = wintypes.HWND
        user32.RegisterWindowMessageW.argtypes = [wintypes.LPCWSTR]
        user32.RegisterWindowMessageW.restype = wintypes.UINT
        user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
        user32.PostMessageW.restype = wintypes.BOOL

        hwnd = user32.FindWindowW(window_class, None)
        if not hwnd:
            return False
        msg_name = QUIT_MSG_NAME if quit_app else RESTORE_MSG_NAME
        msg_id = user32.RegisterWindowMessageW(msg_name)
        if not msg_id:
            return False
        return bool(user32.PostMessageW(hwnd, msg_id, 0, 0))
    except Exception:
        return False


# -------------------------------------------------------------------- System Tray nativo Win32
if IS_WINDOWS:
    LRESULT = ctypes.c_ssize_t
    WPARAM = ctypes.c_size_t
    LPARAM = ctypes.c_ssize_t
    HCURSOR = wintypes.HANDLE
    HBRUSH = wintypes.HANDLE
    HICON = wintypes.HANDLE
    HMENU = wintypes.HANDLE
    WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, WPARAM, LPARAM)

    class WNDCLASSW(ctypes.Structure):
        _fields_ = [
            ("style", wintypes.UINT),
            ("lpfnWndProc", WNDPROC),
            ("cbClsExtra", ctypes.c_int),
            ("cbWndExtra", ctypes.c_int),
            ("hInstance", wintypes.HINSTANCE),
            ("hIcon", HICON),
            ("hCursor", HCURSOR),
            ("hbrBackground", HBRUSH),
            ("lpszMenuName", wintypes.LPCWSTR),
            ("lpszClassName", wintypes.LPCWSTR),
        ]

    class NOTIFYICONDATAW(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.DWORD),
            ("hWnd", wintypes.HWND),
            ("uID", wintypes.UINT),
            ("uFlags", wintypes.UINT),
            ("uCallbackMessage", wintypes.UINT),
            ("hIcon", HICON),
            ("szTip", ctypes.c_wchar * 128),
            ("dwState", wintypes.DWORD),
            ("dwStateMask", wintypes.DWORD),
            ("szInfo", ctypes.c_wchar * 256),
            ("uTimeoutOrVersion", wintypes.UINT),
            ("szInfoTitle", ctypes.c_wchar * 64),
            ("dwInfoFlags", wintypes.DWORD),
        ]


class WindowsTrayIcon:
    """Icono nativo en la bandeja del sistema (system tray) con menu contextual y restauracion."""

    def __init__(
        self,
        icon_path: Path | None,
        tooltip: str,
        on_open_panel: Callable[[], None],
        on_open_browser: Callable[[], None],
        on_toggle_awake: Callable[[], None],
        is_awake_fn: Callable[[], bool],
        on_quit: Callable[[], None],
        window_class: str = TRAY_WINDOW_CLASS,
    ) -> None:
        self.icon_path = icon_path
        self.tooltip = tooltip[:127]
        self.on_open_panel = on_open_panel
        self.on_open_browser = on_open_browser
        self.on_toggle_awake = on_toggle_awake
        self.is_awake_fn = is_awake_fn
        self.on_quit = on_quit
        self.window_class = window_class

        self._hwnd: int | None = None
        self._hicon: int | None = None
        self._owns_icon: bool = False
        self._thread: threading.Thread | None = None
        self._ready = threading.Event()
        self._started = False
        self._wndproc_ref = None
        self._wm_taskbar_created: int = 0
        self._wm_restore: int = 0
        self._wm_quit: int = 0

    def start(self) -> bool:
        if not IS_WINDOWS or self._started:
            return self._started
        self._thread = threading.Thread(target=self._run_loop, name="ChinoTVTray", daemon=True)
        self._thread.start()
        self._ready.wait(timeout=4.0)
        return self._started

    def update_tooltip(self, tooltip: str) -> None:
        self.tooltip = tooltip[:127]
        if not IS_WINDOWS or not self._hwnd or not self._started:
            return
        try:
            nid = self._make_nid(NIF_TIP)
            nid.szTip = self.tooltip
            self._shell_notify(NIM_MODIFY, nid)
        except Exception:
            pass

    def show_balloon(self, title: str, message: str) -> None:
        if not IS_WINDOWS or not self._hwnd or not self._started:
            return
        try:
            nid = self._make_nid(NIF_INFO)
            nid.szInfoTitle = title[:63]
            nid.szInfo = message[:255]
            nid.dwInfoFlags = NIIF_INFO
            nid.uTimeoutOrVersion = 4000
            self._shell_notify(NIM_MODIFY, nid)
        except Exception:
            pass

    def stop(self) -> None:
        if not IS_WINDOWS:
            return
        hwnd = self._hwnd
        if hwnd:
            try:
                user32 = ctypes.windll.user32
                user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, WPARAM, LPARAM]
                user32.PostMessageW.restype = wintypes.BOOL
                user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
            except Exception:
                pass
        if self._thread and self._thread.is_alive() and threading.current_thread() is not self._thread:
            self._thread.join(timeout=2.0)
        self._started = False

    def _make_nid(self, flags: int) -> NOTIFYICONDATAW:
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = self._hwnd
        nid.uID = 1
        nid.uFlags = flags
        nid.uCallbackMessage = WM_TRAYICON
        nid.hIcon = self._hicon or 0
        nid.szTip = self.tooltip
        return nid

    def _shell_notify(self, msg: int, nid: NOTIFYICONDATAW) -> bool:
        shell32 = ctypes.windll.shell32
        shell32.Shell_NotifyIconW.argtypes = [wintypes.DWORD, ctypes.POINTER(NOTIFYICONDATAW)]
        shell32.Shell_NotifyIconW.restype = wintypes.BOOL
        return bool(shell32.Shell_NotifyIconW(msg, ctypes.byref(nid)))

    def _load_icon(self) -> None:
        user32 = ctypes.windll.user32
        user32.LoadImageW.argtypes = [
            wintypes.HINSTANCE,
            wintypes.LPCWSTR,
            wintypes.UINT,
            ctypes.c_int,
            ctypes.c_int,
            wintypes.UINT,
        ]
        user32.LoadImageW.restype = wintypes.HANDLE
        if self.icon_path and self.icon_path.is_file():
            h = user32.LoadImageW(None, str(self.icon_path), IMAGE_ICON, 0, 0, LR_LOADFROMFILE | LR_DEFAULTSIZE)
            if h:
                self._hicon = h
                self._owns_icon = True
                return
        user32.LoadIconW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
        user32.LoadIconW.restype = wintypes.HANDLE
        self._hicon = user32.LoadIconW(None, ctypes.c_void_p(IDI_APPLICATION))
        self._owns_icon = False

    def _add_icon(self) -> bool:
        nid = self._make_nid(NIF_MESSAGE | NIF_ICON | NIF_TIP)
        return self._shell_notify(NIM_ADD, nid)

    def _remove_icon(self) -> None:
        if not self._hwnd:
            return
        try:
            nid = self._make_nid(0)
            self._shell_notify(NIM_DELETE, nid)
        except Exception:
            pass

    def _show_context_menu(self) -> None:
        if not self._hwnd:
            return
        user32 = ctypes.windll.user32
        user32.CreatePopupMenu.restype = HMENU
        user32.AppendMenuW.argtypes = [HMENU, wintypes.UINT, ctypes.c_size_t, wintypes.LPCWSTR]
        user32.AppendMenuW.restype = wintypes.BOOL
        user32.SetMenuDefaultItem.argtypes = [HMENU, wintypes.UINT, wintypes.UINT]
        user32.SetMenuDefaultItem.restype = wintypes.BOOL
        user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
        user32.GetCursorPos.restype = wintypes.BOOL
        user32.SetForegroundWindow.argtypes = [wintypes.HWND]
        user32.SetForegroundWindow.restype = wintypes.BOOL
        user32.TrackPopupMenu.argtypes = [
            HMENU,
            wintypes.UINT,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            wintypes.HWND,
            ctypes.c_void_p,
        ]
        user32.TrackPopupMenu.restype = wintypes.BOOL
        user32.DestroyMenu.argtypes = [HMENU]
        user32.DestroyMenu.restype = wintypes.BOOL
        user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, WPARAM, LPARAM]
        user32.PostMessageW.restype = wintypes.BOOL

        menu = user32.CreatePopupMenu()
        if not menu:
            return
        try:
            awake_flags = MF_STRING | (MF_CHECKED if self.is_awake_fn() else 0)
            user32.AppendMenuW(menu, MF_STRING, CMD_OPEN_PANEL, "Abrir panel de Zimu Subtitler")
            user32.AppendMenuW(menu, MF_STRING, CMD_OPEN_BROWSER, "Abrir Zimu Subtitler en el navegador")
            user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
            user32.AppendMenuW(menu, awake_flags, CMD_TOGGLE_AWAKE, "Mantener PC despierta")
            user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
            user32.AppendMenuW(menu, MF_STRING, CMD_QUIT_APP, "Salir por completo")
            user32.SetMenuDefaultItem(menu, CMD_OPEN_PANEL, 0)

            pt = wintypes.POINT()
            user32.GetCursorPos(ctypes.byref(pt))
            user32.SetForegroundWindow(self._hwnd)
            user32.TrackPopupMenu(
                menu,
                TPM_LEFTALIGN | TPM_BOTTOMALIGN | TPM_RIGHTBUTTON,
                pt.x,
                pt.y,
                0,
                self._hwnd,
                None,
            )
            user32.PostMessageW(self._hwnd, WM_NULL, 0, 0)
        finally:
            user32.DestroyMenu(menu)

    def _run_loop(self) -> None:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
        kernel32.GetModuleHandleW.restype = wintypes.HINSTANCE
        user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, WPARAM, LPARAM]
        user32.DefWindowProcW.restype = LRESULT
        user32.RegisterWindowMessageW.argtypes = [wintypes.LPCWSTR]
        user32.RegisterWindowMessageW.restype = wintypes.UINT
        user32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASSW)]
        user32.RegisterClassW.restype = wintypes.ATOM
        user32.CreateWindowExW.argtypes = [
            wintypes.DWORD,
            wintypes.LPCWSTR,
            wintypes.LPCWSTR,
            wintypes.DWORD,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            wintypes.HWND,
            HMENU,
            wintypes.HINSTANCE,
            ctypes.c_void_p,
        ]
        user32.CreateWindowExW.restype = wintypes.HWND
        user32.DestroyWindow.argtypes = [wintypes.HWND]
        user32.DestroyWindow.restype = wintypes.BOOL
        user32.PostQuitMessage.argtypes = [ctypes.c_int]
        user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
        user32.GetMessageW.restype = wintypes.BOOL
        user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
        user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
        user32.DispatchMessageW.restype = LRESULT

        self._wm_taskbar_created = user32.RegisterWindowMessageW("TaskbarCreated")
        self._wm_restore = user32.RegisterWindowMessageW(RESTORE_MSG_NAME)
        self._wm_quit = user32.RegisterWindowMessageW(QUIT_MSG_NAME)

        def _wndproc(hwnd, msg, wparam, lparam):
            if msg == WM_TRAYICON:
                ev = lparam & 0xFFFF
                if ev in (WM_LBUTTONUP, WM_LBUTTONDBLCLK):
                    self.on_open_panel()
                    return 0
                if ev in (WM_RBUTTONUP, WM_CONTEXTMENU):
                    self._show_context_menu()
                    return 0
            elif msg == WM_COMMAND:
                cmd = wparam & 0xFFFF
                if cmd == CMD_OPEN_PANEL:
                    self.on_open_panel()
                elif cmd == CMD_OPEN_BROWSER:
                    self.on_open_browser()
                elif cmd == CMD_TOGGLE_AWAKE:
                    self.on_toggle_awake()
                elif cmd == CMD_QUIT_APP:
                    self.on_quit()
                return 0
            elif msg == self._wm_restore and self._wm_restore:
                self.on_open_panel()
                return 0
            elif msg == self._wm_quit and self._wm_quit:
                self.on_quit()
                return 0
            elif msg == self._wm_taskbar_created and self._wm_taskbar_created:
                self._add_icon()
                return 0
            elif msg == WM_CLOSE:
                self._remove_icon()
                user32.DestroyWindow(hwnd)
                return 0
            elif msg == WM_DESTROY:
                self._remove_icon()
                user32.PostQuitMessage(0)
                return 0
            return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

        self._wndproc_ref = WNDPROC(_wndproc)
        hinst = kernel32.GetModuleHandleW(None)

        wc = WNDCLASSW()
        wc.lpfnWndProc = self._wndproc_ref
        wc.hInstance = hinst
        wc.lpszClassName = self.window_class
        user32.RegisterClassW(ctypes.byref(wc))

        hwnd = user32.CreateWindowExW(
            0,
            self.window_class,
            "Zimu Subtitler Tray",
            0,
            0,
            0,
            0,
            0,
            None,
            None,
            hinst,
            None,
        )
        if not hwnd:
            self._ready.set()
            return

        self._hwnd = hwnd
        self._load_icon()
        self._started = self._add_icon()
        self._ready.set()

        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

        self._remove_icon()
        if self._owns_icon and self._hicon:
            try:
                user32.DestroyIcon.argtypes = [HICON]
                user32.DestroyIcon(self._hicon)
            except Exception:
                pass
        self._hwnd = None
        self._hicon = None
        self._started = False
