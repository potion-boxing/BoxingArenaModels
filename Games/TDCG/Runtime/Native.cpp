// Optional XP5 host. Internal replay draws always use the original device.
#define SKYLINE_NATIVE
#include "Plugin.cpp"
#include "NativeDevice.hpp"

namespace {
HMODULE systemD3D() {
    static auto module = []() -> HMODULE {
        wchar_t dir[MAX_PATH];
        UINT n = GetSystemDirectoryW(dir, MAX_PATH);
        if (!n || n >= MAX_PATH)
            return nullptr;
        return LoadLibraryW((std::wstring(dir) + L"\\d3d9.dll").c_str());
    }();
    return module;
}
template<class T> T resolve(const char *name) {
    auto module = systemD3D();
    return module ? reinterpret_cast<T>(GetProcAddress(module, name)) : nullptr;
}

constexpr const char *mode = "direct-state-depth5-feet-hold1";

void startLog() {
    SYSTEMTIME t{};
    GetLocalTime(&t);
    char line[128];
    std::snprintf(line, sizeof(line), "XP5 %04u-%02u-%02u %02u:%02u:%02u pid=%lu mode=%s",
                  t.wYear, t.wMonth, t.wDay, t.wHour, t.wMinute, t.wSecond, GetCurrentProcessId(), mode);
    info(line);
}

} // namespace

namespace xp5 {
namespace {
effect_runtime input;
HWND window;
bool reportedHelper, firstScene, firstDraw, firstPresent;
bool replaying;

void checkHelper() {
    if (!reportedHelper) {
        if (auto helper = GetModuleHandleW(L"d3dx9_32.dll")) {
            wchar_t path[MAX_PATH];
            DWORD n = GetModuleFileNameW(helper, path, MAX_PATH);
            bool local = n && n < MAX_PATH && !_wcsicmp(path, sibling(L"d3dx9_32.dll").c_str());
            info(local ? "D3DX9_32 loaded from game directory" : "D3DX9_32 loaded elsewhere");
            reportedHelper = true;
        }
    }
}
} // namespace

void created(HWND hwnd) {
    window = hwnd;
    input = {};
    reportedHelper = false;
    firstScene = firstDraw = firstPresent = true;
    info("Native DX9 device ready");
    checkHelper();
}

void lost() {
    if (owner)
        reset();
    window = nullptr;
}

void scene() {
    if (firstScene) {
        firstScene = false;
        checkHelper();
        info("First BeginScene");
    }
}

void present(skyline::Device *d, HWND target) {
    checkHelper();
    if (firstPresent)
        info("First Present entered");
    if (owner == d) {
        input.poll(target ? target : window, d);
        end(&input);
    }
}

void presented(HRESULT result) {
    if (firstPresent) {
        firstPresent = false;
        info(SUCCEEDED(result) ? "First Present OK" : "First Present failed");
    }
}

bool draw(skyline::Device *d, D3DPRIMITIVETYPE type, UINT count, UINT first, int base, bool indexed) {
    // Our own panel, rope and actor replay draws use this same device.
    if (replaying || !count || count > UINT_MAX / 3)
        return false;
    if (firstDraw) {
        firstDraw = false;
        checkHelper();
        info("First draw entered");
    }
    owner = d;
    replaying = true;
    bool replaced = process(d, {unsigned(type), type == D3DPT_TRIANGLELIST ? count * 3 : count + 2,
                                 first, base, indexed});
    replaying = false;
    return replaced;
}
} // namespace xp5

#define EXPORT extern "C"
EXPORT IDirect3D9 *WINAPI Direct3DCreate9(UINT version) {
    static auto create = resolve<decltype(&Direct3DCreate9)>("Direct3DCreate9");
    auto *api = create ? create(version) : nullptr;
    wchar_t path[32768];
    DWORD n = GetModuleFileNameW(nullptr, path, 32768);
    if (!api || !n || n >= 32768 || _wcsicmp(path, sibling(L"ObsDX9.exe").c_str()))
        return api;
    startLog();
    xp5::attach(api);
    return api;
}

// D3DX helpers can also import the performance marker API.
#define FORWARD(ret, name, signature, args) \
    EXPORT ret WINAPI name signature { \
        static auto fn = resolve<decltype(&name)>(#name); \
        return fn args; \
    }
FORWARD(int, D3DPERF_BeginEvent, (D3DCOLOR c, const WCHAR *s), (c, s))
FORWARD(int, D3DPERF_EndEvent, (), ())
FORWARD(DWORD, D3DPERF_GetStatus, (), ())
FORWARD(BOOL, D3DPERF_QueryRepeatFrame, (), ())
FORWARD(void, D3DPERF_SetMarker, (D3DCOLOR c, const WCHAR *s), (c, s))
FORWARD(void, D3DPERF_SetOptions, (DWORD flags), (flags))
FORWARD(void, D3DPERF_SetRegion, (D3DCOLOR c, const WCHAR *s), (c, s))
EXPORT HRESULT WINAPI Direct3DCreate9Ex(UINT version, IDirect3D9Ex **out) {
    static auto create = resolve<decltype(&Direct3DCreate9Ex)>("Direct3DCreate9Ex");
    return create ? create(version, out) : D3DERR_NOTAVAILABLE;
}
