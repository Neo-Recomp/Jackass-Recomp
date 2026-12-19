using System;
using System.ComponentModel;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.Windows.Forms;

internal sealed class Launcher : Form
{
    private static readonly Color Background = Color.FromArgb(27, 28, 32);
    private static readonly Color Field = Color.FromArgb(45, 46, 53);
    private static readonly Color Ink = Color.FromArgb(249, 238, 222);
    private static readonly Color Brass = Color.FromArgb(224, 177, 112);

    private readonly string root = AppDomain.CurrentDomain.BaseDirectory;
    private readonly TextBox disc = new TextBox();
    private readonly ComboBox display = Options("Janela", "Tela cheia");
    private readonly ComboBox renderer = Options("DirectX 12", "Vulkan");
    private readonly ComboBox scale = Options("1x", "2x", "3x (1080p)", "4x (1440p / 4K)");
    private readonly ComboBox frameRate = Options("PAL (padrão)", "Limite de 30 FPS", "60 Hz (teste)");
    private readonly ComboBox prompts = Options("Teclado e mouse", "Controle PS2");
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
                using (var qr = Banner.LoadDiscordCode())
                    return launcher.AcceptButton == null || qr == null ? 1 : 0;
            }
            Application.Run(launcher);
        }
        return 0;
    }

    private Launcher()
    {
        Text = "Jackass: The Game";
        Font = new Font("Segoe UI", 10);
        AutoScaleMode = AutoScaleMode.Font;
        StartPosition = FormStartPosition.CenterScreen;
        FormBorderStyle = FormBorderStyle.FixedDialog;
        MaximizeBox = false;
        ClientSize = new Size(900, 465);
        BackColor = Background;
        ForeColor = Ink;

        var main = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, RowCount = 1 };
        main.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 194));
        main.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        main.Controls.Add(new Banner(), 0, 0);

        var layout = new TableLayoutPanel
        {
            Dock = DockStyle.Fill, Padding = new Padding(27, 30, 27, 22), ColumnCount = 3, RowCount = 8
        };
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 147));
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        for (int row = 0; row < 7; row++)
            layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 47));
        layout.RowStyles.Add(new RowStyle(SizeType.Percent, 100));

        disc.Dock = DockStyle.Fill;
        disc.BackColor = Field;
        disc.ForeColor = Ink;
        disc.Text = Path.Combine(Game, "disc.iso");
        scale.SelectedIndex = 2;

        AddRow(layout, 0, "Disco PS2", disc, false);
        layout.Controls.Add(Button("Procurar", Browse), 2, 0);
        AddRow(layout, 1, "Modo de tela", display, true);
        AddRow(layout, 2, "Renderizador", renderer, true);
        AddRow(layout, 3, "Resolução interna", scale, true);
        AddRow(layout, 4, "Taxa de quadros", frameRate, true);
        AddRow(layout, 5, "Ícones dos botões", prompts, true);
        layout.Controls.Add(widescreen, 1, 6);

        var actions = new FlowLayoutPanel { Dock = DockStyle.Fill, WrapContents = false };
        actions.Controls.Add(Button("Controles", delegate { Open(Path.Combine(Game, "keys.ini"), "notepad.exe"); }));
        actions.Controls.Add(Button("Pasta do jogo", delegate { Open(Game, "explorer.exe"); }));
        layout.Controls.Add(actions, 0, 7);
        layout.SetColumnSpan(actions, 2);

        var play = Button("Jogar", Play);
        play.Anchor = AnchorStyles.Top | AnchorStyles.Right;
        play.BackColor = Brass;
        play.ForeColor = Background;
        play.Font = new Font(Font, FontStyle.Bold);
        play.MinimumSize = new Size(103, 0);
        layout.Controls.Add(play, 2, 7);
        AcceptButton = play;
        main.Controls.Add(layout, 1, 0);
        Controls.Add(main);
        LoadSettings();
        FormClosing += delegate { SaveSettings(); };
    }

    private static ComboBox Options(params string[] values)
    {
        var box = new ComboBox
        {
            DropDownStyle = ComboBoxStyle.DropDownList, Dock = DockStyle.Fill,
            BackColor = Field, ForeColor = Ink, FlatStyle = FlatStyle.Flat
        };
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
        button.FlatAppearance.BorderColor = Color.FromArgb(84, 77, 72);
        button.Click += click;
        return button;
    }

    private static void AddRow(TableLayoutPanel layout, int row, string label, Control field, bool span)
    {
        layout.Controls.Add(new Label { Text = label, AutoSize = true, Margin = new Padding(3, 6, 3, 0) }, 0, row);
        layout.Controls.Add(field, 1, row);
        if (span) layout.SetColumnSpan(field, 2);
    }

    private void Browse(object sender, EventArgs args)
    {
        using (var dialog = new OpenFileDialog { Filter = "Disco PS2 (*.iso)|*.iso", CheckFileExists = true })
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
            if (values.Length != 7) return;
            disc.Text = values[0];
            var boxes = new[] { display, renderer, scale, frameRate, prompts };
            for (int index = 0; index < boxes.Length; index++)
            {
                int selection;
                if (Int32.TryParse(values[index + 1], out selection) && selection >= 0 && selection < boxes[index].Items.Count)
                    boxes[index].SelectedIndex = selection;
            }
            widescreen.Checked = values[6] != "False";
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
                widescreen.Checked.ToString() });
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
        catch (ArgumentException) { ShowError("Selecione um caminho de ISO válido."); return; }
        catch (NotSupportedException) { ShowError("Selecione um caminho de ISO válido."); return; }
        catch (PathTooLongException) { ShowError("O caminho da ISO é muito longo."); return; }

        if (!File.Exists(runner)) { ShowError("O executável do recomp não foi encontrado em build/native-jackass-pc."); return; }
        if (!File.Exists(iso)) { ShowError("Selecione a ISO europeia do jogo."); return; }
        if (!File.Exists(elf)) { ShowError("O executável SLES_546.63 precisa ser extraído da ISO."); return; }

        var start = new ProcessStartInfo(runner)
        {
            WorkingDirectory = root, UseShellExecute = false, CreateNoWindow = true,
            Arguments = Quote(elf) + " --disc " + Quote(iso) + " --game-dir " + Quote(Game) +
                " --memcard " + Quote(Path.Combine(Game, "jackass-pc.ps2")) +
                (frameRate.SelectedIndex == 2 ? " --ntsc" : " --pal") +
                (display.SelectedIndex == 1 ? " --fullscreen" : " --window") +
                (widescreen.Checked ? " --widescreen" : "")
        };
        var env = start.EnvironmentVariables;
        env["PS2APP_NO_UPDATE_CHECK"] = "1";
        env["PS2_SCALE"] = (scale.SelectedIndex + 1).ToString();
        env["PS2_SHARP_2D"] = "2";
        env["PS2_GPU_BACKEND"] = renderer.SelectedIndex == 1 ? "vulkan" : "dx12";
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

    private void Open(string path, string program)
    {
        try { Process.Start(program, Quote(path)); }
        catch (Win32Exception ex) { ShowError(ex.Message); }
    }

    private void ShowError(string message)
    {
        MessageBox.Show(this, message, Text, MessageBoxButtons.OK, MessageBoxIcon.Error);
    }

    private static string Quote(string path) { return "\"" + path + "\""; }

    private sealed class Banner : Control
    {
        private readonly Bitmap discordCode = LoadDiscordCode();

        internal Banner() { Dock = DockStyle.Fill; Margin = Padding.Empty; DoubleBuffered = true; }

        internal static Bitmap LoadDiscordCode()
        {
            using (Stream stream = typeof(Banner).Assembly.GetManifestResourceStream("discord-qr.png"))
            {
                if (stream == null) return null;
                using (var image = new Bitmap(stream)) return new Bitmap(image);
            }
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing && discordCode != null) discordCode.Dispose();
            base.Dispose(disposing);
        }

        protected override void OnPaint(PaintEventArgs args)
        {
            base.OnPaint(args);
            if (Width < 1 || Height < 1) return;
            var g = args.Graphics;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.ScaleTransform(Width / 194f, Height / 465f);
            using (var gradient = new LinearGradientBrush(new Rectangle(0, 0, 194, 465),
                       Color.FromArgb(64, 48, 32), Color.FromArgb(17, 18, 22), 90f))
            using (var line = new Pen(Color.FromArgb(135, Brass)))
            using (var ink = new SolidBrush(Ink))
            using (var brass = new SolidBrush(Brass))
            using (var title = new Font("Georgia", 26f, FontStyle.Bold, GraphicsUnit.Pixel))
            using (var subtitle = new Font("Segoe UI", 12f, FontStyle.Bold, GraphicsUnit.Pixel))
            {
                g.FillRectangle(gradient, 0, 0, 194, 465);
                g.DrawLine(line, 22, 29, 68, 29);
                g.DrawString("JACKASS", title, ink, 18, 47);
                g.DrawString("THE GAME", subtitle, brass, 22, 85);
                g.DrawLine(line, 22, 113, 171, 113);
                using (var stripe = new Pen(Color.FromArgb(28, Brass), 15))
                    for (int y = 158; y < 515; y += 42)
                        g.DrawLine(stripe, 0, y + 48, 194, y - 26);
                if (discordCode != null)
                {
                    g.FillRectangle(Brushes.White, 45, 277, 104, 104);
                    g.InterpolationMode = InterpolationMode.NearestNeighbor;
                    g.PixelOffsetMode = PixelOffsetMode.Half;
                    g.DrawImage(discordCode, 49, 281, 96, 96);
                    g.DrawString("DISCORD", subtitle, brass, 68, 388);
                }
                g.DrawString("NEO RECOMP", subtitle, brass, 22, 422);
                g.DrawLine(line, 22, 447, 171, 447);
            }
        }
    }
}
