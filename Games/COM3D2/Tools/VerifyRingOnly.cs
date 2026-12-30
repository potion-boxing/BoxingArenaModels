using Potion.Boxing;
using UnityEngine;

public static class VerifyRingOnly
{
    public static void Test(Transform room)
    {
        var mode=new RingOnly();
        var crowd=room.Find("Crowd").GetComponentInChildren<Renderer>();
        var ring=room.Find("Ring").GetComponentInChildren<Renderer>(true);
        var original=new MaterialPropertyBlock();
        crowd.GetPropertyBlock(original);
        var block=new MaterialPropertyBlock();
        block.SetFloat("_SkylineTest",.63f);
        crowd.SetPropertyBlock(block);
        var before=new MaterialPropertyBlock();
        ring.GetPropertyBlock(before);
        mode.Bind(room);
        for (int i=0;i<2;i++)
        {
            mode.Set(true);
            mode.Bind(room);
            crowd.GetPropertyBlock(block);
            if(!mode.Enabled || block.GetVector("_Color").w<=0 || block.GetVector("_Color").x>.04f)
                throw new System.Exception("Crowd blackout");
            ring.GetPropertyBlock(block);
            if(block.isEmpty!=before.isEmpty || block.GetVector("_Color")!=before.GetVector("_Color"))
                throw new System.Exception("Ring modified");
            if(i==0) mode.Set(false);
            else mode.Bind(null);
            crowd.GetPropertyBlock(block);
            if(mode.Enabled || block.GetFloat("_SkylineTest")!=.63f || block.GetVector("_Color")!=Vector4.zero)
                throw new System.Exception("Restore Studio overrides");
        }
        crowd.SetPropertyBlock(original.isEmpty ? null : original);
        Debug.Log("SKYLINE RING ONLY PASS");
    }
}
