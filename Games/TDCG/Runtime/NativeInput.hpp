#pragma once
#include <array>
#include <string>

namespace {
std::wstring sibling(const wchar_t *file) {
    wchar_t path[32768];
    DWORD n = GetModuleFileNameW(nullptr, path, 32768);
    if (!n || n >= 32768)
        return {};
    std::wstring name(path, n);
    return name.substr(0, name.find_last_of(L'\\') + 1) + file;
}

void info(const char *msg) {
    static const auto path = sibling(L"SkylineContact.log");
    if (auto *f = _wfopen(path.c_str(), L"a")) {
        std::fprintf(f, "%lu %s\n", GetTickCount(), msg);
        std::fclose(f);
    }
}

struct effect_runtime {
    std::array<bool, 256> previous{}, down{};
    POINT cursor{};
    bool focused = false;

    void poll(HWND window, skyline::Device *d) {
        previous = down;
        down.fill(false);
        focused = window && GetAncestor(window, GA_ROOT) == GetForegroundWindow();
        if (!focused)
            return;
        RECT area{};
        D3DSURFACE_DESC desc{};
        skyline::Ref<IDirect3DSurface9> buffer;
        if (GetCursorPos(&cursor) && ScreenToClient(window, &cursor) &&
            GetClientRect(window, &area) && area.right && area.bottom &&
            SUCCEEDED(d->GetBackBuffer(0, 0, D3DBACKBUFFER_TYPE_MONO, &buffer.p)) &&
            SUCCEEDED(buffer.p->GetDesc(&desc))) {
            cursor.x = MulDiv(cursor.x, desc.Width, area.right);
            cursor.y = MulDiv(cursor.y, desc.Height, area.bottom);
        }
    }
    bool is_key_down(int key) {
#ifdef SKYLINE_TEST
        if (!focused) return down[key];
#endif
        down[key] = focused && (GetAsyncKeyState(key) & 0x8000);
        return down[key];
    }
    bool is_key_pressed(int key) { return is_key_down(key) && !previous[key]; }
    bool is_mouse_button_pressed(int) { return is_key_pressed(VK_LBUTTON); }
    bool is_mouse_button_down(int) { return is_key_down(VK_LBUTTON); }
    void get_mouse_cursor_position(uint32_t *x, uint32_t *y) {
        *x = cursor.x > 0 ? cursor.x : 0;
        *y = cursor.y > 0 ? cursor.y : 0;
    }

    // Studio stores only ASCII identifiers and numeric values.
    bool transfer(bool save, const char *section, const char *key, char *text, size_t length) {
        static const auto path = sibling(L"SkylineContact.ini");
        auto wide = [](const char *s) { return std::wstring(s, s + std::strlen(s)); };
        auto group = wide(section), name = wide(key);
        if (save)
            return WritePrivateProfileStringW(group.c_str(), name.c_str(), wide(text).c_str(),
                                              path.c_str()) != FALSE;
        std::wstring value(length + 1, L'\0');
        DWORD n = GetPrivateProfileStringW(group.c_str(), name.c_str(), L"", value.data(),
                                           DWORD(value.size()), path.c_str());
        if (!n || n >= length)
            return false;
        for (DWORD i = 0; i <= n; ++i)
            text[i] = char(value[i]);
        return true;
    }
};
}
