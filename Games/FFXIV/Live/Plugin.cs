using System.Numerics;
using System.Runtime.InteropServices;
using Dalamud.Game.Command;
using Dalamud.Game.ClientState.Objects.Types;
using Dalamud.Plugin;
using Dalamud.Plugin.Services;
using FFXIVClientStructs.FFXIV.Client.Graphics.Scene;
using SceneObject = FFXIVClientStructs.FFXIV.Client.Graphics.Scene.Object;

namespace SkylineLive;

public sealed unsafe class Plugin : IDalamudPlugin
{
    readonly IFramework framework;
    readonly ICommandManager commands;
    readonly IClientState client;
    readonly IChatGui chat;
    readonly IDalamudPluginInterface api;
    readonly IPluginLog log;
    readonly HashSet<nint> children = [];
    readonly List<Body> samples = [];
    readonly nint[] pieces = new nint[Ring.Count];
    Ring ring = new();
    string mode="";
    bool probe;
    nint stage;
    int created, actors;
    long deadline;

    public Plugin(IDalamudPluginInterface api,IFramework framework,ICommandManager commands,
                  IClientState client,IChatGui chat,IPluginLog log)
    {
        this.api=api; this.framework=framework; this.commands=commands;
        this.client=client; this.chat=chat; this.log=log;
        commands.AddHandler("/skyrope",new CommandInfo(Command){HelpMessage="GPose: [probe] main | west | east | status | off"});
        framework.Update+=Update;
    }

    void Command(string command,string args)
    {
        var key=args.Trim().ToLowerInvariant();
        if(key=="status")
        {
            chat.Print($"Skyline {mode} | pieces {created}/{Ring.Count}, actors {actors}, contacts {ring.Touching}");
            return;
        }
        if(key=="off") { Stop(); return; }
        bool inspect=key.StartsWith("probe ",StringComparison.Ordinal);
        if(inspect) key=key[6..].Trim();
        if(!client.IsGPosing || key is not ("main" or "west" or "east"))
        {
            chat.Print("In GPose spawn the Live prop, then /skyrope main, west or east.");
            return;
        }
        Stop();
        mode=key;
        probe=inspect;
        deadline=Environment.TickCount64+15000;
    }

    static bool IsProp(SceneObject* o,ushort id)
    {
        if(o->GetObjectType()!=ObjectType.CharacterBase) return false;
        var w=(Weapon*)o;
        return w->GetModelType()==CharacterBase.ModelType.Weapon && w->ModelSetId==9001 && w->SecondaryId==id;
    }

    static string? Material(Weapon* w)
    {
        if(w->SlotCount<1 || w->Models==null || w->Models[0]==null) return null;
        var model=w->Models[0];
        if(model->MaterialCount<1 || model->ModelResourceHandle==null || model->ModelResourceHandle->ModelData==null) return null;
        return model->ModelResourceHandle->GetMaterialFileNameBySlot(0).ToString();
    }

    Weapon* Find(World* world)
    {
        children.Clear();
        ushort body=(ushort)(mode=="main"?269:268);
        Weapon* result=null;
        foreach(var child in world->ChildObjects)
        {
            children.Add((nint)child);
            if(!IsProp(child,body) || (stage!=0 && stage!=(nint)child)) continue;
            var candidate=(Weapon*)child;
            if(candidate->GetTransparency()>0) continue;
            if(Material(candidate)?.EndsWith($"mt_w9001b{body:D4}_live_{mode}.mtrl",StringComparison.OrdinalIgnoreCase)!=true)
                continue;
            if(result!=null) throw new InvalidOperationException("Use one Live stage at a time.");
            result=candidate;
        }
        return result;
    }

    static void Place(Weapon* piece,Rod rod,Vector3 origin,Quaternion rotation,Vector3 scale)
    {
        var t=rod.Transform(origin,rotation,scale);
        piece->Position=t.Position;
        piece->Rotation=t.Rotation;
        piece->Scale=t.Scale;
        piece->IsTransformChanged=true;
        piece->NotifyTransformChanged();
        piece->UpdateTransforms(false);
    }

    void Update(IFramework f)
    {
        if(mode=="" || framework.IsFrameworkUnloading) return;
        try
        {
            if(!client.IsGPosing) {Stop();return;}
            var world=World.Instance();
            if(world==null) {Stop();return;}
            var w=Find(world);
            if(w==null)
            {
                if(stage!=0 || Environment.TickCount64>deadline)
                    throw new InvalidOperationException("Live stage missing or hidden. Check PMP and Brio prop.");
                return;
            }
            stage=(nint)w;
            Vector3 size=w->Scale,origin=w->Position;
            Quaternion rotation=w->Rotation;
            if(!(size.Y is >=.05f and <=20 && Math.Abs(size.X-size.Y)<.001f && Math.Abs(size.Z-size.Y)<.001f &&
                 float.IsFinite(origin.LengthSquared()) && Math.Abs(rotation.LengthSquared()-1)<.01f))
                throw new InvalidOperationException("Use uniform scale 0.05 to 20.");
            if(mode=="east") origin+=Vector3.Transform(new Vector3(11.3f*size.X,0,0),rotation);
            var list=api.GetIpcSubscriber<IGameObject[]>("Brio.GetAllActors.V3").InvokeFunc();
            samples.Clear();
            actors=0;
            if(list!=null)
                foreach(var actor in list)
                    if(actor!=null && Actors.Collect(actor,origin,Quaternion.Inverse(rotation),size,samples)) actors++;
            ring.Step(CollectionsMarshal.AsSpan(samples),(float)f.UpdateDelta.TotalSeconds);
            if(probe)
            {
                chat.Print($"Skyline {mode} verified | human rigs {actors}, samples {samples.Count}, touching {ring.Touching}. No segments spawned.");
                Stop();
                return;
            }
            for(int i=0;i<created;i++)
            {
                var p=(Weapon*)pieces[i];
                if(!children.Contains(pieces[i]) || !IsProp((SceneObject*)p,ring.Rods[i].Id))
                    throw new InvalidOperationException("Segment lost.");
                if(created==Ring.Count && i==(int)((ulong)Environment.TickCount64/31%Ring.Count))
                {
                    var material=Material(p);
                    if(material!=null && !material.EndsWith("_skyrod.mtrl",StringComparison.OrdinalIgnoreCase))
                        throw new InvalidOperationException("Segment material changed. Check Penumbra.");
                }
                Place(p,ring.Rods[i],origin,rotation,size);
            }
            // Load one copy of each colour before allocating the rest of the set.
            if(created>=12 && created<Ring.Count)
            {
                foreach(int i in new[]{0,3,9})
                {
                    var name=Material((Weapon*)pieces[i]);
                    if(name==null && Environment.TickCount64<deadline) return;
                    if(name?.EndsWith("_skyrod.mtrl",StringComparison.OrdinalIgnoreCase)!=true)
                        throw new InvalidOperationException("Live segment material not loaded.");
                }
            }
            int until=Math.Min(created+3,Ring.Count);
            while(created<until)
            {
                var rod=ring.Rods[created];
                var info=new WeaponCreateInfo();
                info.WeaponModelId.Id=9001;
                info.WeaponModelId.Type=rod.Id;
                info.WeaponModelId.Variant=1;
                var piece=Weapon.Create(&info);
                if(piece==null) throw new InvalidOperationException("Could not create segment.");
                pieces[created++]=(nint)piece;
                Place(piece,rod,origin,rotation,size);
                world->AddChild((SceneObject*)piece);
                piece->OnAddedToWorld();
                if(created==Ring.Count) chat.Print("Skyline ropes ready. /skyrope status or /skyrope off");
            }
        }
        catch(Exception e)
        {
            log.Error(e,"Skyline Live stopped");
            Stop();
            chat.Print("Skyline stopped: "+e.Message);
        }
    }

    void Stop()
    {
        mode="";
        stage=0;
        actors=0;
        if(created==0) {ring=new();return;}
        var world=World.Instance();
        children.Clear();
        if(world!=null)
            foreach(var child in world->ChildObjects) children.Add((nint)child);
        while(created>0)
        {
            int i=--created;
            var p=(Weapon*)pieces[i];
            if(!children.Remove(pieces[i]) || !IsProp((SceneObject*)p,ring.Rods[i].Id)) continue;
            p->CleanupRender();
            p->Dtor(1);
        }
        ring=new();
    }

    public void Dispose()
    {
        framework.Update-=Update;
        commands.RemoveHandler("/skyrope");
        if(framework.IsFrameworkUnloading || created==0) return;
        if(framework.IsInFrameworkUpdateThread) Stop();
        else framework.RunOnFrameworkThread(Stop).GetAwaiter().GetResult();
    }
}
