// UE material Custom expression body; see Docs/Architecture.md for inputs.
float thickness=abs(LayerAltitude)/max(abs(LayerNormalizedAltitude),0.0001);
float energy=0;
{float3 radii=max(Radii0,float3(100,100,100));
 radii.z=max(radii.z,thickness*VerticalLayerSupport);
 float3 q=(P-Center0)/radii; float d2=dot(q,q);
 float core=exp2(-3.5*d2);
 float3 fillRadii=max(radii*max(FillRadiusScale,1),float3(MinimumFillRadiusCm,MinimumFillRadiusCm,100));
 float3 fq=(P-Center0)/fillRadii;
 float fill=exp2(-3.5*dot(fq,fq));
 float footprint=lerp(core,fill,saturate(FillWeight));
 energy+=max(Pulse0,0)*footprint;}
{float3 radii=max(Radii1,float3(100,100,100));
 radii.z=max(radii.z,thickness*VerticalLayerSupport);
 float3 q=(P-Center1)/radii; float d2=dot(q,q);
 float core=exp2(-3.5*d2);
 float3 fillRadii=max(radii*max(FillRadiusScale,1),float3(MinimumFillRadiusCm,MinimumFillRadiusCm,100));
 float3 fq=(P-Center1)/fillRadii;
 float fill=exp2(-3.5*dot(fq,fq));
 float footprint=lerp(core,fill,saturate(FillWeight));
 energy+=max(Pulse1,0)*footprint;}
{float3 radii=max(Radii2,float3(100,100,100));
 radii.z=max(radii.z,thickness*VerticalLayerSupport);
 float3 q=(P-Center2)/radii; float d2=dot(q,q);
 float core=exp2(-3.5*d2);
 float3 fillRadii=max(radii*max(FillRadiusScale,1),float3(MinimumFillRadiusCm,MinimumFillRadiusCm,100));
 float3 fq=(P-Center2)/fillRadii;
 float fill=exp2(-3.5*dot(fq,fq));
 float footprint=lerp(core,fill,saturate(FillWeight));
 energy+=max(Pulse2,0)*footprint;}
float envelope=1-exp2(-energy/max(PulseReference,0.000001));
 return CloudResponse*CloudShape*StormAmount*envelope*max(CloudRadianceScale,0);
