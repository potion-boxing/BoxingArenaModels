using Dalamud.Game.Command;
using Dalamud.Plugin;
using Dalamud.Plugin.Services;

namespace SkylineLive;

public sealed class Plugin : IDalamudPlugin
{
    readonly IFramework framework;
    readonly ICommandManager commands;
    readonly IClientState client;
    readonly IChatGui chat;
    readonly IPluginLog log;
    readonly LiveSession session;
    public Plugin(IDalamudPluginInterface api, IFramework framework, ICommandManager commands,
                  IClientState client, IChatGui chat, IPluginLog log)
    {
        session = new LiveSession(new PropScene(), new Actors(api)); this.framework = framework; this.commands = commands;
        this.client = client; this.chat = chat; this.log = log;
        commands.AddHandler("/skyrope", new CommandInfo(Command) { HelpMessage = "GPose: [probe] main | west | east | status | off" });
        framework.Update += Update;
    }

    void Command(string command, string args)
    {
        var key = args.Trim().ToLowerInvariant();
        if (key == "status")
        {
            chat.Print(session.Status);
            return;
        }
        if (key == "off") { session.Stop(); return; }
        bool inspect = key.StartsWith("probe ", StringComparison.Ordinal);
        if (inspect) key = key[6..].Trim();
        if (!client.IsGPosing || key is not ("main" or "west" or "east"))
        {
            chat.Print("In GPose spawn the Live prop, then /skyrope main, west or east.");
            return;
        }
        session.Begin(key, inspect, Environment.TickCount64);
    }


    void Update(IFramework f)
    {
        if (!session.Active || framework.IsFrameworkUnloading) return;
        try
        {
            if (!client.IsGPosing) { session.Stop(); return; }
            var message = session.Tick(Environment.TickCount64, (float)f.UpdateDelta.TotalSeconds);
            if (message != null) chat.Print(message);
        }
        catch (Exception e)
        {
            log.Error(e, "Skyline Live stopped");
            session.Stop();
            chat.Print("Skyline stopped: " + e.Message);
        }
    }

    public void Dispose()
    {
        framework.Update -= Update;
        commands.RemoveHandler("/skyrope");
        if (framework.IsFrameworkUnloading || !session.Active) return;
        if (framework.IsInFrameworkUpdateThread) session.Stop();
        else framework.RunOnFrameworkThread(session.Stop).GetAwaiter().GetResult();
    }
}
