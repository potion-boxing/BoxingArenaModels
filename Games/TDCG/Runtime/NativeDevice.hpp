#pragma once
#include <d3d9.h>

namespace xp5 {
void attach(IDirect3D9 *api);
void created(HWND window);
void lost();
void scene();
void present(IDirect3DDevice9 *device, HWND target);
void presented(HRESULT result);
bool draw(IDirect3DDevice9 *device, D3DPRIMITIVETYPE type, UINT count,
          UINT first, int base, bool indexed);
} // namespace xp5
