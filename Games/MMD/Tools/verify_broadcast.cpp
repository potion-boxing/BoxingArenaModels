// Render the delivered effects with an independent D3D9 test host.
// A red moving quad is the subject. The main pass samples the monitor.
#include <d3dx9.h>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#define CHECK(expr) do { if(!(expr)){std::fprintf(stderr,"Failed: %s (line %d)\n",#expr,__LINE__);std::exit(1);} } while(0)
#define OK(expr) CHECK(SUCCEEDED(expr))
struct Vertex { float x,y,z,nx,ny,nz,u,v; };
static void draw(IDirect3DDevice9 *device,ID3DXEffect *fx,Vertex *v){
    UINT passes=0;
    OK(fx->Begin(&passes,0));
    CHECK(passes==1);
    OK(fx->BeginPass(0));
    OK(device->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP,2,v,sizeof(Vertex)));
    OK(fx->EndPass());
    OK(fx->End());
}
int main(int argc,char **){
    const bool contact=argc>1;
    HWND window=CreateWindowA("STATIC","Skyline monitor check",WS_POPUP,0,0,512,288,nullptr,nullptr,GetModuleHandle(nullptr),nullptr);
    CHECK(window);
    auto api=Direct3DCreate9(D3D_SDK_VERSION);
    CHECK(api);
    D3DPRESENT_PARAMETERS pp{};
    pp.Windowed=TRUE;pp.BackBufferWidth=512;pp.BackBufferHeight=288;
    pp.BackBufferFormat=D3DFMT_X8R8G8B8;pp.SwapEffect=D3DSWAPEFFECT_DISCARD;
    IDirect3DDevice9 *d=nullptr;
    OK(api->CreateDevice(0,D3DDEVTYPE_HAL,window,D3DCREATE_HARDWARE_VERTEXPROCESSING,&pp,&d));
    auto dll=LoadLibraryExA("d3dx9_43.dll",nullptr,LOAD_LIBRARY_SEARCH_SYSTEM32);
    CHECK(dll);
    auto create=reinterpret_cast<decltype(&D3DXCreateEffectFromFileA)>(GetProcAddress(dll,"D3DXCreateEffectFromFileA"));
    CHECK(create);
    ID3DXEffect *feed=nullptr,*panel=nullptr;
    OK(create(d,contact?"RopeContact_Default_Feed.fx":"SkylineFeed.fx",nullptr,nullptr,0,nullptr,&feed,nullptr));
    OK(create(d,"SkylineBroadcast.fx",nullptr,nullptr,0,nullptr,&panel,nullptr));
    OK(feed->SetTechnique("MainPlain"));
    OK(panel->SetTechnique("Panels"));
    IDirect3DSurface9 *mainRT=nullptr,*feedRT=nullptr,*read=nullptr;
    IDirect3DTexture9 *target=nullptr;
    OK(d->GetRenderTarget(0,&mainRT));
    OK(d->CreateTexture(1024,576,1,D3DUSAGE_RENDERTARGET,D3DFMT_A8R8G8B8,D3DPOOL_DEFAULT,&target,nullptr));
    OK(target->GetSurfaceLevel(0,&feedRT));
    OK(d->CreateOffscreenPlainSurface(512,288,D3DFMT_X8R8G8B8,D3DPOOL_SYSTEMMEM,&read,nullptr));
    OK(d->SetFVF(D3DFVF_XYZ|D3DFVF_NORMAL|D3DFVF_TEX1));
    OK(d->SetRenderState(D3DRS_CULLMODE,D3DCULL_NONE));
    OK(d->SetRenderState(D3DRS_ZENABLE,FALSE));
    D3DXMATRIX matrix; memset(&matrix,0,sizeof(matrix));
    matrix._11=matrix._22=matrix._33=matrix._44=1;
    OK(feed->SetMatrix("World",&matrix));
    float color[]={1,0,0,1}, aim[]={0,10,0};
    OK(feed->SetFloatArray("Ambient",color,3));
    OK(feed->SetFloatArray("Diffuse",color,4));
    OK(feed->SetFloatArray("Aim",aim,3));
    OK(panel->SetTexture("SkylineFeed",target));
    Vertex screen[]={{-1,1,.5f,0,0,-1,0,0},{1,1,.5f,0,0,-1,1,0},
                     {-1,-1,.5f,0,0,-1,0,1},{1,-1,.5f,0,0,-1,1,1}};
    auto frame=[&](float x,float camX,float mainPan){
        float eye[]={camX,28,-51};
        OK(feed->SetFloatArray("Eye",eye,3));
        Vertex quad[]={{x-2,14,10,0,0,-1,0,0},{x+2,14,10,0,0,-1,1,0},
                       {x-2,6,10,0,0,-1,0,1},{x+2,6,10,0,0,-1,1,1}};
        OK(d->SetTexture(0,nullptr));
        OK(d->BeginScene());
        OK(d->SetRenderTarget(0,feedRT));
        OK(d->Clear(0,nullptr,D3DCLEAR_TARGET,0xff000000,1,0));
        draw(d,feed,quad);
        OK(d->SetRenderTarget(0,mainRT));
        OK(d->Clear(0,nullptr,D3DCLEAR_TARGET,0xff000000,1,0));
        matrix._41=mainPan;
        OK(panel->SetMatrix("WVP",&matrix));
        draw(d,panel,screen);
        OK(d->EndScene());
        OK(d->GetRenderTargetData(mainRT,read));
        D3DLOCKED_RECT rect;
        OK(read->LockRect(&rect,nullptr,D3DLOCK_READONLY));
        int sum=0,count=0;
        for(int j=0;j<288;j++){
            auto row=reinterpret_cast<DWORD*>(static_cast<char*>(rect.pBits)+rect.Pitch*j);
            for(int i=0;i<512;i++) if((row[i]&0xffffff)>=0x800000){sum+=i;++count;}
        }
        OK(read->UnlockRect());
        CHECK(count>100);
        return float(sum)/count;
    };
    if(contact){
        float hip[]={31.2f,6,10}, neck[]={31.2f,15,10};
        float rest=frame(30.75f,0,0);
        OK(feed->SetFloatArray("Hip",hip,3));
        OK(feed->SetFloatArray("Neck",neck,3));
        float pushed=frame(30.75f,0,0);
        hip[0]=neck[0]=0;
        OK(feed->SetFloatArray("Hip",hip,3));
        OK(feed->SetFloatArray("Neck",neck,3));
        float release=frame(30.75f,0,0);
        std::printf("Rope x centroid rest %.1f contact %.1f release %.1f\n",rest,pushed,release);
        CHECK(pushed-rest>6 && std::abs(rest-release)<1);
    }
    float base=frame(0,0,0), moved=frame(9,0,0), camera=frame(0,40,0);
    float pan=frame(0,40,.25f), reset=frame(0,0,0);
    std::printf("Subject centroid (px) base %.1f, subject moved %.1f, camera moved %.1f, monitor panned %.1f, reset %.1f\n",base,moved,camera,pan,reset);
    CHECK(std::abs(base-256)<2 && moved-base>40 && camera-base>20);
    CHECK(std::abs(pan-camera-64)<1 && std::abs(reset-base)<1);
    feed->Release();panel->Release();read->Release();mainRT->Release();feedRT->Release();
    target->Release();d->Release();api->Release();DestroyWindow(window);
}