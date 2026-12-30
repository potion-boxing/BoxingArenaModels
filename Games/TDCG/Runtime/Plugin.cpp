#include "Broadcast.hpp"
#include <reshade.hpp>
#include <cstdio>
#include <string_view>
#include <vector>
#include <unordered_map>

using namespace reshade;
using namespace reshade::api;
namespace {
skyline::Frame frame;
skyline::Broadcast feed;
bool broadcast=false;
skyline::Device *owner=nullptr;
bool busy=false,enabled=true;
unsigned primitive=0;
DWORD last=0;
int skinCount=0;
std::unordered_map<IDirect3DVertexShader9*,int> kinds;

int classify(IDirect3DVertexShader9 *vs){
    if(!vs)return 0;
    auto it=kinds.find(vs);
    if(it!=kinds.end())return it->second;
    UINT bytes=0;
    if(FAILED(vs->GetFunction(nullptr,&bytes))||!bytes||bytes>1048576)return 0;
    std::vector<char> data(bytes);
    if(FAILED(vs->GetFunction(data.data(),&bytes)))return 0;
    std::string_view code(data.data(),bytes);
    int kind=0;
    for(auto name:{"SkylineContactAS","SkylineContactAH","SkylineContactTS","SkylineContactTH"})
        if(code.find(name)!=code.npos)kind=(name[14]=='A'?2:4)+(name[15]=='H');
    if(!kind && (code.find("LocalBone")!=code.npos || code.find("BoneMatrices")!=code.npos))kind=1;
    if(kinds.size()>512)kinds.clear();
    kinds[vs]=kind;
    return kind;
}

bool skin(skyline::Device *d){
    skyline::Ref<IDirect3DVertexDeclaration9> decl;
    if(FAILED(d->GetVertexDeclaration(&decl.p)) || !decl.p)return false;
    D3DVERTEXELEMENT9 el[MAXD3DDECLLENGTH+1];
    UINT n=MAXD3DDECLLENGTH+1;
    if(FAILED(decl.p->GetDeclaration(el,&n)))return false;
    for(UINT i=0;i<n;i++)
        if(el[i].Usage==D3DDECLUSAGE_BLENDINDICES || el[i].Usage==D3DDECLUSAGE_BLENDWEIGHT)return true;
    return false;
}
void reset(){
    feed.clear();frame.release();owner=nullptr;primitive=0;kinds.clear();skinCount=0;last=0;
}
bool process(skyline::Device *d,skyline::Draw call){
    if((!enabled && !broadcast) || busy || call.n<3 || (call.topology!=4 && call.topology!=5))return false;
    skyline::Ref<IDirect3DVertexShader9> vs;
    if(FAILED(d->GetVertexShader(&vs.p))||!vs.p)return false;
    int type=classify(vs.p);
    if(type<2 && !frame.solver.scene && !frame.code && !feed.map)return false;
    if(type<2 && type!=1 && !skin(d))return false;
    busy=true;
    bool skip=false;
    if(broadcast){
        if(type==2 || type==3)feed.arena(d,call,type,frame.solver);
        else if(type<2)feed.actor(d,call);
    }
    if(enabled){
        if(type>=2)skip=frame.background(d,call,type);
        else {skinCount++;frame.body(d,call);}
    }
    busy=false;
    return skip;
}
void states(command_list *cmd,uint32_t count,const dynamic_state *keys,const uint32_t *values){
    if(busy || cmd->get_device()->get_api()!=device_api::d3d9)return;
    auto *d=reinterpret_cast<skyline::Device*>(cmd->get_device()->get_native());
    if(d!=owner){reset();owner=d;}
    for(uint32_t i=0;i<count;i++)if(keys[i]==dynamic_state::primitive_topology)primitive=values[i];
}
bool current(command_list *cmd){
    return owner && !busy && cmd->get_device()->get_native()==reinterpret_cast<uintptr_t>(owner);
}
bool draw(command_list *cmd,uint32_t n,uint32_t,uint32_t start,uint32_t){
    return current(cmd)&&process(owner,{primitive,n,start,0,false});
}
bool indexed(command_list *cmd,uint32_t n,uint32_t,uint32_t start,int32_t base,uint32_t){
    return current(cmd)&&process(owner,{primitive,n,start,base,true});
}
void end(effect_runtime *rt){
    if(!owner || rt->get_device()->get_native()!=reinterpret_cast<uintptr_t>(owner))return;
    DWORD now=GetTickCount();
    bool report=rt->is_key_down(VK_CONTROL)&&rt->is_key_pressed(VK_F10);
    if(report)enabled=!enabled;
    bool toggle=rt->is_key_down(VK_CONTROL)&&rt->is_key_pressed(VK_F11);
    if(toggle)broadcast=!broadcast;
    int count=frame.draws,map=frame.code;
    bool read=frame.finish(last?(now-last)*.001f:.016f);
    if(!last||report||toggle||((map || feed.map) && now/5000!=last/5000)){
        char msg[240];
        std::snprintf(msg,sizeof(msg),"Skyline Contact | enabled=%d map=%d skin=%d draws=%d depth=%d contacts=%d feed=%d actors=%d",
            int(enabled),map,skinCount,count,int(read),frame.contacts,int(broadcast),feed.actors);
        reshade::log::message(reshade::log::level::info,msg);
    }
    if(!enabled)frame.release();
    if(broadcast)feed.finish();else feed.clear();
    last=now;skinCount=0;
}
void lost(swapchain *chain,bool){
    if(chain->get_device()->get_native()==reinterpret_cast<uintptr_t>(owner))reset();
}
void gone(device *dev){
    if(dev->get_native()==reinterpret_cast<uintptr_t>(owner))reset();
}
void pipeline_gone(device *dev,pipeline object){
    if(dev->get_native()==reinterpret_cast<uintptr_t>(owner))kinds.erase(reinterpret_cast<IDirect3DVertexShader9*>(object.handle));
}
}
#ifndef SKYLINE_TEST
#define BIND(action) \
 action<addon_event::bind_pipeline_states>(states); \
 action<addon_event::draw>(draw); \
 action<addon_event::draw_indexed>(indexed); \
 action<addon_event::reshade_present>(end); \
 action<addon_event::destroy_pipeline>(pipeline_gone); \
 action<addon_event::destroy_swapchain>(lost); \
 action<addon_event::destroy_device>(gone)
extern "C" __declspec(dllexport) bool AddonInit(HMODULE mod, HMODULE host){
    if(!reshade::register_addon(mod,host))return false;
    BIND(register_event);
    return true;
}
extern "C" __declspec(dllexport) void AddonUninit(HMODULE mod, HMODULE host){
    BIND(unregister_event);
    reset();
    reshade::unregister_addon(mod,host);
}
#endif
