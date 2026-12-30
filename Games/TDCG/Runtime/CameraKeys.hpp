#pragma once
#include "Replay.hpp"
#define DIRECTINPUT_VERSION 0x0800
#include <dinput.h>

namespace skyline {
struct PanKeys {
    int x = 0, y = 0;
    bool held = false;

    static PanKeys from(bool left, bool up, bool down, bool right) {
        return {int(right) - int(left), int(up) - int(down), left || up || down || right};
    }
    static PanKeys physical(const BYTE *keys) {
        auto down = [keys](int i) { return (keys[i] & 0x80) != 0; };
        if (!(down(DIK_LCONTROL) || down(DIK_RCONTROL)) ||
            !(down(DIK_LSHIFT) || down(DIK_RSHIFT)))
            return {};
        return from(down(DIK_NUMPAD4), down(DIK_NUMPAD8), down(DIK_NUMPAD5), down(DIK_NUMPAD6));
    }
};

// Shift can translate keypad digits into navigation keys. Poll physical keys
// only in the foreground game window, without changing XP5's input bindings.
struct CameraKeys {
    Ref<IDirectInput8A> input;
    Ref<IDirectInputDevice8A> keyboard;
    HWND window = nullptr;

    void reset() {
        if (keyboard.p)
            keyboard.p->Unacquire();
        keyboard.reset();
        input.reset();
        window = nullptr;
    }
    PanKeys poll(HWND hwnd) {
        if (!hwnd || GetForegroundWindow() != hwnd)
            return {};
        if (window != hwnd) {
            reset();
            window = hwnd;
            if (FAILED(DirectInput8Create(GetModuleHandle(nullptr), DIRECTINPUT_VERSION,
                                          IID_IDirectInput8A, (void **)&input.p, nullptr)) ||
                FAILED(input.p->CreateDevice(GUID_SysKeyboard, &keyboard.p, nullptr)) ||
                FAILED(keyboard.p->SetDataFormat(&c_dfDIKeyboard)) ||
                FAILED(keyboard.p->SetCooperativeLevel(hwnd, DISCL_FOREGROUND | DISCL_NONEXCLUSIVE)))
                keyboard.reset();
        }
        BYTE keys[256]{};
        if (!keyboard.p || (FAILED(keyboard.p->GetDeviceState(sizeof(keys), keys)) &&
                            (FAILED(keyboard.p->Acquire()) ||
                             FAILED(keyboard.p->GetDeviceState(sizeof(keys), keys)))))
            return {};
        return PanKeys::physical(keys);
    }
};
} // namespace skyline
