namespace SkylineBoards;

// Only fixed stage descriptions and numeric metadata. No frame data or actor names.
internal sealed class FeedTrace(string path, Action<string> fallback)
{
    readonly Dictionary<string, (string Text, long Time)> last = new();
    public string Location => path;

    public void Write(string stage, string text, long interval = 15000)
    {
        lock (last)
        {
            long now = Environment.TickCount64;
            if (last.TryGetValue(stage, out var old) &&
                now - old.Time < (text == old.Text ? interval : 500)) return;
            last[stage] = (text, now);
            string line = $"{DateTime.UtcNow:O} [{stage}] {text}";
            try
            {
                var file = new FileInfo(path);
                file.Directory!.Create();
                if (file.Exists && file.Length >= 512 * 1024) file.MoveTo(path + ".previous", true);
                File.AppendAllText(path, line + Environment.NewLine);
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException)
            {
                fallback(line);
            }
        }
    }
}
