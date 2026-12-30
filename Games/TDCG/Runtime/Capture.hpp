#pragma once
#define NOMINMAX
#include <windows.h>
#include <d3d9.h>
#include "Contact.hpp"

namespace skyline {
using Device=IDirect3DDevice9;
template<class T> struct Ref {
    T *p=nullptr;
    ~Ref(){ reset(); }
    void reset(){ if(p)p->Release(); p=nullptr; }
};
struct Draw {
    unsigned topology,n,first;
    int base;
    bool indexed;
    bool replay(Device *d)const{
        if(n<3 || (topology!=4 && topology!=5))return false;
        UINT count=topology==4?n/3:n-2;
        auto type=D3DPRIMITIVETYPE(topology);
        Ref<IDirect3DVertexBuffer9> vb;
        UINT off=0,stride=0;
        D3DVERTEXBUFFER_DESC desc{};
        if(FAILED(d->GetStreamSource(0,&vb.p,&off,&stride))||!vb.p||!stride||
           FAILED(vb.p->GetDesc(&desc))||off>=desc.Size)return false;
        int capacity=(desc.Size-off)/stride;
        if(indexed){
            if(base<0 || base>=capacity)return false;
            return SUCCEEDED(d->DrawIndexedPrimitive(type,base,0,capacity-base,first,count));
        }
        if(first>unsigned(capacity)||n>unsigned(capacity)-first)return false;
        return SUCCEEDED(d->DrawPrimitive(type,first,count));
    }
};

struct Frame {
    static constexpr int W=240,H=160;
    Ref<IDirect3DSurface9> color,depth;
    bool precise=false,cleared=false;
    int draws=0,code=0,contacts=0;
    float rows[16]{};
    Solver solver;
    D3DVIEWPORT9 viewport{};
    Point target{};
    bool tracked=false;
    float scale=1;
    void release(){
        color.reset();depth.reset();cleared=false;draws=code=contacts=0;solver={};target={};tracked=false;
    }
    bool allocate(Device *d){
        if(color.p && depth.p)return true;
        if(!color.p && FAILED(d->CreateRenderTarget(W,H*2,D3DFMT_A8R8G8B8,D3DMULTISAMPLE_NONE,0,FALSE,&color.p,nullptr)))return false;
        precise=SUCCEEDED(d->CreateDepthStencilSurface(W,H*2,D3DFMT_D32F_LOCKABLE,D3DMULTISAMPLE_NONE,0,FALSE,&depth.p,nullptr));
        return precise || SUCCEEDED(d->CreateDepthStencilSurface(W,H*2,D3DFMT_D16_LOCKABLE,D3DMULTISAMPLE_NONE,0,FALSE,&depth.p,nullptr));
    }
    // Draw only skinned surfaces, retaining the game's pose and vertex shader.
    // Two depths keep the far side of a torso when the camera faces the ring.
    void body(Device *d,Draw call){
        if(!allocate(d))return;
        Ref<IDirect3DSurface9> rt,ds;
        D3DVIEWPORT9 vp{};
        RECT rect{};
        if(FAILED(d->GetRenderTarget(0,&rt.p))||FAILED(d->GetDepthStencilSurface(&ds.p))||
           FAILED(d->GetViewport(&vp))||FAILED(d->GetScissorRect(&rect)))return;
        const D3DRENDERSTATETYPE states[]={D3DRS_ZENABLE,D3DRS_ZWRITEENABLE,D3DRS_ZFUNC,
            D3DRS_CULLMODE,D3DRS_COLORWRITEENABLE,D3DRS_STENCILENABLE,D3DRS_SCISSORTESTENABLE,
            D3DRS_DEPTHBIAS,D3DRS_SLOPESCALEDEPTHBIAS};
        DWORD prev[9],values[]={D3DZB_TRUE,TRUE,D3DCMP_LESSEQUAL,D3DCULL_NONE,0,FALSE,FALSE,0,0};
        for(int i=0;i<9;i++)if(FAILED(d->GetRenderState(states[i],prev+i)))return;
        if(FAILED(d->SetDepthStencilSurface(nullptr)))return;
        if(SUCCEEDED(d->SetRenderTarget(0,color.p)) && SUCCEEDED(d->SetDepthStencilSurface(depth.p))){
            for(int i=0;i<9;i++)d->SetRenderState(states[i],values[i]);
            bool ok=true;
            for(int half=0;half<2;half++){
                D3DVIEWPORT9 v{0,DWORD(half*H),W,H,0,1};
                if(FAILED(d->SetViewport(&v)) ||
                  (!cleared && FAILED(d->Clear(0,nullptr,D3DCLEAR_ZBUFFER,0,half?0.f:1.f,0)))){ok=false;break;}
                d->SetRenderState(D3DRS_ZFUNC,half?D3DCMP_GREATEREQUAL:D3DCMP_LESSEQUAL);
                if(!call.replay(d))ok=false;
            }
            if(ok){cleared=true;draws++;}
            for(int i=0;i<9;i++)d->SetRenderState(states[i],prev[i]);
        }
        d->SetDepthStencilSurface(nullptr);
        d->SetRenderTarget(0,rt.p);
        d->SetDepthStencilSurface(ds.p);
        d->SetViewport(&vp);
        d->SetScissorRect(&rect);
    }
    bool background(Device *d,Draw call,int map){
        if(FAILED(d->GetVertexShaderConstantF(0,rows,4)))return false;
        if(FAILED(d->GetViewport(&viewport)))return false;
        if(solver.scene!=map){target={};tracked=false;}
        code=map;
        if(solver.scene!=code)solver.begin(code);
        float old[128];
        if(FAILED(d->GetVertexShaderConstantF(200,old,32)))return false;
        float offsets[128];
        static_assert(sizeof(offsets)==sizeof(solver.motion));
        std::memcpy(offsets,solver.motion,sizeof(offsets));
        if(FAILED(d->SetVertexShaderConstantF(200,offsets,32)))return false;
        bool ok=call.replay(d);
        d->SetVertexShaderConstantF(200,old,32);
        return ok;
    }
    bool finish(float dt){
        solver.begin(code);
        Inverse inverse;
        D3DLOCKED_RECT data{};
        bool read=false;
        Point sum{};
        int samples=0;
        if(code && cleared && inverse.set(rows) && SUCCEEDED(depth.p->LockRect(&data,nullptr,D3DLOCK_READONLY))){
            for(int y=0;y<2*H;y++){
                const BYTE *line=static_cast<BYTE*>(data.pBits)+y*data.Pitch;
                for(int x=0;x<W;x++){
                    float z=precise?reinterpret_cast<const float*>(line)[x]:reinterpret_cast<const WORD*>(line)[x]/65535.f;
                    if(z<=0 || z>=1)continue;
                    Point p=inverse.point(2.f*x/W-1,1-2.f*(y%H)/H,z);
                    p={p.x/scale,p.y/scale,p.z/scale};
                    if(code!=6)solver.sample(p);
                    if(std::abs(p.x)<200 && std::abs(p.z)<100 && p.y>0 && p.y<28){
                        sum.x+=p.x;sum.z+=p.z;samples++;
                    }
                }
            }
            depth.p->UnlockRect();
            read=true;
        }
        if(samples){
            float k=1-std::exp(-10*std::clamp(dt,.001f,.1f));
            if(!tracked)k=1;
            target.x+=(sum.x/samples-target.x)*k;
            target.z+=(sum.z/samples-target.z)*k;
        }else target={};
        tracked=samples>0;
        contacts=solver.advance(dt);
        draws=code=0;cleared=false;
        return read;
    }
};
}
