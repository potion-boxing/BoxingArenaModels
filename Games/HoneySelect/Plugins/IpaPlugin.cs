using IllusionPlugin;
using UnityEngine;

namespace Potion.Boxing
{
    public sealed class IpaPlugin : IEnhancedPlugin
    {
        public string Name { get { return "Skyline Boxing HS1"; } }
        public string Version { get { return StudioCore.Version; } }
        public string[] Filter { get { return new[] { "StudioNEO_64", "StudioNEO_32" }; } }

        static GameObject host;

        public void OnApplicationStart()
        {
            if (host) return;
            host = new GameObject(StudioCore.Id);
            Object.DontDestroyOnLoad(host);
            try
            {
                host.AddComponent<NeoStudio>();
                host.AddComponent<RopePlugin>();
                host.AddComponent<LightingPlugin>();
                host.AddComponent<BroadcastPlugin>();
                Debug.Log("[Skyline HS1] IPA ready " + Version);
            }
            catch
            {
                OnApplicationQuit();
                throw;
            }
        }

        public void OnApplicationQuit()
        {
            if (!host) return;
            host.SetActive(false);
            Object.Destroy(host);
            host = null;
        }

        // Unity dispatches frame and scene callbacks to the components.
        public void OnLevelWasLoaded(int level) { }
        public void OnLevelWasInitialized(int level) { }
        public void OnUpdate() { }
        public void OnFixedUpdate() { }
        public void OnLateUpdate() { }
    }
}
