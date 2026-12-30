using Potion.Boxing;
using UnityEngine;

public static class VerifyPhotoLights
{
    static void Check(bool ok,string why)
    {
        if(!ok) throw new System.Exception("Photo lights "+why);
    }

    public static void Run(Camera cam,Transform room,string title)
    {
        var photo=new PhotoLights();
        var sun=room.parent.Find("Sunlight").GetComponent<Light>();
        var before=sun.transform.localRotation;
        var actor=new GameObject("Lighting stand-in");
        actor.layer=10;
        actor.AddComponent<ChaControl>();
        actor.AddComponent<SkinnedMeshRenderer>();
        var other=actor.AddComponent<Light>();
        other.type=LightType.Directional;
        other.cullingMask=1<<10;
        other.intensity=.35f;
        photo.Tick(1);
        Check(photo.Ready && photo.Map==title && photo.HasActors,"map / actor");
        Check(photo.Key.enabled && photo.Key.cullingMask==(1<<10) && Mathf.Abs(photo.Key.intensity+.35f-photo.ActorPower)<.001f,"actor supplement");
        Check(photo.Spot.cullingMask==1<<11 && (photo.East!=null)==(title=="Training"),"coverage");
        Vector3 eye=new Vector3(-2.5f,1.6f,-3.5f), aim=Vector3.up;
        VerifyStudioMaps.Capture(cam,eye,aim,title+"Default");
        other.intensity=2;
        for(int i=0;i<6;i++)
        {
            photo.Select(i);
            photo.Tick(2+i);
            Check(!photo.Key.enabled && photo.Preset==i && photo.Spot.enabled,"preset");
        }
        photo.Select(0);
        photo.RingOnly=true;
        photo.Tick(8);
        Check(photo.RingOnly==(title=="Arena"),"ring availability");
        if(title=="Arena")
        {
            var crowd=room.Find("Crowd").GetComponentInChildren<Renderer>();
            var block=new MaterialPropertyBlock();
            crowd.GetPropertyBlock(block);
            Check(!block.isEmpty && photo.Spot.spotAngle<80,"blackout");
            VerifyStudioMaps.Capture(cam,eye,aim,title+"RingOnly");
            photo.RingOnly=false;
            photo.Tick(9);
            crowd.GetPropertyBlock(block);
            Check(block.isEmpty && photo.Spot.spotAngle>130,"restore crowd");
            VerifyStudioMaps.Capture(cam,eye,aim,title+"Restored");
        }
        photo.Enabled=false;
        photo.Tick(10);
        Check(!photo.Spot.enabled && !photo.Key.enabled && Quaternion.Angle(before,sun.transform.localRotation)<.1f && other.intensity==2,"restore");
        photo.Clear();
        actor.SetActive(false);
        Object.Destroy(actor);
        Debug.Log("SKYLINE PHOTO PASS "+title);
    }
}
