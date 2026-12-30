#pragma once
#include <d3d9.h>
#include <memory>
#include <new>

namespace skyline {
// Keep the surface locked only while extracting occupied pixels. Preserve near/far
// scan order because it breaks ties between equally strong rope contacts.
template <int Width, int Height> class DepthSamples {
    struct Pixel {
        WORD x, y;
        float z;
    };
    static_assert(Width > 0 && Height > 0 && Width <= 65535 && Height <= 65535);
    std::unique_ptr<Pixel[]> storage;
    size_t count = 0;

    static float normalized(float z) { return z; }
    static float normalized(WORD z) { return z / 65535.f; }

    template <class T> bool collect(const D3DLOCKED_RECT &data) {
        if (!data.pBits || data.Pitch < int(Width * sizeof(T)) || data.Pitch % alignof(T))
            return false;
        for (int row = 0; row < 2 * Height; ++row) {
            const BYTE *start = static_cast<const BYTE *>(data.pBits) + size_t(row) * data.Pitch;
            const T *line = reinterpret_cast<const T *>(start);
            for (int x = 0; x < Width; ++x) {
                const float z = normalized(line[x]);
                if (z > 0 && z < 1)
                    storage[count++] = {WORD(x), WORD(row % Height), z};
            }
        }
        return true;
    }

  public:
    // Allocate once per device, outside the lock. No per-frame allocations.
    template <class Surface> bool read(Surface *depth, bool precise) {
        count = 0;
        if (!depth)
            return false;
        if (!storage)
            storage.reset(new (std::nothrow) Pixel[size_t(2) * Width * Height]);
        D3DLOCKED_RECT data{};
        if (!storage || FAILED(depth->LockRect(&data, nullptr, D3DLOCK_READONLY)))
            return false;
        const bool ok = precise ? collect<float>(data) : collect<WORD>(data);
        if (FAILED(depth->UnlockRect()) || !ok) {
            count = 0;
            return false;
        }
        return true;
    }
    const Pixel *begin() const { return storage.get(); }
    const Pixel *end() const { return count ? storage.get() + count : storage.get(); }
};
} // namespace skyline
