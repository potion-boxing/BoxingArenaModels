using System.Numerics;
using Dalamud.Bindings.ImGui;
using Dalamud.Game.Command;
using Dalamud.Interface.Textures;
using Dalamud.Interface.Textures.TextureWraps;
using Dalamud.Plugin;
using Dalamud.Plugin.Services;

namespace SkylineBoards;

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
    bool setup, start, live;

    public Plugin(IDalamudPluginInterface api, ICommandManager commands, ITextureProvider textures,
                  IClientState client, IChatGui chat)
    {
        this.api = api;
        this.commands = commands;
        this.textures = textures;
        this.client = client;
        this.chat = chat;
        commands.AddHandler("/skyboard", new CommandInfo(Command) {
            HelpMessage = "GPose only. setup | live | still | hide | off"
        });
        api.UiBuilder.DisableGposeUiHide = true;
        api.UiBuilder.DisableUserUiHide = true;
        api.UiBuilder.Draw += Draw;
    }

    void Command(string _, string args)
    {
        string mode = args.Trim().ToLowerInvariant();
        if (mode == "off") { Stop(); return; }
        if (!client.IsGPosing) { chat.Print("Enter GPose first."); return; }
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
                live = mode == "live";
                start = true;
                if (boards.Count == 0) chat.Print("Use /skyboard setup to place the image.");
                break;
            default:
                chat.Print("/skyboard setup | live | still | hide | off");
                break;
        }
    }

    void Draw()
    {
        if (!start && !setup && pending == null && image == null && boards.Count == 0) return;
        if (!client.IsGPosing) { Stop(); return; }
        var vp = ImGui.GetMainViewport();
        if (vp.Size.X < 1 || vp.Size.Y < 1) return;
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
                    chat.Print($"Board {boards.Count} set. Use /skyboard live or still.");
                }
                else chat.Print("Invalid corners. Start again at top left.");
                corners.Clear();
            }
        }
        try
        {
            if (start)
            {
                start = false;
                pending = textures.CreateFromImGuiViewportAsync(new ImGuiViewportTextureArgs {
                    ViewportId = vp.ID, AutoUpdate = live, TakeBeforeImGuiRender = true,
                    Uv0 = Vector2.Zero, Uv1 = Vector2.One
                }, "Skyline Boards");
            }
            if (pending is { IsCompleted: true } task)
            {
                pending = null;
                image = task.GetAwaiter().GetResult();
            }
            if (image == null || boards.Count == 0) return;
            var uv = Layout.Crop(image.Size);
            var draw = ImGui.GetBackgroundDrawList();
            foreach (var q in boards)
                draw.AddImageQuad(image.Handle, vp.Pos + q[0] * vp.Size, vp.Pos + q[1] * vp.Size,
                    vp.Pos + q[2] * vp.Size, vp.Pos + q[3] * vp.Size,
                    uv, new Vector2(1 - uv.X, uv.Y), Vector2.One - uv, new Vector2(uv.X, 1 - uv.Y));
        }
        catch (Exception e)
        {
            Release();
            chat.Print("Board capture stopped: " + e.Message);
        }
    }

    void Release()
    {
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
        setup = false;
        corners.Clear();
        boards.Clear();
    }

    public void Dispose()
    {
        api.UiBuilder.Draw -= Draw;
        commands.RemoveHandler("/skyboard");
        Stop();
    }
}
