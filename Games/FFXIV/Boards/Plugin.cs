using System.Numerics;
using Dalamud.Bindings.ImGui;
using Dalamud.Game.Command;
using Dalamud.Interface.Textures;
using Dalamud.Interface.Textures.TextureWraps;
using Dalamud.Plugin;
using Dalamud.Plugin.Services;

namespace SkylineBoards;

[Serializable]
public sealed class Settings : Dalamud.Configuration.IPluginConfiguration
{
    public int Version { get; set; } = 1;
    public bool Automatic { get; set; } = true;
}

public sealed class Plugin : IDalamudPlugin
{
    readonly IDalamudPluginInterface api;
    readonly ICommandManager commands;
    readonly ITextureProvider textures;
    readonly IClientState client;
    readonly IChatGui chat;
    readonly List<Vector2[]> boards = new();
    readonly List<Vector2> corners = new();
    Task<IDalamudTextureWrap>? pending;
    IDalamudTextureWrap? image;
    Task<IDalamudTextureWrap>? converted;
    long nextFrame;
    string materialStatus = "Waiting for screen material";
    bool setup, start, live, manual, settingsOpen, failed;
    readonly Settings settings;
    readonly IFramework framework;
    readonly Arena.Project project;
    readonly Vector2[][] panels = Enumerable.Range(0, 8).Select(_ => new Vector2[4]).ToArray();
    Arena? arena;
    int visible;
    readonly Housing housing;
    readonly FeedTrace trace;
    long reportAt, draws, captures, conversions, copies, rejects, nextConversionLog;
    string operation = "idle";
    bool inPose;
    float scale = 1;
    bool housingFailed;

    public Plugin(IDalamudPluginInterface api, ICommandManager commands, ITextureProvider textures,
                  IClientState client, IChatGui chat, IFramework framework, IGameGui gui, IPluginLog log)
    {
        this.api = api;
        housing = new Housing(new SkylineLive.Actors(api));
        this.framework = framework;
        settings = api.GetPluginConfig() as Settings ?? new Settings();
        trace = new FeedTrace(Path.Combine(api.ConfigDirectory.FullName, "SkylineBoards.log"),
            line => log.Information("{Diagnostic}", line));
        trace.Write("load", $"version={typeof(Plugin).Assembly.GetName().Version} automatic={settings.Automatic}");
        project = (Vector3 v, out Vector2 p) => gui.WorldToScreen(v, out p, out _);
        api.UiBuilder.OpenConfigUi += OpenSettings;
        this.commands = commands;
        this.textures = textures;
        this.client = client;
        this.chat = chat;
        commands.AddHandler("/skyboard", new CommandInfo(Command) {
            HelpMessage = "log (show diagnostic path) | GPose: setup | live | still | hide | off | auto"
        });
        api.UiBuilder.DisableAutomaticUiHide = true;
        api.UiBuilder.DisableGposeUiHide = true;
        api.UiBuilder.DisableUserUiHide = true;
        framework.Update += Update;
        api.UiBuilder.Draw += Draw;
    }

    void OpenSettings() => settingsOpen = true;

    static readonly string[] CornerLabels = ["top left", "top right", "bottom right", "bottom left"];

    void DrawSettings()
    {
        if (!settingsOpen) return;
        if (ImGui.Begin("Skyline Boards", ref settingsOpen, ImGuiWindowFlags.AlwaysAutoResize))
        {
            ImGui.SliderFloat("Stage scale", ref scale, .1f, 20f, "%.2fx");
            scale = float.IsFinite(scale) ? Math.Clamp(scale, .1f, 20f) : 1;
            if (ImGui.Button("Reset scale")) scale = 1;
            ImGui.TextUnformatted(housingFailed ? "Re-enter GPose to retry" : housing.Status);
            bool enabled = settings.Automatic;
            if (ImGui.Checkbox("Automatic GPose broadcast", ref enabled))
            {
                settings.Automatic = enabled;
                Stop();
                api.SavePluginConfig(settings);
            }
            ImGui.TextUnformatted(failed ? "Capture failed. Toggle to retry." :
                manual ? (image == null && !setup ? "Paused until GPose exit" : "Manual session") : !settings.Automatic ? "Off" :
                !client.IsGPosing ? "Waiting for GPose" :
                !arena.HasValue ? housing.BoardStatus :
                image == null ? "Starting capture" : materialStatus);
            if (client.IsGPosing)
            {
                if (setup)
                    ImGui.TextUnformatted($"F8 at {CornerLabels[corners.Count]} ({corners.Count + 1}/4)");
                else if (boards.Count < 8 && ImGui.Button("Place live board"))
                {
                    Command("", "setup");
                    Release();
                    failed = false;
                    live = start = true;
                }
                if ((manual || failed) && ImGui.Button("Resume automatic placement"))
                {
                    Stop();
                    settings.Automatic = true;
                    api.SavePluginConfig(settings);
                }
            }
        }
        ImGui.End();
    }

    void Update(IFramework f)
    {
        bool posing = !f.IsFrameworkUnloading && client.IsGPosing;
        if (inPose != posing)
        {
            inPose = posing;
            trace.Write(inPose ? "enter" : "exit", $"GPose automatic={settings.Automatic} copies={copies}", 0);
            reportAt = 0;
        }
        if (!posing)
        {
            if (!f.IsFrameworkUnloading && housing.Active) housing.Stop();
            housingFailed = false;
            scale = 1;
            if (manual || arena.HasValue || failed || start || pending != null || image != null) Stop();
            return;
        }
        if (housingFailed) return;
        try
        {
            long now = Environment.TickCount64;
            housing.Update(scale, (float)f.UpdateDelta.TotalSeconds, now);
            trace.Write("target", housing.TargetStatus);
            if (now >= reportAt)
            {
                reportAt = now + 5000;
                trace.Write("progress", $"auto={settings.Automatic} manual={manual} failed={failed} arena={housing.ArenaPose.HasValue} visible={visible}/8 draws={draws} captures={captures} pending={pending?.Status} source={image?.Size} converted={conversions} converting={converted?.Status} copies={copies} rejects={rejects} status={materialStatus}", 0);
            }
            if (!settings.Automatic || manual || failed) return;
            arena = housing.ArenaPose;
            if (!arena.HasValue && !settingsOpen)
            {
                if (image != null || pending != null || start) Release();
                visible = 0;
                return;
            }
            if (image == null && pending == null) live = start = true;
        }
        catch (Exception e)
        {
            trace.Write("housing-error", $"{e.GetType().Name} hr=0x{e.HResult:X8} method={e.TargetSite?.Name}");
            if (!manual) Stop();
            housingFailed = true;
            housing.Stop();
            chat.Print("Housing detection stopped: " + e.Message);
        }
    }

    void Command(string _, string args)
    {
        string mode = args.Trim().ToLowerInvariant();
        if (mode == "log") { chat.Print("Skyline Boards log: " + trace.Location); return; }
        if (mode == "auto") { Stop(); return; }
        if (mode == "off") { Stop(); manual = client.IsGPosing; return; }
        if (!client.IsGPosing) { chat.Print("Enter GPose first."); return; }
        if (!manual && mode is "setup" or "live" or "still" or "hide")
        {
            Stop();
            manual = true;
        }
        switch (mode)
        {
            case "setup":
                if (boards.Count == 8) { chat.Print("Eight boards set. Reset with /skyboard off."); return; }
                corners.Clear();
                setup = true;
                chat.Print("Hover and tap F8 at top left, top right, bottom right, bottom left.");
                break;
            case "hide":
                Release();
                break;
            case "live":
            case "still":
                Release();
                failed = false;
                live = mode == "live";
                start = true;
                if (boards.Count == 0) chat.Print("Use /skyboard setup to place the image.");
                break;
            default:
                chat.Print("/skyboard setup | live | still | hide | off | auto");
                break;
        }
    }

    void Draw()
    {
        draws++;
        DrawSettings();
        if (manual || !client.IsGPosing || !arena.HasValue || image == null)
            housing.Screen.Restore();
        if (!start && !setup && pending == null && image == null && boards.Count == 0) return;
        if (!client.IsGPosing) { Stop(); return; }
        var vp = ImGui.GetMainViewport();
        if (vp.Size.X < 1 || vp.Size.Y < 1) { trace.Write("viewport", "Invalid size"); return; }
        if (setup && ImGui.IsKeyPressed(ImGuiKey.F8, false))
        {
            var point = (ImGui.GetMousePos() - vp.Pos) / vp.Size;
            if (point.X < 0 || point.Y < 0 || point.X > 1 || point.Y > 1) return;
            corners.Add(point);
            if (corners.Count == 4)
            {
                if (Layout.Valid(corners))
                {
                    boards.Add(corners.ToArray());
                    setup = false;
                    chat.Print(live ? $"Board {boards.Count} set." : $"Board {boards.Count} set. Use /skyboard live or still.");
                }
                else chat.Print("Invalid corners. Start again at top left.");
                corners.Clear();
            }
        }
        try
        {
            if (start)
            {
                trace.Write("viewport", $"request {vp.Size} live={live} beforeImGui=true");
                start = false;
                operation = "capture-request";
                pending = textures.CreateFromImGuiViewportAsync(new ImGuiViewportTextureArgs {
                    ViewportId = vp.ID, AutoUpdate = live, TakeBeforeImGuiRender = true,
                    Uv0 = Vector2.Zero, Uv1 = Vector2.One
                }, "Skyline Boards");
            }
            if (pending is { IsCompleted: true } task)
            {
                pending = null;
                operation = "capture-result";
                image = task.GetAwaiter().GetResult();
                captures++;
                trace.Write("capture", $"wrap ready {image.Size} live={live}");
            }
            if (image == null || image.Size.X <= 0 || image.Size.Y <= 0) return;
            operation = "projection-preview";
            visible = manual ? boards.Count : arena?.Visible(project, vp.Pos, vp.Size, panels) ?? 0;
            var uv = Layout.Crop(image.Size);
            if (settingsOpen)
            {
                if (ImGui.Begin("Skyline feed preview", ImGuiWindowFlags.AlwaysAutoResize))
                    ImGui.Image(image.Handle, new Vector2(320, 180), uv, Vector2.One - uv);
                ImGui.End();
            }
            if (!manual)
            {
                if (arena.HasValue) DisplayMaterial(uv);
                return;
            }
            if (visible == 0) return;
            var draw = ImGui.GetBackgroundDrawList();
            for (int i = 0; i < visible; i++)
            {
                var q = boards[i];
                draw.AddImageQuad(image.Handle, vp.Pos + q[0] * vp.Size, vp.Pos + q[1] * vp.Size,
                    vp.Pos + q[2] * vp.Size, vp.Pos + q[3] * vp.Size,
                    uv, new Vector2(1 - uv.X, uv.Y), Vector2.One - uv, new Vector2(uv.X, 1 - uv.Y));
            }
        }
        catch (Exception e)
        {
            trace.Write("capture-error", $"stage={operation} {e.GetType().Name} hr=0x{e.HResult:X8} method={e.TargetSite?.Name}");
            Release();
            failed = true;
            chat.Print("Board capture stopped: " + e.Message);
        }
    }

    void DisplayMaterial(Vector2 uv)
    {
        operation = "destination";
        if (!housing.Screen.Ready(out string reason))
        {
            materialStatus = reason;
            trace.Write("destination", reason);
            return;
        }
        trace.Write("destination", "D3D11 writable BGRA 768x432");
        if (converted is { IsCompleted: true } task)
        {
            converted = null;
            operation = "conversion-result";
            using var frame = task.GetAwaiter().GetResult();
            conversions++;
            operation = "gpu-submit";
            bool submitted = housing.Screen.Present((nint)frame.Handle.Handle, out var result);
            if (submitted) copies++; else rejects++;
            trace.Write("gpu", result);
            materialStatus = submitted ? $"Live material | In view: {visible} / 8" : result;
        }
        long now = Environment.TickCount64;
        if (converted != null || now < nextFrame) return;
        nextFrame = now + 42;
        if (nextConversionLog == 0) materialStatus = "Converting viewport";
        if (now >= nextConversionLog)
        {
            nextConversionLog = now + 15000;
            trace.Write("conversion", $"source={image!.Size} crop={uv} output=768x432 BGRA8");
        }
        operation = "conversion-request";
        converted = textures.CreateFromExistingTextureAsync(image!, new TextureModificationArgs {
            Uv0 = uv, Uv1 = Vector2.One - uv, MakeOpaque = true,
            NewWidth = ScreenTexture.Width, NewHeight = ScreenTexture.Height,
            DxgiFormat = (int)TerraFX.Interop.DirectX.DXGI_FORMAT.DXGI_FORMAT_B8G8R8A8_UNORM
        }, true, "Skyline screen material");
    }

    void Release()
    {
        nextConversionLog = 0;
        materialStatus = "Waiting for screen material";
        if (converted != null)
        {
            _ = converted.ContinueWith(t => {
                if (t.IsCompletedSuccessfully) t.Result.Dispose();
                else _ = t.Exception;
            }, TaskScheduler.Default);
            converted = null;
        }
        start = false;
        image?.Dispose();
        image = null;
        if (pending != null)
        {
            _ = pending.ContinueWith(t => {
                if (t.IsCompletedSuccessfully) t.Result.Dispose();
                else _ = t.Exception;
            }, TaskScheduler.Default);
            pending = null;
        }
    }

    void Stop()
    {
        Release();
        setup = manual = failed = false;
        arena = null;
        visible = 0;
        corners.Clear();
        boards.Clear();
    }

    public void Dispose()
    {
        trace.Write("unload", $"captures={captures} converted={conversions} copies={copies} rejects={rejects}");
        framework.Update -= Update;
        api.UiBuilder.OpenConfigUi -= OpenSettings;
        api.UiBuilder.Draw -= Draw;
        housing.Screen.Dispose();
        commands.RemoveHandler("/skyboard");
        if (!framework.IsFrameworkUnloading && housing.Active)
        {
            if (framework.IsInFrameworkUpdateThread) housing.Stop();
            else framework.RunOnFrameworkThread(housing.Stop).GetAwaiter().GetResult();
        }
        Stop();
    }
}
