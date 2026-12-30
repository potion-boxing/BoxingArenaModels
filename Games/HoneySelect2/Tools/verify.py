"""Isolated Unity 5.6 player regression. No game or BepInEx installation is modified."""
from build import game, kk, stage, root, test_sources
import os
import subprocess
import shutil
import sys
import zipfile

com='--com3d2' in sys.argv
sources=test_sources()
plugin='SkylineBoxingHS2'
filename='SkylineBoxing-HS2-Studio-1.5.0.zip'
if com:
    subprocess.run([sys.executable,game.parent/'COM3D2/Tools/verify.py',sys.argv[1]],check=True)
    sys.exit(0)
work=stage.parent
project=work/('QA564' if com else 'QA')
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
    assert ('5.6.4f1' if com else '5.6.2f1') in (project/'ProjectSettings/ProjectVersion.txt').read_text(encoding='utf8')
    shots.mkdir(exist_ok=True)
    with zipfile.ZipFile(game/'Builds'/filename) as z:
        mod=next(key for key in z.namelist() if key.endswith('.zipmod'))
        assert not any(key.endswith('.skymap') for key in z.namelist())
        with zipfile.ZipFile(z.extract(mod,work/'Extracted')) as maps:
            rows=maps.read('abdata/studio/info/skyline_boxing/Map_skyline_boxing.csv').decode().splitlines()[2:]
            assert len(rows)==3
            for row in rows:
                path='abdata/'+row.split(',')[2]
                maps.extract(path,work/'Extracted')
    env['SKYLINE_TEST_ROOT']=str(work/'Extracted/abdata/map/scene')
    (assets/'Editor').mkdir(exist_ok=True)
    define='#define COM3D2\n' if com else '#define HS2\n'
    for source in sources+[native/'VerifyProduction.cs',game.parent/'COM3D2/Tools/VerifyRingOnly.cs']:
        (assets/source.name).write_text(define+source.read_text(encoding='utf8'),encoding='utf8')
    if not com:
        shutil.copyfile(game/'Tools/VerifyClearance.cs',assets/'VerifyClearance.cs')
        shutil.copyfile(game/'Tools/VerifyMapList.cs',assets/'VerifyMapList.cs')
        loader=assets/'SkylineSet.cs'
        loader.write_text(loader.read_text(encoding='utf8').replace('using System;', 'using System;\nusing InvalidDataException = System.IO.IOException;',1),encoding='utf8')
    editor=(native/'BuildStudioTest.cs').read_text(encoding='utf8').replace('/.work/kk/Native562/', '/.work/'+work.name+'/'+project.name+'/')
    editor=editor.replace('const string path =', 'PlayerSettings.productName="Skyline'+plugin+'Test"; GameObject.CreatePrimitive(PrimitiveType.Cube).SetActive(false); const string path =')
    (assets/'Editor/BuildStudioTest.cs').write_text(editor,encoding='utf8')
    if com:
        contact=(native/'VerifyContact.cs').read_text(encoding='utf8')
        contact=contact.replace('public sealed class ChaControl : MonoBehaviour {}',
            'public sealed class Maid : MonoBehaviour { public bool Visible {get;set;} void Awake(){ Visible=true; } }')
        contact=contact.replace('<ChaControl>', '<Maid>').replace('mock ChaControl','mock Maid')
        contact=contact.replace('namespace Studio { public sealed class CameraControl : MonoBehaviour {} }',
            'public sealed class UltimateOrbitCamera : MonoBehaviour {}')
        contact=contact.replace('BodyTop/p_cf_body_bone','BodyTop/Bip01').replace('p_cf_body_bone','Bip01')
        for key,name in [('hips','Pelvis'),('spine02','Spine0a'),('spine03','Spine1a'),('neck','Neck'),
                         ('head','Head'),('forearm01_L','L Forearm'),('hand_L','L Hand')]:
            contact=contact.replace('cf_j_'+key,'Bip01 '+name)
        for key,name in [('thigh00','Thigh'),('leg01','Calf'),('foot','Foot')]:
            contact=contact.replace('"cf_j_'+key+'"+suffix','"Bip01 "+suffix.Substring(1)+" '+name+'"')
        assert 'cf_j_' not in contact
        contact=contact.replace('second.gameObject.SetActive(false);', """
        actor.GetComponent<Maid>().Visible=false;
        second.GetComponent<Maid>().Visible=false;
        Settle(panel);
        Check((rig.Node(3,12)-top).magnitude<.0001f,"invisible actor");
        actor.GetComponent<Maid>().Visible=true;
        second.gameObject.SetActive(false);""")
    else:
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
    if not com:
        contact=contact.replace('class CameraControl : MonoBehaviour {}','class CameraControl : MonoBehaviour { public delegate bool NoCtrlFunc(); public NoCtrlFunc noCtrlCondition=delegate { return false; }; public int stops; void OnDisable() { ++stops; } }')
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
            string slug="skyline_boxing_"+name.ToLowerInvariant();
            var bundle=AssetBundle.LoadFromFile(Path.Combine(Root,slug+".unity3d"));
            Check(bundle && bundle.isStreamedSceneAssetBundle,"scene bundle");
            yield return SceneManager.LoadSceneAsync(slug,LoadSceneMode.Additive);
            var scene=SceneManager.GetSceneByName(slug);
            var mapObject=scene.GetRootGameObjects().Single(o=>o.name=="Map");
            var set=SkylineSet.View(mapObject.transform.Find("Skyline_"+name).gameObject,name);
            Check(set.Root.transform.localScale==Vector3.one*10,"default scale");
            set.Place(true,1);
            {
                var room=set.Root.transform;
                StudioCore.SetRoom(room,name);
                VerifyRingOnly.CheckPhoto(room,name);
                Check(name!="Arena" || room.Find("SkylineRopes_Main"),"embedded rig");
                if (name=="Arena")
                {
                    Check(StudioCore.Arena==room,"arena independent of ropes");
                    set.Place(true,1);
                    VerifyRingOnly.Test(room);
                    VerifyProduction.Run(cam,room);
                    yield return null;
                    set.Place(true,10);
                    VerifyRingOnly.Test(room);
                    VerifyProduction.Run(cam,room);
                    set.Place(true,1);
                    yield return null;
                }
                else Check(!StudioCore.Arena,"arena-only effects");
                var ropes=new RoomRopes();
                ropes.Start(gameObject);
                ropes.Stop();
                ropes.Start(gameObject);
                Check(room.GetComponentsInChildren<Renderer>().Length==new[]{109,75,28}[i++],"metadata");
                Check(room.Find("Skyline Boxing | potion-boxing | "+name),"embedded credit");
                Check(Mathf.Abs(room.position.y+(name=="WeighIn" ? 0.16f : 1f))<.001f,"floor");
                var parts=mapObject.GetComponentsInChildren<Renderer>();
                foreach(var r in parts)
                    Check(r.gameObject.layer==11 && r.sharedMaterial.mainTexture && r.sharedMaterial.shader.isSupported,"material");
                var target=parts.First(r=>r.sharedMaterial.shader.name=="Standard");
                var original=target.sharedMaterial;
                var replacement=new Material(original);
                replacement.shader=Shader.Find("Sprites/Default");
                target.sharedMaterial=replacement;
                set.Place(true,10);
                yield return null;
                Check(target.sharedMaterial==replacement && replacement.shader.name=="Sprites/Default","shader override");
                target.sharedMaterial=original;
                Destroy(replacement);
                set.Place(true,1);
                Debug.Log("SKYLINE SHADER OVERRIDE PASS "+name);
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
                        VerifyClearance.Run(rig,scale);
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
            yield return SceneManager.UnloadSceneAsync(scene);
            bundle.Unload(true);
            Check(!mapObject,"unload");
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
    if com:
        (assets/'PhotoHooks.cs').write_text('#define SKYLINE_TEST\n'+(game/'Plugins/PhotoHooks.cs').read_text(encoding='utf8'),encoding='utf8')
        shutil.copyfile(game/'Tools/VerifyPhotoItems.cs',assets/'VerifyPhotoItems.cs')
        qa=qa.replace("102,75,28","104,75,28").replace("int i=0;\n        foreach (string name",
            "VerifyPhotoItems.Run(Root,gameObject); yield return null; int i=0;\n        foreach (string name")
        qa=qa.replace('Studio.CameraControl','UltimateOrbitCamera').replace('HS2 CAMERA','COM3D2 CAMERA')
    else:
        qa=qa.replace('!controller.enabled,"pause camera"', 'controller.enabled && controller.noCtrlCondition(),"block mouse input"')
        qa=qa.replace('controller.enabled && Vector3.Distance(grip', 'controller.enabled && !controller.noCtrlCondition() && controller.stops==0 && Vector3.Distance(grip')
        qa=qa.replace('var controller=cam.gameObject', 'VerifyMapList.Run(); var controller=cam.gameObject')
    (assets/'VerifyStudioMaps.cs').write_text(qa,encoding='utf8')
    launch(unity,['-batchmode','-quit','-projectPath',project,'-executeMethod','BuildStudioTest.Run'],'build','SKYLINE PLAYER PASS')
    launch(player/'SkylineCheck.exe',['-screen-width','1280','-screen-height','720','-screen-fullscreen','0','-force-d3d11','-force-d3d11-singlethreaded'],'check','SKYLINE QA COMPLETE')
