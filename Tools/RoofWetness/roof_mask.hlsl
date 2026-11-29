// Packed RT: R=signed distance(cm)+10000, G=connected roof inradius(cm), B=roof Z(cm).
// Orthographic camera pitch=-90,yaw=0: screen right=+Y, screen down=-X.
float rain=saturate(RainAmount);
float2 uv=float2((WorldPos.y-CaptureCenter.y)/CaptureWidth+0.5,0.5-(WorldPos.x-CaptureCenter.x)/CaptureWidth);
if(any(uv<=0.0)||any(uv>=1.0)) return float3(rain,1.0,0.0);
float3 field=Texture2DSampleLevel(RoofField,RoofFieldSampler,uv,0).rgb;
// RT GPU data is transient. Editor reloads use the identical bake until BeginPlay restores it.
if(field.r<=0.0) field=Texture2DSampleLevel(RoofFallback,RoofFallbackSampler,uv,0).rgb;
float d=field.r-10000.0;
float pixel=max(CaptureWidth/RTResolution,0.01);
float roof=smoothstep(-pixel,0.0,d);
// An upper roof must not incorrectly shelter an exposed surface above it.
roof*=smoothstep(3.0,15.0,field.b-WorldPos.z);
float exposure=1.0-roof;
if(rain<=0.5) return float3(rain*exposure,exposure,0.0);
float t=saturate((rain-0.5)*2.0);t=t*t*(3.0-2.0*t);
struct RoofNoise {
 float hash(float2 p) {float3 p3=frac(float3(p.xyx)*0.1031);p3+=dot(p3,p3.yzx+33.33);return frac((p3.x+p3.y)*p3.z);}
 float noise(float2 p) {float2 i=floor(p),f=frac(p);f=f*f*f*(f*(f*6-15)+10);return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),lerp(hash(i+float2(0,1)),hash(i+1),f.x),f.y);}
};
RoofNoise n;
float2 p=WorldPos.xy/max(ErosionNoiseScale,1.0);
float noise=(n.noise(p)+0.5*n.noise(float2(p.x*1.93-p.y*.41,p.x*.41+p.y*1.93)+17.3))/1.5;
float coreCap=max(field.g-pixel*0.5,0.0)*(1.0-clamp(DryCoreFraction,0.2,0.9));
float limit=min(max(MaxErosionDistance,0.0),coreCap);
// Noise only reduces the advance. Neither noise nor softness can exceed the cm limit.
float advance=limit*t*(1.0-saturate(ErosionNoiseStrength)*(1.0-noise));
float softness=max(min(max(ErosionSoftness,pixel),advance),0.001);
float erosion=(advance>0.0)?1.0-smoothstep(max(advance-softness,0.0),max(advance,0.001),max(d,0.0)):0.0;
exposure=1.0-roof*(1.0-erosion);
return float3(rain*exposure,exposure,erosion);
