"""Isolated Unity 5.6 player regression. No game or BepInEx installation is modified."""
from build import game, stage, root, modules, plugin, filename
from pathlib import Path
import os
import subprocess
import shutil
import sys
import zipfile
kk=game.parent/'Koikatsu'
sources=[p for group in modules().values() for p in group
         if p.name!='NeoStudio.cs' and not p.name.endswith('Plugin.cs')]
work=stage.parent
project=work/'QA'
assets=project/'Assets'
player=work/'Player'
shots=work/'Captures'
native=kk/'Tools/Native'
env=dict(os.environ, SKYLINE_PLAYER=str(player), SKYLINE_TEST_ROOT=str(work/'Extracted/BepInEx/plugins'/plugin),
         SKYLINE_CAPTURES=str(shots), SKYLINE_EMPTY_CHECK='0')

def launch(exe,args,title,marker=''):
    log=work/(title+'.log')
    result=subprocess.run([exe,*args,'-logFile',log],env=env,timeout=180,creationflags=subprocess.CREATE_NO_WINDOW)
    lines=log.read_text('utf8',errors='replace')
    print('\n'.join(row for row in lines.splitlines() if 'SKYLINE ' in row or 'error CS' in row))
    if result.returncode or marker not in lines:
        raise RuntimeError(f'{title} exit {result.returncode:X}, see {log}')


if __name__=='__main__':
    unity=sys.argv[1]
    if not project.exists():
        launch(unity,['-batchmode','-quit','-createProject',project],'create')
    assert '5.6.2f1' in (project/'ProjectSettings/ProjectVersion.txt').read_text(encoding='utf8')
    shots.mkdir(exist_ok=True)
    with zipfile.ZipFile(game/'Builds'/filename) as z:
        for name in ('Arena','Training','WeighIn'):
            z.extract('BepInEx/plugins/'+plugin+'/'+name+'.skymap',work/'Extracted')
    (assets/'Editor').mkdir(exist_ok=True)
    define='#define HS1\n'
    for source in sources+[native/'VerifyProduction.cs',game.parent/'COM3D2/Tools/VerifyRingOnly.cs']:
        (assets/source.name).write_text(define+source.read_text(encoding='utf8'),encoding='utf8')
    editor=(native/'BuildStudioTest.cs').read_text(encoding='utf8').replace('/.work/kk/Native562/', '/.work/'+work.name+'/'+project.name+'/')
    editor=editor.replace('const string path =', 'PlayerSettings.productName="Skyline'+plugin+'Test"; GameObject.CreatePrimitive(PrimitiveType.Cube).SetActive(false); const string path =')
    (assets/'Editor/BuildStudioTest.cs').write_text(editor,encoding='utf8')
    contact=(native/'VerifyContact.cs').read_text(encoding='utf8').replace('public sealed class ChaControl : MonoBehaviour {}',
        'namespace AIChara { public sealed class ChaControl : MonoBehaviour {} }').replace('<ChaControl>', '<AIChara.ChaControl>')
    # Exercise both HS2 bone prefixes and the arm / leg aliases.
    for old,new in [('cf_j_forearm01','cf_J_ArmLow01'),('cf_j_thigh00','cf_J_LegUp00'),
                    ('cf_j_leg01','cf_J_LegLow01'),('cf_j_hips','cf_J_Waist01')]:
        contact=contact.replace(old,new)
    contact=contact.replace('var t = new GameObject(name)', '''if (name.StartsWith("cf_",StringComparison.OrdinalIgnoreCase) &&
            parent.GetComponentInParent<AIChara.ChaControl>() != null &&
            parent.GetComponentInParent<AIChara.ChaControl>().transform.parent.name.EndsWith("East"))
            name="cm_J_"+name.Substring(5);
        var t = new GameObject(name)''')
    contact=contact.replace('<AIChara.ChaControl>', '<Animator>').replace('mock ChaControl','mock Animator')
    (assets/'VerifyContact.cs').write_text(contact,encoding='utf8')
    qa=(native/'VerifyStudioMaps.cs').read_text(encoding='utf8')
    start=qa.index('        var csv =')
    stop=qa.index('    public static void Capture')
    qa=qa[:start]+'''        var keyLight=new GameObject("Key").AddComponent<Light>();
        keyLight.type=LightType.Directional;
        keyLight.transform.rotation=Quaternion.Euler(55,30,0);
        RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;
        RenderSettings.ambientLight=Color.white*.65f;
        int i=0;
        foreach (string name in new[]{"Arena","Training","WeighIn"})
        {
            using (var set=StudioSet.Load(Root,name,11))
            {
                var room=set.Root.transform;
                StudioCore.SetRoom(room,name);
                Check(!room.Find("SkylineRopes_Main"),"static set without rope module");
                if (name=="Arena")
                {
                    Check(StudioCore.Arena==room,"arena independent of ropes");
                    set.Place(true,1);
                    VerifyProduction.Run(cam,room);
                    yield return null;
                    set.Place(true,10);
                    VerifyProduction.Run(cam,room);
                    set.Place(true,1);
                    yield return null;
                }
                else Check(!StudioCore.Arena,"arena-only effects");
                var ropes=new RoomRopes();
                ropes.Start(gameObject);
                ropes.Stop();
                ropes.Start(gameObject);
                Check(set.Batches==new[]{109,75,28}[i++] && set.Credits.Contains("potion-boxing"),"metadata");
                Check(room.Find("Skyline Boxing | potion-boxing | "+name),"embedded credit");
                Check(Mathf.Abs(room.position.y+(name=="WeighIn" ? 0.16f : 1f))<.001f,"floor");
                foreach(var r in room.GetComponentsInChildren<Renderer>())
                    Check(r.sharedMaterial.mainTexture && r.sharedMaterial.shader.isSupported,"material");
                yield return null;
                var eye = name=="Training" ? new Vector3(10,3.6f,-8.45f) :
                          name=="WeighIn" ? new Vector3(-3.8f,1.65f,-4.25f) : new Vector3(-6,4,8);
                var look = name=="Training" ? new Vector3(-4.6f,1.8f,5.4f) :
                           name=="WeighIn" ? new Vector3(.55f,1.72f,3) : 2*Vector3.up;
                Capture(cam,eye+room.position,look+room.position,name);
                if (name=="Arena")
                {
                    Capture(cam,new Vector3(0,4,-.001f),Vector3.zero,"LogoMain");
                    var rig=TestRig(cam,room,"Main");
                    var controller=cam.gameObject.AddComponent<Studio.CameraControl>();
                    foreach (float scale in new float[]{1f,10f})
                    {
                        set.Place(true,scale);
                        var panel=gameObject.AddComponent<RopePanel>();
                        panel.SceneryLayer=11;
                        panel.Toggle();
                        Vector3 grip=rig.Node(3,12);
                        cam.transform.position=grip+scale*new Vector3(-3,.5f,1.2f);
                        cam.transform.LookAt(grip);
                        Vector2 mouse=cam.WorldToScreenPoint(grip);
                        Check(panel.Pointer(cam,EventType.MouseDown,mouse,false,false) && !controller.enabled,"pause camera");
                        Vector2 goal=cam.WorldToScreenPoint(grip+scale*new Vector3(.12f,.04f,0));
                        panel.Pointer(cam,EventType.MouseDrag,goal,false,false);
                        Check(Vector2.Distance(cam.WorldToScreenPoint(rig.Node(3,12)),goal)<.15f,"scaled drag");
                        panel.Pointer(cam,EventType.MouseDrag,goal+Vector2.up*8,true,false);
                        Check((rig.Node(3,12).x-grip.x)/scale>.12f,"scaled shift");
                        panel.enabled=false;
                        Check(controller.enabled && Vector3.Distance(grip,rig.Node(3,12))<.001f,"unload cancels drag");
                        DestroyImmediate(panel);
                        Debug.Log("SKYLINE HS2 CAMERA PASS "+scale);
                    }
                    DestroyImmediate(controller);
                    set.Place(true,1f);
                }
                if (name=="Training")
                {
                    Capture(cam,new Vector3(0,4,-.001f),Vector3.zero,"LogoWest");
                    Capture(cam,new Vector3(11.3f,4,-.001f),Vector3.right*11.3f,"LogoEast");
                }
                if (name=="Training") { TestTrainingPanel(cam,room,TestRig(cam,room,"West"),TestRig(cam,room,"East")); }
                StudioCore.SetRoom(null,null);
                ropes.Stop();
                Check(!StudioCore.Arena,"clear stage");
                Check(set.Toggle("Walls") && set.Toggle("Walls"),"hide walls");
            }
            yield return null;
            Check(!GameObject.Find("Skyline Boxing - "+name),"unload");
            Debug.Log("SKYLINE QA PASS "+name);
        }
    }

'''+qa[stop:]
    qa=qa.replace('shot.Apply();', '''shot.Apply();
        if (title.StartsWith("Logo"))
        {
            // A missing decal produces zero transitions, a solid quad only two per row.
            var pixels=shot.GetPixels32();
            int transitions=0;
            int row=shot.width*(shot.height/2);
            for (int x=1; x<shot.width; ++x)
                if ((pixels[row+x-1].r<70)!=(pixels[row+x].r<70)) ++transitions;
            Check(transitions>=8,"missing or opaque logo "+title);
            Debug.Log("SKYLINE LOGO PASS "+title+" edges "+transitions);
        }''')
    qa=qa.replace('HS2 CAMERA','HS1 CAMERA').replace('0.16f : 1f','0.20f : 1f')
    qa=qa.replace('StudioCore.SetRoom(room,name);','''var foot=name=="Training" ? new Vector3(-5.65f,1f,14.15f) :
                    name=="WeighIn" ? new Vector3(0,.20f,2.5f) : Vector3.up;
                foreach (float size in new[]{1f,10f})
                {
                    set.Place(true,size);
                    Check(room.TransformPoint(foot).magnitude<.001f,"origin "+name);
                }
                set.Place(true,1f);
                StudioCore.SetRoom(room,name);
                VerifyRingOnly.CheckPhoto(room,name);''')
    (assets/'VerifyStudioMaps.cs').write_text(qa,encoding='utf8')
    launch(unity,['-batchmode','-quit','-projectPath',project,'-executeMethod','BuildStudioTest.Run'],'build','SKYLINE PLAYER PASS')
    launch(player/'SkylineCheck.exe',['-screen-width','1280','-screen-height','720','-screen-fullscreen','0','-force-d3d11','-force-d3d11-singlethreaded'],'check','SKYLINE QA COMPLETE')
