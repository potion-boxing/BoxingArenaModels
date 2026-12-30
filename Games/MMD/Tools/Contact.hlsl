// Assign to Rope_ subsets only. Work in world length units to keep actor size
// independent of stage scale. Targets are joints on a single named PMX.
float3 Hip : CONTROLOBJECT < string name="Fighter.pmx"; string item="下半身"; >;
float3 Neck : CONTROLOBJECT < string name="Fighter.pmx"; string item="首"; >;
float3 LHand : CONTROLOBJECT < string name="Fighter.pmx"; string item="左手首"; >;
float3 RHand : CONTROLOBJECT < string name="Fighter.pmx"; string item="右手首"; >;
float3 LKnee : CONTROLOBJECT < string name="Fighter.pmx"; string item="左ひざ"; >;
float3 RKnee : CONTROLOBJECT < string name="Fighter.pmx"; string item="右ひざ"; >;
float3 LFoot : CONTROLOBJECT < string name="Fighter.pmx"; string item="左足首"; >;
float3 RFoot : CONTROLOBJECT < string name="Fighter.pmx"; string item="右足首"; >;

float pressure(float3 a, float3 b, float3 p, float3 normal, float3 tangent, float radius) {
    float t = saturate((p.y-a.y)*sign(b.y-a.y)/max(0.001,abs(b.y-a.y)));
    float3 v = lerp(a,b,t)-p;
    float depth = dot(v,normal);
    float width = sqrt(max(0,radius*radius-v.y*v.y));
    float spread = saturate(1-abs(dot(v,tangent))/(16*SKYLINE_STAGE_SCALE));
    return max(0,width+depth)*spread*step(abs(v.y),radius)*step(depth,radius);
}

float3 deflect(float3 world) {
    float3 q = (world-RingCenter)/SKYLINE_STAGE_SCALE;
#ifdef TRAINING
    if (q.x>56.5) q.x -= 113;
#endif
    float3 normal = abs(q.x)>abs(q.z) ? float3(sign(q.x),0,0) : float3(0,0,sign(q.z));
    float3 tangent = normal.zyx;
    float offset = abs(dot(q,tangent));
    world += normal*((30.75-dot(q,normal))*SKYLINE_STAGE_SCALE);
    float ropeY = 4+3*clamp(floor((q.y-4)/3+0.5),0,3);
    if(abs(q.y-ropeY)<0.3) world.y=RingCenter.y+ropeY*SKYLINE_STAGE_SCALE;
    float push = pressure(Hip,Neck,world,normal,tangent,1.7);
    push = max(push,pressure(LHand,LHand,world,normal,tangent,0.95));
    push = max(push,pressure(RHand,RHand,world,normal,tangent,0.95));
    push = max(push,pressure(Hip,LKnee,world,normal,tangent,1.15));
    push = max(push,pressure(Hip,RKnee,world,normal,tangent,1.15));
    push = max(push,pressure(LKnee,LFoot,world,normal,tangent,0.85));
    push = max(push,pressure(RKnee,RFoot,world,normal,tangent,0.85));
    return normal*push*saturate((29.4-offset)/3);
}
