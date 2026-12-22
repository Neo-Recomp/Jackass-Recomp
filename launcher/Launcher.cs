using System;
using System.ComponentModel;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.Windows.Forms;

internal sealed class Launcher : Form
{
    private static readonly Color Background = Color.FromArgb(22, 24, 28);
    private static readonly Color Field = Color.FromArgb(36, 39, 45);
    private static readonly Color Ink = Color.FromArgb(244, 245, 246);
    private static readonly Color Accent = Color.FromArgb(255, 208, 111);
    private static readonly Color Muted = Color.FromArgb(177, 183, 193);

    private readonly string root = AppDomain.CurrentDomain.BaseDirectory;
    private readonly TextBox disc = new TextBox();
    private readonly ComboBox language = Options("English", "Português (Brasil)", "Español");
    private readonly ComboBox display = Options("Windowed", "Fullscreen");
    private readonly ComboBox renderer = Options("DirectX 12", "Vulkan");
    private readonly ComboBox scale = Options("1x", "2x", "3x (1080p)", "4x (1440p / 4K)");
    private readonly ComboBox frameRate = Options("PAL (default)", "30 FPS cap", "60 Hz (test)");
    private readonly ComboBox prompts = Options("Keyboard and mouse", "PS2 controller");
    private readonly CheckBox widescreen = new CheckBox { Text = "Widescreen", Checked = true, AutoSize = true };
    private string Game { get { return Path.Combine(root, @"games\jackass-pc"); } }
    private string Settings { get { return Path.Combine(Game, "launcher.local.ini"); } }

    [STAThread]
    private static int Main(string[] args)
    {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        using (var launcher = new Launcher())
        {
            if (args.Length == 1 && args[0] == "--check")
            {
                launcher.CreateControl();
                launcher.PerformLayout();
                using (var preview = new Bitmap(launcher.Width, launcher.Height))
                using (var qr = Banner.LoadImage("discord-qr.png"))
                using (var artwork = Banner.LoadImage("skatepark.png"))
                {
                    launcher.DrawToBitmap(preview, new Rectangle(Point.Empty, preview.Size));
                    var playButton = launcher.AcceptButton as Button;
                    return qr != null && artwork != null && playButton != null && playButton.Height >= 40 ? 0 : 1;
                }
            }
            Application.Run(launcher);
        }
        return 0;
    }

    private static readonly string[,] Translations =
    {
        { "Game settings", "Configurações do jogo", "Ajustes del juego" },
        { "Launcher language", "Idioma do launcher", "Idioma del lanzador" },
        { "PS2 disc", "Disco PS2", "Disco de PS2" },
        { "Browse", "Procurar", "Buscar" },
        { "Display mode", "Modo de tela", "Modo de pantalla" },
        { "Renderer", "Renderizador", "Renderizador" },
        { "Internal resolution", "Resolução interna", "Resolución interna" },
        { "Frame rate", "Taxa de quadros", "Fotogramas por segundo" },
        { "Button prompts", "Ícones dos botões", "Iconos de los botones" },
        { "Widescreen", "Tela ampla", "Pantalla panorámica" },
        { "Controls", "Controles", "Controles" },
        { "Game folder", "Pasta do jogo", "Carpeta del juego" },
        { "Play", "Jogar", "Jugar" },
        { "Windowed", "Janela", "Ventana" },
        { "Fullscreen", "Tela cheia", "Pantalla completa" },
        { "PAL (default)", "PAL (padrão)", "PAL (predeterminado)" },
        { "30 FPS cap", "Limite de 30 FPS", "Límite de 30 FPS" },
        { "60 Hz (test)", "60 Hz (teste)", "60 Hz (prueba)" },
        { "Keyboard and mouse", "Teclado e mouse", "Teclado y ratón" },
        { "PS2 controller", "Controle PS2", "Mando de PS2" },
        { "Select a valid ISO path.", "Selecione um caminho de ISO válido.", "Selecciona una ruta de ISO válida." },
        { "The ISO path is too long.", "O caminho da ISO é muito longo.", "La ruta de la ISO es demasiado larga." },
        { "The runner was not found in build/native-jackass-pc.", "O executável do recomp não foi encontrado em build/native-jackass-pc.", "No se encontró el ejecutable en build/native-jackass-pc." },
        { "Select the European game ISO.", "Selecione a ISO europeia do jogo.", "Selecciona la ISO europea del juego." },
        { "Extract SLES_546.63 from the game ISO.", "O executável SLES_546.63 precisa ser extraído da ISO.", "Extrae SLES_546.63 de la ISO del juego." },
    };

    private string Translate(string english)
    {
        int selected = language.SelectedIndex;
        if (selected <= 0) return english;
        for (int row = 0; row < Translations.GetLength(0); row++)
            if (Translations[row, 0] == english) return Translations[row, selected];
        return english;
    }

    private void ApplyLanguage(Control control)
    {
        var box = control as ComboBox;
        var options = control.Tag as string[];
        if (box != null && box != language && options != null)
        {
            int selection = box.SelectedIndex;
            box.BeginUpdate();
            box.Items.Clear();
            foreach (string option in options) box.Items.Add(Translate(option));
            box.SelectedIndex = selection;
            box.EndUpdate();
        }
        if (control is Label || control is Button || control is CheckBox)
        {
            if (control.Tag == null) control.Tag = control.Text;
            control.Text = Translate((string)control.Tag);
        }
        if (control.Tag == null && !String.IsNullOrEmpty(control.AccessibleName))
            control.Tag = control.AccessibleName;
        if (!String.IsNullOrEmpty(control.AccessibleName))
        {
            string name = control.Tag as string ?? control.AccessibleDescription ?? control.AccessibleName;
            control.AccessibleDescription = name;
            control.AccessibleName = Translate(name);
        }
        foreach (Control child in control.Controls) ApplyLanguage(child);
    }

    private Launcher()
    {
        Text = "Jackass: The Game";
        Font = new Font("Segoe UI", 10);
        AutoScaleMode = AutoScaleMode.Font;
        StartPosition = FormStartPosition.CenterScreen;
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false;
        ClientSize = new Size(940, 558);
        BackColor = Background;
        ForeColor = Ink;

        var main = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, RowCount = 1 };
        main.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 224));
        main.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        main.Controls.Add(new Banner(), 0, 0);

        var layout = new TableLayoutPanel
        {
            Dock = DockStyle.Fill, Padding = new Padding(30, 24, 30, 22), ColumnCount = 3, RowCount = 10
        };
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 147));
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 60));
        for (int row = 0; row < 8; row++)
            layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 48));
        layout.RowStyles.Add(new RowStyle(SizeType.Percent, 100));

        var heading = new Label
        {
            Text = "Game settings", Dock = DockStyle.Fill, Font = new Font("Segoe UI", 19, FontStyle.Bold)
        };
        layout.Controls.Add(heading, 0, 0);
        layout.SetColumnSpan(heading, 3);

        disc.Dock = DockStyle.Fill;
        disc.BorderStyle = BorderStyle.FixedSingle;
        disc.AccessibleName = "PS2 disc";
        disc.BackColor = Field;
        disc.ForeColor = Ink;
        disc.Text = Path.Combine(Game, "disc.iso");
        renderer.SelectedIndex = 1;
        scale.SelectedIndex = 2;

        AddRow(layout, 1, "Launcher language", language, true);
        AddRow(layout, 2, "PS2 disc", disc, false);
        layout.Controls.Add(Button("Browse", Browse), 2, 2);
        AddRow(layout, 3, "Display mode", display, true);
        AddRow(layout, 4, "Renderer", renderer, true);
        AddRow(layout, 5, "Internal resolution", scale, true);
        AddRow(layout, 6, "Frame rate", frameRate, true);
        AddRow(layout, 7, "Button prompts", prompts, true);
        layout.Controls.Add(widescreen, 1, 8);

        var actions = new FlowLayoutPanel { Dock = DockStyle.Fill, WrapContents = false };
        actions.Controls.Add(Button("Controls", delegate { Open(Path.Combine(Game, "keys.ini"), "notepad.exe"); }));
        actions.Controls.Add(Button("Game folder", delegate { Open(Game, "explorer.exe"); }));
        layout.Controls.Add(actions, 0, 9);
        layout.SetColumnSpan(actions, 2);

        var play = Button("Play", Play);
        play.Anchor = AnchorStyles.Top | AnchorStyles.Right;
        play.BackColor = Accent;
        play.ForeColor = Background;
        play.Font = new Font(Font, FontStyle.Bold);
        play.MinimumSize = new Size(120, 44);
        play.FlatAppearance.BorderSize = 0;
        layout.Controls.Add(play, 2, 9);
        AcceptButton = play;
        main.Controls.Add(layout, 1, 0);
        Controls.Add(main);
        LoadSettings();
        ApplyLanguage(layout);
        language.SelectedIndexChanged += delegate
        {
            layout.SuspendLayout();
            ApplyLanguage(layout);
            layout.ResumeLayout(true);
            SaveSettings();
        };
        FormClosing += delegate { SaveSettings(); };
    }

    private static ComboBox Options(params string[] values)
    {
        var box = new ComboBox
        {
            DropDownStyle = ComboBoxStyle.DropDownList, Dock = DockStyle.Fill,
            BackColor = Field, ForeColor = Ink, FlatStyle = FlatStyle.Flat
        };
        box.Tag = values;
        box.Items.AddRange(values);
        box.SelectedIndex = 0;
        return box;
    }

    private static Button Button(string text, EventHandler click)
    {
        var button = new Button
        {
            Text = text, AutoSize = true, FlatStyle = FlatStyle.Flat, Padding = new Padding(8, 2, 8, 2),
            BackColor = Field, ForeColor = Ink
        };
        button.FlatAppearance.BorderColor = Color.FromArgb(63, 68, 78);
        button.MinimumSize = new Size(0, 34);
        button.Click += click;
        return button;
    }

    private static void AddRow(TableLayoutPanel layout, int row, string label, Control field, bool span)
    {
        field.AccessibleName = label;
        layout.Controls.Add(new Label { Text = label, ForeColor = Muted, AutoSize = true, Margin = new Padding(3, 6, 3, 0) }, 0, row);
        layout.Controls.Add(field, 1, row);
        if (span) layout.SetColumnSpan(field, 2);
    }

    private void Browse(object sender, EventArgs args)
    {
        using (var dialog = new OpenFileDialog { Filter = Translate("PS2 disc") + " (*.iso)|*.iso", CheckFileExists = true })
        {
            if (dialog.ShowDialog(this) == DialogResult.OK) disc.Text = dialog.FileName;
        }
    }

    private void LoadSettings()
    {
        try
        {
            if (!File.Exists(Settings)) return;
            var values = File.ReadAllLines(Settings);
            if (values.Length < 7) return;
            disc.Text = values[0];
            var boxes = new[] { display, renderer, scale, frameRate, prompts };
            for (int index = 0; index < boxes.Length; index++)
            {
                int selection;
                if (Int32.TryParse(values[index + 1], out selection) && selection >= 0 && selection < boxes[index].Items.Count)
                    boxes[index].SelectedIndex = selection;
            }
            widescreen.Checked = values[6] != "False";
            int selected;
            if (values.Length > 7 && Int32.TryParse(values[7], out selected) && selected >= 0 && selected < language.Items.Count)
                language.SelectedIndex = selected;
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
    }

    private void SaveSettings()
    {
        try
        {
            Directory.CreateDirectory(Game);
            File.WriteAllLines(Settings, new[] { disc.Text, display.SelectedIndex.ToString(), renderer.SelectedIndex.ToString(),
                scale.SelectedIndex.ToString(), frameRate.SelectedIndex.ToString(), prompts.SelectedIndex.ToString(),
                widescreen.Checked.ToString(), language.SelectedIndex.ToString() });
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
    }

    private void Play(object sender, EventArgs args)
    {
        string runner = Path.Combine(root, @"build\native-jackass-pc\ps2run.exe");
        string elf = Path.Combine(Game, @"patched\SLES_546.63");
        if (!File.Exists(elf)) elf = Path.Combine(Game, @"disc\SLES_546.63");
        string iso;
        try { iso = Path.GetFullPath(Path.Combine(root, disc.Text.Trim())); }
        catch (ArgumentException) { ShowError("Select a valid ISO path."); return; }
        catch (NotSupportedException) { ShowError("Select a valid ISO path."); return; }
        catch (PathTooLongException) { ShowError("The ISO path is too long."); return; }

        if (!File.Exists(runner)) { ShowError("The runner was not found in build/native-jackass-pc."); return; }
        if (!File.Exists(iso)) { ShowError("Select the European game ISO."); return; }
        if (!File.Exists(elf)) { ShowError("Extract SLES_546.63 from the game ISO."); return; }

        string patches = Path.Combine(Game, "patches.txt");
        string keys = Path.Combine(Game, "keys.ini");
        string vuCxx = FindVuCompiler(runner);

        var start = new ProcessStartInfo(runner)
        {
            WorkingDirectory = root, UseShellExecute = false, CreateNoWindow = true,
            Arguments = Quote(elf) + " --disc " + Quote(iso) + " --game-dir " + Quote(Game) +
                " --quick-dir " + Quote(Game) +
                " --memcard " + Quote(Path.Combine(Game, "jackass-pc.ps2")) +
                (frameRate.SelectedIndex == 2 ? " --ntsc" : " --pal") +
                (display.SelectedIndex == 1 ? " --fullscreen" : " --window") +
                (widescreen.Checked ? " --widescreen" : "") +
                (File.Exists(patches) ? " --patches " + Quote(patches) : "")
        };
        var env = start.EnvironmentVariables;
        env["PS2APP_NO_UPDATE_CHECK"] = "1";
        env["PS2_SCALE"] = (scale.SelectedIndex + 1).ToString();
        env["PS2_SHARP_2D"] = "2";
        env["PS2_GPU_BACKEND"] = renderer.SelectedIndex == 1 ? "vulkan" : "dx12";
        if (File.Exists(keys)) env["PS2_KEYS"] = keys;
        if (!String.IsNullOrEmpty(vuCxx)) env["PS2_VU_CXX"] = vuCxx;
        if (frameRate.SelectedIndex == 1) env["PS2_PACE"] = "30 copy";
        else env.Remove("PS2_PACE");
        if (prompts.SelectedIndex == 1)
        {
            env["PS2_TEX_OVERRIDES"] = "0";
            env.Remove("PS2_TEX_OVERRIDE_DIR");
            env.Remove("PS2_TEX_OVERRIDE_ALL");
        }
        else
        {
            env.Remove("PS2_TEX_OVERRIDES");
            env["PS2_TEX_OVERRIDE_DIR"] = Path.Combine(Game, "textures");
            env["PS2_TEX_OVERRIDE_ALL"] = "1";
        }

        try
        {
            using (Process process = Process.Start(start)) SaveSettings();
        }
        catch (Win32Exception ex) { ShowError(ex.Message); }
    }

    private string FindVuCompiler(string runner)
    {
        string existing = Environment.GetEnvironmentVariable("PS2_VU_CXX");
        if (!String.IsNullOrEmpty(existing) && File.Exists(existing)) return existing;

        string runnerDir = Path.GetDirectoryName(runner) ?? root;
        var candidates = new[]
        {
            Path.Combine(root, @"tools\portable\llvm-mingw\bin\clang++.exe"),
            Path.Combine(runnerDir, @"compiler\bin\clang++.exe"),
        };
        foreach (string candidate in candidates)
            if (File.Exists(candidate)) return candidate;

        try
        {
            string sharedRoot = Path.GetFullPath(Path.Combine(root, @"..\..\..\90 - Ferramentas Compartilhadas"));
            if (Directory.Exists(sharedRoot))
            {
                foreach (string dir in Directory.GetDirectories(sharedRoot, "*LLVM-MinGW*"))
                {
                    string clang = Path.Combine(dir, @"bin\clang++.exe");
                    if (File.Exists(clang)) return clang;
                }
            }
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }

        return null;
    }

    private void Open(string path, string program)
    {
        try { Process.Start(program, Quote(path)); }
        catch (Win32Exception ex) { ShowError(ex.Message); }
    }

    private void ShowError(string message)
    {
        MessageBox.Show(this, Translate(message), Text, MessageBoxButtons.OK, MessageBoxIcon.Error);
    }

    private static string Quote(string path) { return "\"" + path + "\""; }

    private sealed class Banner : Control
    {
        private readonly Bitmap discordCode = LoadImage("discord-qr.png");
        private readonly Bitmap artwork = LoadImage("skatepark.png");

        internal Banner()
        {
            Dock = DockStyle.Fill;
            Margin = Padding.Empty;
            DoubleBuffered = true;
            AccessibleName = "Jackass: The Game";
        }

        internal static Bitmap LoadImage(string name)
        {
            using (Stream stream = typeof(Banner).Assembly.GetManifestResourceStream(name))
            {
                if (stream == null) return null;
                using (var image = new Bitmap(stream)) return new Bitmap(image);
            }
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing && discordCode != null) discordCode.Dispose();
            if (disposing && artwork != null) artwork.Dispose();
            base.Dispose(disposing);
        }

        protected override void OnPaint(PaintEventArgs args)
        {
            base.OnPaint(args);
            if (Width < 1 || Height < 1) return;
            var g = args.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.ScaleTransform(Width / 224f, Height / 515f);
            var panelColor = Color.FromArgb(13, 17, 30);
            var mint = Color.FromArgb(62, 245, 175);
            var artworkArea = new Rectangle(0, 0, 224, 515);
            using (var panel = new SolidBrush(panelColor))
            using (var ink = new SolidBrush(Ink))
            using (var brand = new SolidBrush(mint))
            using (var title = new Font("Segoe UI", 20f, FontStyle.Bold, GraphicsUnit.Pixel))
            using (var subtitle = new Font("Segoe UI", 12f, FontStyle.Bold, GraphicsUnit.Pixel))
            using (var center = new StringFormat { Alignment = StringAlignment.Center })
            {
                g.FillRectangle(panel, artworkArea);
                if (artwork != null)
                {
                    float zoom = Math.Max(artworkArea.Width / (float)artwork.Width, artworkArea.Height / (float)artwork.Height);
                    float cropWidth = artworkArea.Width / zoom;
                    float cropHeight = artworkArea.Height / zoom;
                    g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                    g.DrawImage(artwork, artworkArea, (artwork.Width - cropWidth) / 2,
                        (artwork.Height - cropHeight) / 2, cropWidth, cropHeight, GraphicsUnit.Pixel);
                    using (var shade = new LinearGradientBrush(artworkArea, panelColor, panelColor, 90f))
                    {
                        shade.InterpolationColors = new ColorBlend
                        {
                            Positions = new[] { 0f, 0.27f, 0.53f, 0.74f, 1f },
                            Colors = new[] { Color.FromArgb(215, panelColor), Color.FromArgb(158, panelColor),
                                Color.FromArgb(0, panelColor), Color.FromArgb(115, panelColor), Color.FromArgb(220, panelColor) }
                        };
                        g.FillRectangle(shade, artworkArea);
                    }
                }
                using (var upper = new Pen(mint, 5))
                using (var lower = new Pen(Color.FromArgb(133, 151, 255), 5))
                {
                    g.DrawLines(upper, new[] { new Point(86, 78), new Point(86, 31), new Point(97, 31),
                        new Point(128, 59), new Point(128, 31), new Point(138, 31), new Point(138, 79) });
                    g.DrawLines(lower, new[] { new Point(91, 78), new Point(96, 78), new Point(96, 44),
                        new Point(130, 79), new Point(138, 79) });
                    g.FillEllipse(panel, 80, 22, 12, 12);
                    g.DrawEllipse(upper, 80, 22, 12, 12);
                    g.FillEllipse(panel, 132, 73, 12, 12);
                    g.DrawEllipse(lower, 132, 73, 12, 12);
                }
                g.DrawString("NEO RECOMP", subtitle, brand, new PointF(112, 97), center);
                g.DrawString("Jackass: The Game", title, ink, new PointF(112, 113), center);
                if (discordCode != null)
                {
                    g.DrawString("DISCORD", subtitle, ink, new PointF(112, 477), center);

                    // Draw square QR modules in device pixels, even when Windows scales the form.
                    g.ResetTransform();
                    int size = (int)Math.Round(Width * 106f / 224f);
                    int left = (Width - size) / 2;
                    int top = (int)Math.Round(Height * 352f / 515f);
                    int border = Math.Max(5, size / 18);
                    g.FillRectangle(Brushes.White, left - border, top - border, size + 2 * border, size + 2 * border);
                    g.InterpolationMode = InterpolationMode.NearestNeighbor;
                    g.PixelOffsetMode = PixelOffsetMode.Half;
                    g.DrawImage(discordCode, new Rectangle(left, top, size, size));
                }
            }
        }
    }
}
