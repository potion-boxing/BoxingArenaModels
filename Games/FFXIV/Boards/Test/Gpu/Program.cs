using System.Runtime.InteropServices;
using System.Text;
using SkylineBoards;
using TerraFX.Interop.DirectX;
using static TerraFX.Interop.DirectX.DXGI_FORMAT;
using static TerraFX.Interop.DirectX.D3D11_USAGE;

unsafe class Program
{
    [DllImport("d3d11.dll")]
    static extern int D3D11CreateDevice(nint adapter, int driver, nint software, uint flags,
        nint levels, uint count, uint sdk, ID3D11Device** device, nint level, ID3D11DeviceContext** context);
    [DllImport("d3dcompiler_47.dll")]
    static extern int D3DCompile(byte[] code, nuint length, nint file, nint defines, nint include,
        string entry, string profile, uint flags, uint extra, ID3DBlob** result, nint errors);
    static ID3D11Device* device;
    static ID3D11DeviceContext* ctx;
    static void Check(bool ok)
    {
        if (!ok) throw new Exception("D3D11 screen test failed");
    }
    static ID3DBlob* Compile(string code, string profile)
    {
        ID3DBlob* blob;
        Marshal.ThrowExceptionForHR(D3DCompile(Encoding.ASCII.GetBytes(code), (nuint)code.Length,
            0, 0, 0, "main", profile, 0, 0, &blob, 0));
        return blob;
    }
    static ID3D11Texture2D* Texture(uint bind, DXGI_FORMAT fmt = DXGI_FORMAT_B8G8R8A8_UNORM,
        uint width = 768)
    {
        D3D11_TEXTURE2D_DESC d = new() { Width = width, Height = 432, ArraySize = 1, MipLevels = 1,
            SampleDesc = new() { Count = 1 }, Format = fmt, BindFlags = bind,
            Usage = bind == 0 ? D3D11_USAGE_STAGING : D3D11_USAGE_DEFAULT,
            CPUAccessFlags = bind == 0 ? 0x20000u : 0 };
        ID3D11Texture2D* t;
        Marshal.ThrowExceptionForHR(device->CreateTexture2D(&d, null, &t));
        return t;
    }
    static void Fill(ID3D11Texture2D* t, uint rgb)
    {
        var data = new uint[768 * 432];
        Array.Fill(data, rgb);
        fixed (uint* ptr = data)
            ctx->UpdateSubresource((ID3D11Resource*)t, 0, null, ptr, 768*4, 0);
    }
    static void Verify(ID3D11Texture2D* t, uint left, uint right)
    {
        var read = Texture(0);
        ctx->CopyResource((ID3D11Resource*)read, (ID3D11Resource*)t);
        D3D11_MAPPED_SUBRESOURCE data;
        Marshal.ThrowExceptionForHR(ctx->Map((ID3D11Resource*)read, 0, D3D11_MAP.D3D11_MAP_READ, 0, &data));
        for (int y = 0; y < 432; y++)
        {
            var row = (uint*)((byte*)data.pData + data.RowPitch*y);
            for (int x = 0; x < 768; x++) Check(row[x] == (x < 384 ? left : right));
        }
        ctx->Unmap((ID3D11Resource*)read, 0);
        read->Release();
    }
    static void Main()
    {
        string path = Path.GetTempFileName();
        try
        {
            var trace = new FeedTrace(path, _ => throw new Exception("Unexpected fallback"));
            for (int i = 0; i < 500; i++) trace.Write("target", "waiting");
            trace.Write("gpu", "submitted");
            Check(File.ReadAllLines(path).Length == 2);
            File.WriteAllText(path, new string('x', 512 * 1024));
            trace.Write("progress", "rotated");
            Check(File.Exists(path + ".previous") && File.ReadAllText(path).Contains("rotated"));
            Console.WriteLine("PASS diagnostic throttling and rotation");
        }
        finally { File.Delete(path); File.Delete(path + ".previous"); }
        ID3D11Device* d;
        ID3D11DeviceContext* c;
        Marshal.ThrowExceptionForHR(D3D11CreateDevice(0, 5, 0, 0, 0, 0, 7, &d, 0, &c));
        device = d;
        ctx = c;
        var screen = Texture(8);
        var feed = Texture(8);
        var output = Texture(32);
        var z = Texture(64, DXGI_FORMAT_D24_UNORM_S8_UINT);
        ID3D11ShaderResourceView* src, panel;
        ID3D11RenderTargetView* rt;
        ID3D11DepthStencilView* depth;
        Check(d->CreateShaderResourceView((ID3D11Resource*)feed, null, &src) >= 0);
        Check(d->CreateShaderResourceView((ID3D11Resource*)screen, null, &panel) >= 0);
        Check(d->CreateRenderTargetView((ID3D11Resource*)output, null, &rt) >= 0);
        Check(d->CreateDepthStencilView((ID3D11Resource*)z, null, &depth) >= 0);
        const uint blue = 0xff0000ff, green = 0xff00ff00, red = 0xffff0000;
        Fill(screen, blue);
        Fill(feed, green);
        using var writer = new ScreenTexture();
        var wrong = Texture(8, width: 640);
        writer.Observe(wrong);
        Check(!writer.Ready(out var mismatch) && mismatch.Contains("640x432") && !writer.Present((nint)src));
        D3D11_TEXTURE2D_DESC desc;
        screen->GetDesc(&desc);
        desc.Usage = D3D11_USAGE_IMMUTABLE;
        ID3D11Texture2D* immutable;
        fixed (uint* pixels = new uint[768 * 432])
        {
            D3D11_SUBRESOURCE_DATA data = new() { pSysMem = pixels, SysMemPitch = 768 * 4 };
            Check(d->CreateTexture2D(&desc, &data, &immutable) >= 0);
        }
        writer.Observe(immutable);
        Check(!writer.Ready(out var reason) && reason.Contains("IMMUTABLE") && !writer.Present((nint)src));
        immutable->Release();
        writer.Observe(screen);
        Check(!writer.Present((nint)feed, out var error) && error.Contains("HRESULT"));
        Check(!writer.Present((nint)panel, out error) && error.Contains("equals"));
        Check(writer.Ready() && writer.Present((nint)src, out error) && error.Contains("submitted"));
        Verify(screen, green, green);
        c->OMSetRenderTargets(1, &rt, depth);
        c->ClearDepthStencilView(depth, 1, 1, 0);
        D3D11_VIEWPORT vp = new() { Width = 768, Height = 432, MaxDepth = 1 };
        c->RSSetViewports(1, &vp);
        c->IASetPrimitiveTopology(D3D_PRIMITIVE_TOPOLOGY.D3D_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
        c->PSSetShaderResources(0, 1, &panel);
        // Opaque red foreground on the left, then an entire textured screen behind it.
        foreach (bool near in new[] { true, false })
        {
            var v = Compile("float4 main(uint i:SV_VertexID):SV_Position{return float4(" +
                "i==1?3:-1,i==2?-3:1," + (near ? "0.2" : "0.8") + ",1);}", "vs_5_0");
            var p = Compile("Texture2D t:register(t0);float4 main(float4 p:SV_Position):SV_Target{" +
                (near ? "clip(384-p.x);return float4(1,0,0,1);" : "return t.Load(int3(p.xy,0));") + "}", "ps_5_0");
            ID3D11VertexShader* vs;
            ID3D11PixelShader* ps;
            Check(d->CreateVertexShader(v->GetBufferPointer(), v->GetBufferSize(), null, &vs) >= 0);
            Check(d->CreatePixelShader(p->GetBufferPointer(), p->GetBufferSize(), null, &ps) >= 0);
            c->VSSetShader(vs, null, 0);
            c->PSSetShader(ps, null, 0);
            c->Draw(3, 0);
            vs->Release(); ps->Release(); v->Release(); p->Release();
        }
        c->ClearState();
        Verify(output, red, green);
        Fill(feed, red);
        Check(writer.Present((nint)src));
        Verify(screen, red, red);
        writer.Observe(null);
        Check(!writer.Ready());
        Verify(screen, blue, blue);
        writer.Observe(screen);
        Check(writer.Present((nint)src));
        writer.Dispose();
        Verify(screen, blue, blue);
        Console.WriteLine("PASS WARP D24S8: 165888 foreground and 165888 live pixels, refresh, loss, dispose, restore");
        wrong->Release(); rt->Release(); depth->Release(); panel->Release(); src->Release();
        output->Release(); z->Release(); feed->Release(); screen->Release();
        c->Release(); d->Release();
    }
}
