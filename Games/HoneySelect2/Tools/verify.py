"""Isolated Unity 5.6.2 player regression. No game or BepInEx installation is modified."""
from build import game, kk, stage, root, sources
import os
import subprocess
import shutil
import sys
import zipfile

com='--com3d2' in sys.argv
plugin='SkylineBoxingHS2'
filename='SkylineBoxing-HS2-Studio-1.0.3.zip'
if com:
    import runpy
    port=runpy.run_path(str(game.parent/'COM3D2/Tools/build.py'))
    game,stage,sources,plugin,filename=(port[k] for k in ('game','stage','sources','plugin','filename'))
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
    assert '5.6.2f1' in (project/'ProjectSettings/ProjectVersion.txt').read_text()
    shots.mkdir(exist_ok=True)
    with zipfile.ZipFile(game/'Builds'/filename) as z:
        for name in ('Arena','Training','WeighIn'):
            z.extract('BepInEx/plugins/'+plugin+'/'+name+'.skymap',work/'Extracted')
    (assets/'Editor').mkdir(exist_ok=True)
    for source in sources:
        if com:
            (assets/source.name).write_text('#define COM3D2\n'+source.read_text())
        else:
            shutil.copyfile(source,assets/source.name)
    loader=assets/'SkylineSet.cs'
    if not com: loader.write_text('using InvalidDataException = System.IO.IOException;\n'+loader.read_text())
    editor=(native/'BuildStudioTest.cs').read_text().replace('/.work/kk/Native562/', '/.work/'+work.name+'/QA/')
    editor=editor.replace('const string path =', 'GameObject.CreatePrimitive(PrimitiveType.Cube).SetActive(false); const string path =')
    (assets/'Editor/BuildStudioTest.cs').write_text(editor)
    if com:
        contact=(native/'VerifyContact.cs').read_text()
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
        contact=(native/'VerifyContact.cs').read_text().replace('public sealed class ChaControl : MonoBehaviour {}',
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
    (assets/'VerifyContact.cs').write_text(contact)
    qa=(native/'VerifyStudioMaps.cs').read_text()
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
                Check(set.Batches==new[]{102,75,28}[i++] && set.Credits.Contains("potion-boxing"),"metadata");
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
    if com:
        qa=qa.replace('Studio.CameraControl','UltimateOrbitCamera').replace('HS2 CAMERA','COM3D2 CAMERA')
    (assets/'VerifyStudioMaps.cs').write_text(qa)
    launch(unity,['-batchmode','-quit','-projectPath',project,'-executeMethod','BuildStudioTest.Run'],'build','SKYLINE PLAYER PASS')
    launch(player/'SkylineCheck.exe',['-screen-width','1280','-screen-height','720','-screen-fullscreen','0','-force-d3d11','-force-d3d11-singlethreaded'],'check','SKYLINE QA COMPLETE')
