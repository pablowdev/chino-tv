// Zimu Subtitler — Instalador grafico unico para Windows 10/11.
// Compila con el csc.exe incluido en Windows (.NET Framework 4.x, sintaxis C# 5).
// Embebe ChinoTV.payload.zip como recurso y lo instala en %LOCALAPPDATA%\ChinoTV.

using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("Zimu Subtitler Installer")]
[assembly: AssemblyProduct("Zimu Subtitler")]
[assembly: AssemblyDescription("Instalador oficial de Zimu Subtitler para Windows")]
// La version la pone armar_paquete.py al compilar: sale de server.py
[assembly: AssemblyVersion("0.0.0.0")]
[assembly: AssemblyFileVersion("0.0.0.0")]

namespace ChinoTVSetup
{
    internal static class NativeMethods
    {
        [DllImport("user32.dll")]
        internal static extern bool SetProcessDPIAware();

        [DllImport("dwmapi.dll")]
        internal static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int attrValue, int attrSize);

        internal delegate bool EnumWindowsProc(IntPtr hwnd, IntPtr lParam);

        [DllImport("user32.dll")]
        internal static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);

        [DllImport("user32.dll")]
        internal static extern bool IsWindowVisible(IntPtr hwnd);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        internal static extern int GetWindowTextLengthW(IntPtr hwnd);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        internal static extern int GetWindowTextW(IntPtr hwnd, StringBuilder sb, int maxCount);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        internal static extern int GetClassNameW(IntPtr hwnd, StringBuilder sb, int maxCount);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        internal static extern IntPtr FindWindowW(string lpClassName, string lpWindowName);

        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        internal static extern uint RegisterWindowMessageW(string lpString);

        [DllImport("user32.dll")]
        internal static extern bool PostMessageW(IntPtr hwnd, uint msg, IntPtr wParam, IntPtr lParam);

        internal static void CloseRunningChinoTvPanels()
        {
            const uint WM_CLOSE = 0x0010;
            try
            {
                bool foundAny = false;
                IntPtr trayHwnd = FindWindowW("ChinoTVTrayWindowClass", null);
                if (trayHwnd != IntPtr.Zero)
                {
                    uint quitMsg = RegisterWindowMessageW("ChinoTV_Panel_Quit_v1");
                    if (quitMsg != 0)
                    {
                        PostMessageW(trayHwnd, quitMsg, IntPtr.Zero, IntPtr.Zero);
                        foundAny = true;
                    }
                }
                if (!foundAny)
                {
                    EnumWindows(delegate(IntPtr hwnd, IntPtr lParam)
                    {
                        int len = GetWindowTextLengthW(hwnd);
                        if (len <= 0 || len > 80) return true;
                        StringBuilder title = new StringBuilder(len + 1);
                        GetWindowTextW(hwnd, title, title.Capacity);
                        string t = title.ToString();
                        if (t == "Zimu Subtitler" || t == "Chino TV" || t == "Chino TV — Panel de Control") // los dos ultimos: el nombre hasta la 2.12.1
                        {
                            StringBuilder cls = new StringBuilder(64);
                            GetClassNameW(hwnd, cls, cls.Capacity);
                            if (cls.ToString() == "TkTopLevel")
                            {
                                PostMessageW(hwnd, WM_CLOSE, IntPtr.Zero, IntPtr.Zero);
                                foundAny = true;
                            }
                        }
                        return true;
                    }, IntPtr.Zero);
                }
                if (foundAny)
                {
                    Thread.Sleep(1100);
                }
            }
            catch
            {
            }
        }

        internal static void TryEnableDarkTitleBar(IntPtr handle)
        {
            try
            {
                int useDark = 1;
                if (DwmSetWindowAttribute(handle, 20, ref useDark, sizeof(int)) != 0)
                {
                    DwmSetWindowAttribute(handle, 19, ref useDark, sizeof(int));
                }
            }
            catch
            {
            }
        }
    }

    internal sealed class DarkButton : Button
    {
        private Color _disabledBackColor = Color.FromArgb(22, 30, 46);
        private Color _disabledForeColor = Color.FromArgb(170, 182, 202);
        private Color _borderColor = Color.Transparent;

        public DarkButton()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer, true);
            FlatStyle = FlatStyle.Flat;
            FlatAppearance.BorderSize = 0;
        }

        public Color DisabledBackColor
        {
            get { return _disabledBackColor; }
            set { _disabledBackColor = value; Invalidate(); }
        }

        public Color DisabledForeColor
        {
            get { return _disabledForeColor; }
            set { _disabledForeColor = value; Invalidate(); }
        }

        public Color CustomBorderColor
        {
            get { return _borderColor; }
            set { _borderColor = value; Invalidate(); }
        }

        private bool _hovering;

        protected override void OnMouseEnter(EventArgs e)
        {
            _hovering = true;
            Invalidate();
            base.OnMouseEnter(e);
        }

        protected override void OnMouseLeave(EventArgs e)
        {
            _hovering = false;
            Invalidate();
            base.OnMouseLeave(e);
        }

        protected override void OnPaint(PaintEventArgs pevent)
        {
            Graphics g = pevent.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.Clear(Parent != null ? Parent.BackColor : BackColor);

            Color fill;
            Color textCol;
            if (!Enabled)
            {
                fill = _disabledBackColor;
                textCol = _disabledForeColor;
            }
            else
            {
                fill = _hovering && FlatAppearance.MouseOverBackColor != Color.Empty
                    ? FlatAppearance.MouseOverBackColor
                    : BackColor;
                textCol = ForeColor;
            }

            Rectangle r = new Rectangle(0, 0, Width - 1, Height - 1);
            using (GraphicsPath gp = DarkProgressBar.CreateRoundRect(r, 8))
            using (SolidBrush bg = new SolidBrush(fill))
            {
                g.FillPath(bg, gp);
                if (_borderColor != Color.Transparent)
                {
                    using (Pen pen = new Pen(_borderColor, 1f))
                    {
                        g.DrawPath(pen, gp);
                    }
                }
            }

            TextFormatFlags flags = TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis;
            if (TextAlign == ContentAlignment.MiddleLeft)
            {
                flags = TextFormatFlags.Left | TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis;
            }
            TextRenderer.DrawText(g, Text, Font, new Rectangle(6, 0, Width - 12, Height), textCol, flags);
        }
    }

    internal sealed class DarkProgressBar : Control
    {
        private int _value;
        private Color _fillColor = Color.FromArgb(229, 72, 77);
        private bool _animated;
        private float _shimmerPos;

        public DarkProgressBar()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer, true);
            Height = 14;
            BackColor = Color.FromArgb(24, 33, 50);
        }

        public int Value
        {
            get { return _value; }
            set
            {
                int clamped = value < 0 ? 0 : (value > 100 ? 100 : value);
                if (_value != clamped)
                {
                    _value = clamped;
                    Invalidate();
                }
            }
        }

        public Color FillColor
        {
            get { return _fillColor; }
            set
            {
                _fillColor = value;
                Invalidate();
            }
        }

        public bool Animated
        {
            get { return _animated; }
            set
            {
                _animated = value;
                Invalidate();
            }
        }

        public void StepAnimation()
        {
            if (!_animated || _value <= 0 || _value >= 100) return;
            _shimmerPos += 0.032f;
            if (_shimmerPos > 1.35f) _shimmerPos = -0.35f;
            Invalidate();
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
            Rectangle rect = new Rectangle(0, 0, Width - 1, Height - 1);
            int rad = Math.Max(4, Height / 2);
            using (GraphicsPath track = CreateRoundRect(rect, rad))
            using (SolidBrush bg = new SolidBrush(Color.FromArgb(24, 33, 50)))
            using (Pen border = new Pen(Color.FromArgb(36, 48, 69), 1f))
            {
                e.Graphics.FillPath(bg, track);
                if (_value > 0)
                {
                    int fillW = Math.Max(Height, (int)Math.Round((Width - 2) * (_value / 100.0)));
                    if (fillW > Width - 2) fillW = Width - 2;
                    Rectangle fillRect = new Rectangle(1, 1, fillW, Height - 3);
                    using (GraphicsPath fillPath = CreateRoundRect(fillRect, Math.Max(3, rad - 1)))
                    using (SolidBrush fillBrush = new SolidBrush(_fillColor))
                    {
                        e.Graphics.FillPath(fillBrush, fillPath);
                        if (_animated && _value < 100 && fillW > 24)
                        {
                            e.Graphics.SetClip(fillPath);
                            int bandW = Math.Max(48, fillW / 3);
                            int cx = (int)(fillRect.X + _shimmerPos * fillW) - bandW / 2;
                            Rectangle shimmerRect = new Rectangle(cx, fillRect.Y, bandW, fillRect.Height);
                            using (LinearGradientBrush lg = new LinearGradientBrush(
                                shimmerRect,
                                Color.FromArgb(0, 255, 255, 255),
                                Color.FromArgb(0, 255, 255, 255),
                                LinearGradientMode.Horizontal))
                            {
                                ColorBlend blend = new ColorBlend();
                                blend.Colors = new Color[] {
                                    Color.FromArgb(0, 255, 255, 255),
                                    Color.FromArgb(75, 255, 255, 255),
                                    Color.FromArgb(0, 255, 255, 255)
                                };
                                blend.Positions = new float[] { 0f, 0.5f, 1f };
                                lg.InterpolationColors = blend;
                                e.Graphics.FillRectangle(lg, shimmerRect);
                            }
                            e.Graphics.ResetClip();
                        }
                    }
                }
                e.Graphics.DrawPath(border, track);
            }
        }

        internal static GraphicsPath CreateRoundRect(Rectangle r, int radius)
        {
            int d = Math.Min(radius * 2, Math.Min(r.Width, r.Height));
            if (d < 2) d = 2;
            GraphicsPath gp = new GraphicsPath();
            gp.AddArc(r.X, r.Y, d, d, 180, 90);
            gp.AddArc(r.Right - d, r.Y, d, d, 270, 90);
            gp.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
            gp.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
            gp.CloseFigure();
            return gp;
        }
    }

    internal static class PayloadExtractor
    {
        public const string ResourceName = "ChinoTV.payload.zip";
        public const string AppVersion = "0.0.0";

        public static string DefaultInstallDir
        {
            get
            {
                string localAppData = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
                return Path.Combine(localAppData, "ChinoTV");
            }
        }

        public static int ExtractTo(string targetDir)
        {
            Assembly asm = Assembly.GetExecutingAssembly();
            Stream resStream = asm.GetManifestResourceStream(ResourceName);
            if (resStream == null)
            {
                throw new InvalidOperationException("Embedded payload resource not found: " + ResourceName);
            }

            Directory.CreateDirectory(targetDir);
            string fullTargetRoot = Path.GetFullPath(targetDir).TrimEnd(Path.DirectorySeparatorChar) + Path.DirectorySeparatorChar;
            int count = 0;

            using (resStream)
            using (ZipArchive archive = new ZipArchive(resStream, ZipArchiveMode.Read))
            {
                foreach (ZipArchiveEntry entry in archive.Entries)
                {
                    string rawName = entry.FullName.Replace('/', '\\');
                    if (rawName.StartsWith("Chino-TV\\", StringComparison.OrdinalIgnoreCase))
                    {
                        rawName = rawName.Substring("Chino-TV\\".Length);
                    }
                    rawName = rawName.TrimStart('\\');
                    if (string.IsNullOrEmpty(rawName) || rawName.EndsWith("\\"))
                    {
                        continue;
                    }
                    if (rawName.Equals("LEEME-PRIMERO.txt", StringComparison.OrdinalIgnoreCase) ||
                        rawName.Equals("config.json", StringComparison.OrdinalIgnoreCase))
                    {
                        continue;
                    }

                    string destPath = Path.GetFullPath(Path.Combine(targetDir, rawName));
                    if (!destPath.StartsWith(fullTargetRoot, StringComparison.OrdinalIgnoreCase))
                    {
                        throw new InvalidOperationException("Invalid path in package: " + rawName);
                    }

                    string parentDir = Path.GetDirectoryName(destPath);
                    if (!string.IsNullOrEmpty(parentDir))
                    {
                        Directory.CreateDirectory(parentDir);
                    }

                    using (Stream entryStream = entry.Open())
                    using (FileStream fs = new FileStream(destPath, FileMode.Create, FileAccess.Write, FileShare.None))
                    {
                        entryStream.CopyTo(fs);
                    }
                    count++;
                }
            }
            return count;
        }

        public static void RegisterUninstaller(string installDir)
        {
            try
            {
                string targetExe = Path.Combine(installDir, "Chino-TV-Setup.exe");
                string currentExe = Application.ExecutablePath;
                if (!string.IsNullOrEmpty(currentExe) &&
                    File.Exists(currentExe) &&
                    !string.Equals(Path.GetFullPath(currentExe), Path.GetFullPath(targetExe), StringComparison.OrdinalIgnoreCase))
                {
                    try
                    {
                        File.Copy(currentExe, targetExe, true);
                    }
                    catch
                    {
                    }
                }

                string iconPath = Path.Combine(installDir, "instalador\\chino-tv.ico");
                using (RegistryKey key = Registry.CurrentUser.CreateSubKey(@"Software\Microsoft\Windows\CurrentVersion\Uninstall\ChinoTV"))
                {
                    if (key != null)
                    {
                        key.SetValue("DisplayName", "Zimu Subtitler");
                        key.SetValue("DisplayVersion", AppVersion);
                        key.SetValue("Publisher", "Zimu Subtitler");
                        key.SetValue("InstallLocation", installDir);
                        if (File.Exists(iconPath))
                        {
                            key.SetValue("DisplayIcon", iconPath);
                        }
                        else if (File.Exists(targetExe))
                        {
                            key.SetValue("DisplayIcon", targetExe);
                        }
                        key.SetValue("UninstallString", "\"" + targetExe + "\" --uninstall");
                        key.SetValue("URLInfoAbout", "https://pablowdev.github.io/chino-tv/");
                        key.SetValue("NoModify", 1, RegistryValueKind.DWord);
                        key.SetValue("NoRepair", 1, RegistryValueKind.DWord);
                    }
                }

                // Activar inicio automatico en segundo plano (--minimized) salvo que el usuario lo haya desactivado
                bool autoDisabled = false;
                string cfgPath = Path.Combine(installDir, "config.json");
                if (File.Exists(cfgPath))
                {
                    try
                    {
                        string cfgTxt = File.ReadAllText(cfgPath, Encoding.UTF8);
                        if (cfgTxt.Contains("\"inicio_automatico\": false") || cfgTxt.Contains("\"inicio_automatico\":false"))
                        {
                            autoDisabled = true;
                        }
                    }
                    catch { }
                }
                string pyw = Path.Combine(installDir, "venv\\Scripts\\pythonw.exe");
                string panel = Path.Combine(installDir, "panel_control.py");
                if (!autoDisabled && File.Exists(pyw) && File.Exists(panel))
                {
                    using (RegistryKey runKey = Registry.CurrentUser.CreateSubKey(@"Software\Microsoft\Windows\CurrentVersion\Run"))
                    {
                        if (runKey != null)
                        {
                            runKey.SetValue("ChinoTV", "\"" + pyw + "\" \"" + panel + "\" --minimized", RegistryValueKind.String);
                        }
                    }
                }
            }
            catch
            {
            }
        }

        public static void RunUninstallGui(bool isSpanish)
        {
            string title = isSpanish ? "Desinstalar Zimu Subtitler" : "Uninstall Zimu Subtitler";
            string prompt = isSpanish
                ? "¿Querés desinstalar Zimu Subtitler de esta PC?\n\nTus videos descargados NO se van a borrar."
                : "Do you want to uninstall Zimu Subtitler from this PC?\n\nYour downloaded videos will NOT be deleted.";

            DialogResult ans = MessageBox.Show(prompt, title, MessageBoxButtons.YesNo, MessageBoxIcon.Question);
            if (ans != DialogResult.Yes)
            {
                return;
            }

            string installDir = DefaultInstallDir;
            NativeMethods.CloseRunningChinoTvPanels();
            foreach (Environment.SpecialFolder place in new[] { Environment.SpecialFolder.DesktopDirectory, Environment.SpecialFolder.Programs })
            {
                foreach (string name in new[] { "Zimu Subtitler.lnk", "Chino TV.lnk" }) // el segundo: el nombre hasta la 2.12.1
                {
                    try
                    {
                        string lnk = Path.Combine(Environment.GetFolderPath(place), name);
                        if (File.Exists(lnk)) File.Delete(lnk);
                    }
                    catch { }
                }
            }

            try
            {
                Registry.CurrentUser.DeleteSubKeyTree(@"Software\Microsoft\Windows\CurrentVersion\Uninstall\ChinoTV", false);
                Registry.CurrentUser.DeleteSubKeyTree(@"Software\Classes\AppUserModelId\ChinoTV.ControlPanel.App", false);
            }
            catch { }

            try
            {
                using (RegistryKey runKey = Registry.CurrentUser.OpenSubKey(@"Software\Microsoft\Windows\CurrentVersion\Run", true))
                {
                    if (runKey != null) runKey.DeleteValue("ChinoTV", false);
                }
            }
            catch { }

            try
            {
                if (Directory.Exists(installDir))
                {
                    ProcessStartInfo psi = new ProcessStartInfo();
                    psi.FileName = "cmd.exe";
                    psi.Arguments = "/c ping 127.0.0.1 -n 3 >nul & rmdir /s /q \"" + installDir + "\"";
                    psi.CreateNoWindow = true;
                    psi.UseShellExecute = false;
                    psi.WindowStyle = ProcessWindowStyle.Hidden;
                    Process.Start(psi);
                }
            }
            catch { }

            string doneMsg = isSpanish
                ? "Zimu Subtitler fue desinstalado.\nTus videos siguen intactos."
                : "Zimu Subtitler has been uninstalled.\nYour videos were kept intact.";
            MessageBox.Show(doneMsg, title, MessageBoxButtons.OK, MessageBoxIcon.Information);
        }
    }

    internal sealed class InstallerForm : Form
    {
        private static readonly Color BgColor = Color.FromArgb(11, 15, 23);
        private static readonly Color CardColor = Color.FromArgb(18, 24, 36);
        private static readonly Color Card2Color = Color.FromArgb(24, 33, 50);
        private static readonly Color BorderColor = Color.FromArgb(36, 48, 69);
        private static readonly Color TextColor = Color.FromArgb(243, 246, 252);
        private static readonly Color MutedColor = Color.FromArgb(147, 161, 184);
        private static readonly Color AccentColor = Color.FromArgb(229, 72, 77);
        private static readonly Color AccentHoverColor = Color.FromArgb(240, 85, 90);
        private static readonly Color GreenColor = Color.FromArgb(63, 185, 80);
        private static readonly Color AmberColor = Color.FromArgb(227, 179, 65);

        private static readonly Regex StepRegex = new Regex(@"^\[CHINOTV_STEP:(\d+)\]\s*(.+)$", RegexOptions.Compiled);

        private readonly string _installDir;
        private readonly bool _alreadyInstalled;
        private bool _isSpanish;
        private bool _installing;
        private bool _finished;
        private bool _logVisible;
        private int _lastProgress;
        private int _pipCount;
        private int _animTick;
        private string _baseStatusText = "";
        private int _collapsedHeight;
        private int _expandedHeight;

        private System.Windows.Forms.Timer _animTimer;

        private Panel _logoBadge;
        private Label _lblTitle;
        private Label _lblSubtitle;
        private DarkButton _btnLang;

        private Panel _infoCard;
        private Label _lblBullet1;
        private Label _lblBullet2;
        private Label _lblBullet3;
        private Label _lblUpdateHint;

        private Label _lblStatus;
        private Label _lblPercent;
        private DarkProgressBar _progressBar;
        private DarkButton _btnToggleLog;
        private TextBox _txtLog;

        private DarkButton _btnPrimary;
        private DarkButton _btnSecondary;

        public InstallerForm()
        {
            _installDir = PayloadExtractor.DefaultInstallDir;
            _alreadyInstalled = File.Exists(Path.Combine(_installDir, "server.py"));
            _isSpanish = IsSpanishEnvironment();

            SuspendLayout();
            BuildUi();
            AutoScaleDimensions = new SizeF(96f, 96f);
            AutoScaleMode = AutoScaleMode.Dpi;
            ResumeLayout(false);
            PerformLayout();
            _collapsedHeight = ClientSize.Height;
            _expandedHeight = _txtLog.Bottom + Math.Max(16, (int)Math.Round(18.0 * (_collapsedHeight / 420.0)));
            ApplyLanguage();

            _animTimer = new System.Windows.Forms.Timer();
            _animTimer.Interval = 45;
            _animTimer.Tick += OnAnimTick;
        }

        internal static bool IsSpanishEnvironment()
        {
            return CultureInfo.CurrentUICulture.TwoLetterISOLanguageName.Equals("es", StringComparison.OrdinalIgnoreCase) ||
                   CultureInfo.CurrentCulture.TwoLetterISOLanguageName.Equals("es", StringComparison.OrdinalIgnoreCase);
        }

        protected override void OnHandleCreated(EventArgs e)
        {
            base.OnHandleCreated(e);
            NativeMethods.TryEnableDarkTitleBar(Handle);
        }

        private void OnAnimTick(object sender, EventArgs e)
        {
            if (!_installing) return;
            _progressBar.StepAnimation();
            _animTick++;

            // Cada ~0.45s animar los puntos suspensivos para que siempre se note actividad viva
            if (_animTick % 10 == 0 && !string.IsNullOrEmpty(_baseStatusText))
            {
                int dots = (_animTick / 10) % 3 + 1;
                string clean = _baseStatusText.TrimEnd('.');
                _lblStatus.Text = clean + new string('.', dots);
            }

            // Mientras pip instala paquetes pesados (entre 68% y 84%), avanzar suavemente cada ~4.5s
            if (_animTick % 100 == 0 && _lastProgress >= 68 && _lastProgress < 84)
            {
                _lastProgress++;
                _progressBar.Value = _lastProgress;
                _lblPercent.Text = string.Format("{0}%", _lastProgress);
            }
            else if (_animTick % 120 == 0 && _lastProgress >= 86 && _lastProgress < 94)
            {
                _lastProgress++;
                _progressBar.Value = _lastProgress;
                _lblPercent.Text = string.Format("{0}%", _lastProgress);
            }
        }

        private void BuildUi()
        {
            Text = "Zimu Subtitler";
            StartPosition = FormStartPosition.CenterScreen;
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            MinimizeBox = true;
            BackColor = BgColor;
            ForeColor = TextColor;
            Font = new Font("Segoe UI", 9.5f, FontStyle.Regular);
            ClientSize = new Size(560, 420);

            try
            {
                Icon exeIcon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
                if (exeIcon != null) Icon = exeIcon;
            }
            catch { }

            _logoBadge = new Panel();
            _logoBadge.Bounds = new Rectangle(28, 24, 52, 52);
            _logoBadge.BackColor = BgColor;
            _logoBadge.Paint += delegate(object s, PaintEventArgs pe)
            {
                pe.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
                int w = _logoBadge.ClientSize.Width;
                int h = _logoBadge.ClientSize.Height;
                Rectangle r = new Rectangle(0, 0, Math.Max(10, w - 1), Math.Max(10, h - 1));
                int rad = Math.Max(6, w / 4);
                using (GraphicsPath gp = DarkProgressBar.CreateRoundRect(r, rad))
                using (SolidBrush br = new SolidBrush(AccentColor))
                {
                    pe.Graphics.FillPath(br, gp);
                }
                using (Font f = new Font("Microsoft YaHei UI", 20f, FontStyle.Bold))
                using (SolidBrush tb = new SolidBrush(Color.White))
                {
                    StringFormat sf = new StringFormat();
                    sf.Alignment = StringAlignment.Center;
                    sf.LineAlignment = StringAlignment.Center;
                    pe.Graphics.DrawString("中", f, tb, new RectangleF(0, 1, w, h), sf);
                }
            };
            Controls.Add(_logoBadge);

            _lblTitle = new Label();
            _lblTitle.Bounds = new Rectangle(94, 24, 340, 30);
            _lblTitle.Font = new Font("Segoe UI", 16.5f, FontStyle.Bold);
            _lblTitle.ForeColor = TextColor;
            _lblTitle.Text = "Zimu Subtitler";
            Controls.Add(_lblTitle);

            _lblSubtitle = new Label();
            _lblSubtitle.Bounds = new Rectangle(96, 56, 360, 22);
            _lblSubtitle.Font = new Font("Segoe UI", 9.5f, FontStyle.Regular);
            _lblSubtitle.ForeColor = MutedColor;
            Controls.Add(_lblSubtitle);

            _btnLang = new DarkButton();
            _btnLang.Bounds = new Rectangle(470, 28, 62, 28);
            _btnLang.CustomBorderColor = BorderColor;
            _btnLang.FlatAppearance.MouseOverBackColor = Card2Color;
            _btnLang.BackColor = CardColor;
            _btnLang.ForeColor = MutedColor;
            _btnLang.DisabledBackColor = CardColor;
            _btnLang.DisabledForeColor = Color.FromArgb(90, 102, 122);
            _btnLang.Font = new Font("Segoe UI", 8.5f, FontStyle.Bold);
            _btnLang.Cursor = Cursors.Hand;
            _btnLang.Click += delegate
            {
                _isSpanish = !_isSpanish;
                ApplyLanguage();
            };
            Controls.Add(_btnLang);

            _infoCard = new Panel();
            _infoCard.Bounds = new Rectangle(28, 96, 504, 164);
            _infoCard.BackColor = CardColor;
            _infoCard.Paint += delegate(object s, PaintEventArgs pe)
            {
                using (Pen p = new Pen(BorderColor, 1f))
                {
                    pe.Graphics.DrawRectangle(p, 0, 0, _infoCard.Width - 1, _infoCard.Height - 1);
                }
            };
            Controls.Add(_infoCard);

            _lblBullet1 = CreateBulletLabel(16, 16);
            _lblBullet2 = CreateBulletLabel(16, 54);
            _lblBullet3 = CreateBulletLabel(16, 92);
            _infoCard.Controls.Add(_lblBullet1);
            _infoCard.Controls.Add(_lblBullet2);
            _infoCard.Controls.Add(_lblBullet3);

            _lblUpdateHint = new Label();
            _lblUpdateHint.Bounds = new Rectangle(16, 130, 472, 24);
            _lblUpdateHint.Font = new Font("Segoe UI", 8.5f, FontStyle.Italic);
            _lblUpdateHint.ForeColor = GreenColor;
            _infoCard.Controls.Add(_lblUpdateHint);

            _lblStatus = new Label();
            _lblStatus.Bounds = new Rectangle(28, 278, 434, 22);
            _lblStatus.Font = new Font("Segoe UI", 9.5f, FontStyle.Regular);
            _lblStatus.ForeColor = TextColor;
            Controls.Add(_lblStatus);

            _lblPercent = new Label();
            _lblPercent.Bounds = new Rectangle(466, 278, 66, 22);
            _lblPercent.Font = new Font("Segoe UI", 9.5f, FontStyle.Bold);
            _lblPercent.ForeColor = MutedColor;
            _lblPercent.TextAlign = ContentAlignment.MiddleRight;
            _lblPercent.Text = "";
            Controls.Add(_lblPercent);

            _progressBar = new DarkProgressBar();
            _progressBar.Bounds = new Rectangle(28, 306, 504, 14);
            _progressBar.Visible = false;
            Controls.Add(_progressBar);

            _btnToggleLog = new DarkButton();
            _btnToggleLog.Bounds = new Rectangle(28, 352, 142, 36);
            _btnToggleLog.FlatAppearance.MouseOverBackColor = CardColor;
            _btnToggleLog.BackColor = BgColor;
            _btnToggleLog.ForeColor = MutedColor;
            _btnToggleLog.Font = new Font("Segoe UI", 8.5f, FontStyle.Regular);
            _btnToggleLog.TextAlign = ContentAlignment.MiddleLeft;
            _btnToggleLog.Cursor = Cursors.Hand;
            _btnToggleLog.Visible = false;
            _btnToggleLog.Click += delegate { SetLogVisible(!_logVisible); };
            Controls.Add(_btnToggleLog);

            _btnSecondary = new DarkButton();
            _btnSecondary.Bounds = new Rectangle(216, 350, 112, 42);
            _btnSecondary.CustomBorderColor = BorderColor;
            _btnSecondary.FlatAppearance.MouseOverBackColor = Card2Color;
            _btnSecondary.BackColor = CardColor;
            _btnSecondary.ForeColor = TextColor;
            _btnSecondary.DisabledBackColor = Color.FromArgb(16, 22, 34);
            _btnSecondary.DisabledForeColor = Color.FromArgb(115, 128, 150);
            _btnSecondary.Font = new Font("Segoe UI", 9.5f, FontStyle.Regular);
            _btnSecondary.Cursor = Cursors.Hand;
            _btnSecondary.Click += delegate
            {
                if (!_installing) Close();
            };
            Controls.Add(_btnSecondary);

            _btnPrimary = new DarkButton();
            _btnPrimary.Bounds = new Rectangle(338, 350, 194, 42);
            _btnPrimary.FlatAppearance.MouseOverBackColor = AccentHoverColor;
            _btnPrimary.BackColor = AccentColor;
            _btnPrimary.ForeColor = Color.White;
            _btnPrimary.DisabledBackColor = Color.FromArgb(128, 46, 52);
            _btnPrimary.DisabledForeColor = Color.FromArgb(245, 225, 226);
            _btnPrimary.Font = new Font("Segoe UI", 10f, FontStyle.Bold);
            _btnPrimary.Cursor = Cursors.Hand;
            _btnPrimary.Click += OnPrimaryClick;
            Controls.Add(_btnPrimary);

            _txtLog = new TextBox();
            _txtLog.Bounds = new Rectangle(28, 412, 504, 146);
            _txtLog.Multiline = true;
            _txtLog.ReadOnly = true;
            _txtLog.ScrollBars = ScrollBars.Vertical;
            _txtLog.BackColor = Color.FromArgb(8, 11, 18);
            _txtLog.ForeColor = Color.FromArgb(182, 198, 224);
            _txtLog.BorderStyle = BorderStyle.FixedSingle;
            _txtLog.Font = new Font("Consolas", 8.5f, FontStyle.Regular);
            _txtLog.Visible = false;
            Controls.Add(_txtLog);

            FormClosing += delegate(object s, FormClosingEventArgs e)
            {
                if (_installing)
                {
                    e.Cancel = true;
                }
            };
        }

        private Label CreateBulletLabel(int x, int y)
        {
            Label lbl = new Label();
            lbl.Bounds = new Rectangle(x, y, 472, 34);
            lbl.Font = new Font("Segoe UI", 9.3f, FontStyle.Regular);
            lbl.ForeColor = TextColor;
            return lbl;
        }

        private void SetLogVisible(bool visible)
        {
            _logVisible = visible;
            _txtLog.Visible = visible;
            ClientSize = new Size(ClientSize.Width, visible ? _expandedHeight : _collapsedHeight);
            UpdateToggleLogText();
        }

        private void UpdateToggleLogText()
        {
            if (_isSpanish)
            {
                _btnToggleLog.Text = _logVisible ? "Ocultar detalle ▲" : "Ver detalle ▾";
            }
            else
            {
                _btnToggleLog.Text = _logVisible ? "Hide details ▲" : "Show details ▾";
            }
        }

        private void ApplyLanguage()
        {
            _btnLang.Text = _isSpanish ? "EN" : "ES";
            if (_isSpanish)
            {
                Text = "Instalador de Zimu Subtitler";
                _lblSubtitle.Text = "中文 · Pinyin · Español / English   ·   v" + PayloadExtractor.AppVersion;
                _lblBullet1.Text = "✓  Instalación automática en un clic.";
                _lblBullet2.Text = "✓  Prepara el reproductor, los subtítulos triples y el acceso desde el celular.";
                _lblBullet3.Text = "✓  Crea el ícono «Zimu Subtitler» en tu Escritorio y en el Menú Inicio.";
                _lblUpdateHint.Text = _alreadyInstalled
                    ? "Ya tenés Zimu Subtitler instalado: se actualizará manteniendo tus videos y ajustes."
                    : "Tus videos y tu configuración quedan siempre en tu propia PC.";

                if (!_installing && !_finished)
                {
                    _lblStatus.Text = "Listo para instalar (la primera vez tarda unos minutos).";
                    _btnPrimary.Text = _alreadyInstalled ? "Actualizar Zimu Subtitler" : "Instalar Zimu Subtitler";
                    _btnSecondary.Text = "Cancelar";
                }
                else if (_finished)
                {
                    _lblStatus.Text = "¡Listo! Ya abrimos Zimu Subtitler en tu PC y en tu navegador.";
                    _btnPrimary.Text = "Finalizar";
                    _btnSecondary.Visible = false;
                }
            }
            else
            {
                Text = "Zimu Subtitler Installer";
                _lblSubtitle.Text = "中文 · Pinyin · English / Español   ·   v" + PayloadExtractor.AppVersion;
                _lblBullet1.Text = "✓  Automatic one-click installation.";
                _lblBullet2.Text = "✓  Sets up the player, triple subtitles, and phone access.";
                _lblBullet3.Text = "✓  Adds the «Zimu Subtitler» icon to your Desktop and Start Menu.";
                _lblUpdateHint.Text = _alreadyInstalled
                    ? "Zimu Subtitler is already installed: your videos and settings will be preserved."
                    : "Your videos and settings always stay on your own PC.";

                if (!_installing && !_finished)
                {
                    _lblStatus.Text = "Ready to install (first setup takes a few minutes).";
                    _btnPrimary.Text = _alreadyInstalled ? "Update Zimu Subtitler" : "Install Zimu Subtitler";
                    _btnSecondary.Text = "Cancel";
                }
                else if (_finished)
                {
                    _lblStatus.Text = "All set! Zimu Subtitler is now open on your PC and in your browser.";
                    _btnPrimary.Text = "Finish";
                    _btnSecondary.Visible = false;
                }
            }
            UpdateToggleLogText();
        }

        private void OnPrimaryClick(object sender, EventArgs e)
        {
            if (_finished)
            {
                Close();
                return;
            }
            if (_installing) return;
            StartInstallation();
        }

        private void StartInstallation()
        {
            _installing = true;
            _finished = false;
            _lastProgress = 5;
            _pipCount = 0;
            _animTick = 0;
            _txtLog.Clear();

            _btnPrimary.Enabled = false;
            _btnPrimary.Text = _isSpanish ? "Instalando..." : "Installing...";
            _btnSecondary.Enabled = false;
            _btnLang.Enabled = false;

            _progressBar.Visible = true;
            _progressBar.FillColor = AccentColor;
            _progressBar.Value = 5;
            _progressBar.Animated = true;
            _lblPercent.Text = "5%";
            _lblPercent.ForeColor = TextColor;
            _lblStatus.ForeColor = TextColor;
            _baseStatusText = _isSpanish ? "Preparando archivos de Zimu Subtitler" : "Extracting Zimu Subtitler files";
            _lblStatus.Text = _baseStatusText + "...";
            _btnToggleLog.Visible = true;

            _animTimer.Start();

            Thread worker = new Thread(RunInstallationThread);
            worker.IsBackground = true;
            worker.Start();
        }

        private void AppendLog(string line)
        {
            if (string.IsNullOrEmpty(line)) return;
            if (InvokeRequired)
            {
                try { BeginInvoke(new Action<string>(AppendLog), line); } catch { }
                return;
            }
            _txtLog.AppendText(line + Environment.NewLine);
        }

        private void SetStep(int pct, string text)
        {
            if (InvokeRequired)
            {
                try { BeginInvoke(new Action<int, string>(SetStep), pct, text); } catch { }
                return;
            }
            if (pct > _lastProgress) _lastProgress = pct;
            _progressBar.Value = _lastProgress;
            _lblPercent.Text = string.Format("{0}%", _lastProgress);
            if (!string.IsNullOrEmpty(text))
            {
                _baseStatusText = text;
                _lblStatus.Text = text;
            }
        }

        private void HandleFineProgress(string line)
        {
            if (_lastProgress < 66 || _lastProgress >= 95) return;

            if (line.StartsWith("Collecting ", StringComparison.OrdinalIgnoreCase) ||
                line.StartsWith("Downloading ", StringComparison.OrdinalIgnoreCase) ||
                line.StartsWith("Using cached ", StringComparison.OrdinalIgnoreCase))
            {
                _pipCount++;
                int pct = Math.Min(79, 68 + (_pipCount / 2));
                string msg = _isSpanish
                    ? "Descargando componentes de Zimu Subtitler"
                    : "Downloading Zimu Subtitler components";
                SetStep(pct, msg);
            }
            else if (line.StartsWith("Building wheel", StringComparison.OrdinalIgnoreCase))
            {
                SetStep(80, _isSpanish ? "Preparando paquetes de idioma" : "Preparing language packages");
            }
            else if (line.StartsWith("Installing collected packages:", StringComparison.OrdinalIgnoreCase))
            {
                SetStep(82, _isSpanish ? "Instalando componentes en tu PC (falta poco)" : "Installing components (almost there)");
            }
            else if (line.StartsWith("Successfully installed", StringComparison.OrdinalIgnoreCase))
            {
                SetStep(85, _isSpanish ? "Componentes instalados" : "Components installed");
            }
            else if (line.IndexOf("Bajando modelo", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                SetStep(89, _isSpanish ? "Descargando traductores locales" : "Downloading offline translators");
            }
            else if (line.IndexOf("Modelo ", StringComparison.OrdinalIgnoreCase) >= 0 &&
                     line.IndexOf("listo", StringComparison.OrdinalIgnoreCase) >= 0)
            {
                SetStep(93, _isSpanish ? "Traductores listos" : "Translators ready");
            }
        }

        private void RunInstallationThread()
        {
            try
            {
                NativeMethods.CloseRunningChinoTvPanels();
                AppendLog("[1] Extracting Zimu Subtitler -> " + _installDir);
                int extracted = PayloadExtractor.ExtractTo(_installDir);
                AppendLog(string.Format("[OK] {0} files installed.", extracted));
                SetStep(12, _isSpanish ? "Registrando Zimu Subtitler en Windows" : "Registering Zimu Subtitler in Windows");

                PayloadExtractor.RegisterUninstaller(_installDir);
                SetStep(16, _isSpanish ? "Verificando componentes" : "Checking components");

                string psScript = Path.Combine(_installDir, "instalador\\Instalar-Chino-TV.ps1");
                if (!File.Exists(psScript))
                {
                    throw new FileNotFoundException("No se encontró el script de configuración.", psScript);
                }

                ProcessStartInfo psi = new ProcessStartInfo();
                psi.FileName = "powershell.exe";
                psi.Arguments = "-NoProfile -ExecutionPolicy Bypass -File \"" + psScript + "\" -NoLaunch";
                psi.WorkingDirectory = _installDir;
                psi.UseShellExecute = false;
                psi.CreateNoWindow = true;
                psi.RedirectStandardOutput = true;
                psi.RedirectStandardError = true;
                psi.StandardOutputEncoding = Encoding.UTF8;
                psi.StandardErrorEncoding = Encoding.UTF8;
                psi.EnvironmentVariables["PYTHONIOENCODING"] = "utf-8";

                using (Process proc = new Process())
                {
                    proc.StartInfo = psi;
                    proc.OutputDataReceived += delegate(object s, DataReceivedEventArgs ev)
                    {
                        if (ev.Data == null) return;
                        string line = ev.Data.Trim();
                        if (line.Length == 0) return;

                        Match m = StepRegex.Match(line);
                        if (m.Success)
                        {
                            int pct;
                            if (int.TryParse(m.Groups[1].Value, out pct))
                            {
                                string msg = m.Groups[2].Value.Trim();
                                SetStep(pct, msg);
                                AppendLog(string.Format("[{0}%] {1}", pct, msg));
                                return;
                            }
                        }
                        HandleFineProgress(line);
                        AppendLog(line);
                    };
                    proc.ErrorDataReceived += delegate(object s, DataReceivedEventArgs ev)
                    {
                        if (!string.IsNullOrEmpty(ev.Data))
                        {
                            AppendLog(ev.Data);
                        }
                    };

                    proc.Start();
                    proc.BeginOutputReadLine();
                    proc.BeginErrorReadLine();
                    proc.WaitForExit();

                    if (proc.ExitCode != 0)
                    {
                        throw new Exception(string.Format(
                            _isSpanish
                                ? "La instalación terminó con un error (código {0}). Revisá el detalle abajo."
                                : "Setup finished with an error (exit code {0}). Check details below.",
                            proc.ExitCode));
                    }
                }

                BeginInvoke(new Action(OnInstallSuccess));
            }
            catch (Exception ex)
            {
                BeginInvoke(new Action<string>(OnInstallError), ex.Message);
            }
        }

        private void OnInstallSuccess()
        {
            _animTimer.Stop();
            _installing = false;
            _finished = true;
            _progressBar.Animated = false;
            _progressBar.FillColor = GreenColor;
            _progressBar.Value = 100;
            _lblPercent.Text = "100%";
            _lblPercent.ForeColor = GreenColor;
            _lblStatus.ForeColor = GreenColor;

            _btnPrimary.Enabled = true;
            _btnPrimary.BackColor = GreenColor;
            _btnPrimary.FlatAppearance.MouseOverBackColor = Color.FromArgb(74, 204, 92);
            _btnSecondary.Enabled = true;
            _btnLang.Enabled = true;

            ApplyLanguage();
            // Al terminar la instalacion, abrir automaticamente el Panel (cerrando cualquier copia previa)
            // y la interfaz de Zimu Subtitler en el navegador por defecto.
            LaunchChinoTv(true);
        }

        private void OnInstallError(string message)
        {
            _animTimer.Stop();
            _installing = false;
            _finished = false;
            _progressBar.Animated = false;
            _progressBar.FillColor = AmberColor;
            _lblStatus.ForeColor = AmberColor;
            _lblStatus.Text = message;

            _btnPrimary.Enabled = true;
            _btnPrimary.BackColor = AccentColor;
            _btnPrimary.Text = _isSpanish ? "Reintentar" : "Retry";
            _btnSecondary.Enabled = true;
            _btnSecondary.Text = _isSpanish ? "Cerrar" : "Close";
            _btnLang.Enabled = true;

            SetLogVisible(true);
        }

        private void LaunchChinoTv(bool openBrowser)
        {
            try
            {
                NativeMethods.CloseRunningChinoTvPanels();
                string venvPyw = Path.Combine(_installDir, "venv\\Scripts\\pythonw.exe");
                string panelPy = Path.Combine(_installDir, "panel_control.py");
                string batPath = Path.Combine(_installDir, "Chino-TV.bat");
                string extraArgs = openBrowser ? " --replace --open-browser" : " --replace";

                if (File.Exists(venvPyw) && File.Exists(panelPy))
                {
                    ProcessStartInfo psi = new ProcessStartInfo();
                    psi.FileName = venvPyw;
                    psi.Arguments = "\"" + panelPy + "\"" + extraArgs;
                    psi.WorkingDirectory = _installDir;
                    psi.UseShellExecute = false;
                    Process.Start(psi);
                }
                else if (File.Exists(batPath))
                {
                    ProcessStartInfo psi = new ProcessStartInfo();
                    psi.FileName = batPath;
                    psi.WorkingDirectory = _installDir;
                    psi.UseShellExecute = true;
                    Process.Start(psi);
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "Zimu Subtitler", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            }
        }
    }

    internal static class Program
    {
        [STAThread]
        private static int Main(string[] args)
        {
            if (args != null && args.Length > 0)
            {
                string cmd = args[0].Trim().ToLowerInvariant();
                if (cmd == "--version" || cmd == "-v")
                {
                    Console.WriteLine("Zimu Subtitler Setup " + PayloadExtractor.AppVersion);
                    return 0;
                }
                if (cmd == "--extract-only" && args.Length >= 2)
                {
                    try
                    {
                        int n = PayloadExtractor.ExtractTo(args[1]);
                        Console.WriteLine(string.Format("OK: extracted {0} files to {1}", n, args[1]));
                        return 0;
                    }
                    catch (Exception ex)
                    {
                        Console.Error.WriteLine("ERROR: " + ex.Message);
                        return 1;
                    }
                }
                if (cmd == "--uninstall")
                {
                    try { NativeMethods.SetProcessDPIAware(); } catch { }
                    Application.EnableVisualStyles();
                    Application.SetCompatibleTextRenderingDefault(false);
                    bool isEs = InstallerForm.IsSpanishEnvironment();
                    PayloadExtractor.RunUninstallGui(isEs);
                    return 0;
                }
            }

            try { NativeMethods.SetProcessDPIAware(); } catch { }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new InstallerForm());
            return 0;
        }
    }
}
