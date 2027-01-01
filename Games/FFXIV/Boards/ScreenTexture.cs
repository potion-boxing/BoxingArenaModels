using TerraFX.Interop.DirectX;
using TerraFX.Interop.Windows;
using static TerraFX.Interop.DirectX.DXGI_FORMAT;
using static TerraFX.Interop.DirectX.D3D11_USAGE;

namespace SkylineBoards;

// The game owns the material, SRV and texture. Keep COM references only;
// never replace game pointers. The immediate context is used on Draw.
internal unsafe sealed class ScreenTexture : IDisposable
{
    public const int Width = 768, Height = 432;
    readonly object gate = new();
    ID3D11Texture2D* observed;
    ID3D11Texture2D* active;
    ID3D11Texture2D* original;
    ID3D11DeviceContext* context;
    bool disposed;

    public void Observe(ID3D11Texture2D* next)
    {
        lock (gate)
        {
            if (disposed || next == observed) return;
            if (next != null) next->AddRef();
            if (observed != null) observed->Release();
            observed = next;
        }
    }

    static bool Compatible(ID3D11Texture2D* texture, bool destination)
    {
        D3D11_TEXTURE2D_DESC desc;
        texture->GetDesc(&desc);
        return desc.Width == Width && desc.Height == Height && desc.ArraySize == 1 &&
            desc.MipLevels == 1 && desc.SampleDesc.Count == 1 &&
            (!destination || desc.Usage == D3D11_USAGE_DEFAULT) &&
            desc.Format is DXGI_FORMAT_B8G8R8A8_UNORM or DXGI_FORMAT_B8G8R8A8_TYPELESS
                or DXGI_FORMAT_B8G8R8A8_UNORM_SRGB;
    }

    public bool Ready() => Ready(out _);

    public bool Ready(out string reason)
    {
        lock (gate)
        {
            if (observed != active) Restore();
            reason = "";
            if (observed == null) reason = "Screen texture not found";
            else if (!Compatible(observed, true))
            {
                D3D11_TEXTURE2D_DESC desc;
                observed->GetDesc(&desc);
                reason = $"Unsupported screen: {Describe(desc)}";
            }
            return reason.Length == 0;
        }
    }

    static string Describe(D3D11_TEXTURE2D_DESC d) =>
        $"{d.Width}x{d.Height} {d.Format} {d.Usage} mips={d.MipLevels} array={d.ArraySize} samples={d.SampleDesc.Count}";

    public bool Present(nint handle) => Present(handle, out _);

    public bool Present(nint handle, out string result)
    {
        lock (gate)
        {
            if (!Ready(out result)) return false;
            result = "Converted SRV handle is zero";
            if (handle == 0) return false;
            ID3D11ShaderResourceView* view = null;
            int hr = ((IUnknown*)handle)->QueryInterface(TerraFX.Interop.Windows.Windows.__uuidof<ID3D11ShaderResourceView>(),
                    (void**)&view);
            if (hr < 0) { result = $"SRV QueryInterface HRESULT=0x{hr:X8}"; return false; }
            ID3D11Resource* resource = null;
            view->GetResource(&resource);
            view->Release();
            result = "SRV resource missing";
            if (resource == null) return false;
            ID3D11Device* device = null;
            ID3D11Device* other = null;
            try
            {
                D3D11_RESOURCE_DIMENSION dimension;
                resource->GetType(&dimension);
                result = "Source not Texture2D";
                if (dimension != D3D11_RESOURCE_DIMENSION.D3D11_RESOURCE_DIMENSION_TEXTURE2D) return false;
                result = "Source equals destination";
                if (resource == (ID3D11Resource*)observed) return false;
                if (!Compatible((ID3D11Texture2D*)resource, false))
                {
                    D3D11_TEXTURE2D_DESC src;
                    ((ID3D11Texture2D*)resource)->GetDesc(&src);
                    result = "Source mismatch: " + Describe(src);
                    return false;
                }
                result = "D3D11 device missing or different";
                observed->GetDevice(&device);
                resource->GetDevice(&other);
                if (device == null || device != other) return false;
                if (active == null)
                {
                    D3D11_TEXTURE2D_DESC desc;
                    observed->GetDesc(&desc);
                    desc.BindFlags = desc.MiscFlags = desc.CPUAccessFlags = 0;
                    ID3D11Texture2D* backup = null;
                    hr = device->CreateTexture2D(&desc, null, &backup);
                    if (hr < 0) { result = $"Backup HRESULT=0x{hr:X8}"; return false; }
                    ID3D11DeviceContext* immediate;
                    device->GetImmediateContext(&immediate);
                    context = immediate;
                    original = backup;
                    active = observed;
                    active->AddRef();
                    context->CopyResource((ID3D11Resource*)original, (ID3D11Resource*)active);
                }
                context->CopyResource((ID3D11Resource*)active, resource);
                result = "CopyResource submitted";
                return true;
            }
            finally
            {
                if (device != null) device->Release();
                if (other != null) other->Release();
                resource->Release();
            }
        }
    }

    public void Restore()
    {
        lock (gate)
        {
            if (active == null) return;
            context->CopyResource((ID3D11Resource*)active, (ID3D11Resource*)original);
            context->Release();
            active->Release();
            original->Release();
            context = null;
            active = original = null;
        }
    }

    public void Dispose()
    {
        lock (gate)
        {
            Restore();
            Observe(null);
            disposed = true;
        }
    }
}
