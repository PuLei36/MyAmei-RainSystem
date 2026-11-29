"""Convert orthographic roof depth to world-centimetre signed distance and core radius."""
from pathlib import Path
import json, sys, numpy as np, OpenEXR
from scipy import ndimage as nd
from PIL import Image
ROOT=Path(sys.argv[1]).resolve()
cfg=json.loads((ROOT/'capture.json').read_text())
depth=OpenEXR.File(str(ROOT/'RoofDepth.exr')).channels()['RGBA'].pixels[:,:,0]
pixel=cfg['width']/depth.shape[0]
raw_mask=(depth>1)&(depth<cfg['height']+5000)
mask=raw_mask.copy()
# Close sub-texel roofing seams only; preserve real courtyards and skylights.
mask=nd.binary_closing(mask,iterations=1)
assert mask.any(),'No roof geometry captured. Check roof mesh names or RainOccluder tags.'
assert not (mask[:4].any() or mask[-4:].any() or mask[:,:4].any() or mask[:,-4:].any()),'Roof geometry reaches capture border. Increase OrthoWidth or move capture center before rebuilding.'
labels,count=nd.label(mask)
sizes=np.bincount(labels.ravel());mask &= sizes[labels]>=4
inside=nd.distance_transform_edt(mask)*pixel
outside,nearest=nd.distance_transform_edt(~mask,return_indices=True)
signed=np.where(mask,inside-pixel*.5,-(outside*pixel-pixel*.5))
labels,count=nd.label(mask)
# Segment connected roof masses at distance ridges, so a narrow attached canopy
# retains its own dry core instead of inheriting the largest building's radius.
peaks=mask & (inside==nd.maximum_filter(inside,size=max(3,int(150/pixel)|1)))
markers,peak_count=nd.label(peaks)
cost=np.uint16(np.clip(1-inside/max(inside.max(),1),0,1)*65534)
cost[~mask]=65535
regions=nd.watershed_ift(cost,markers.astype(np.int32))
regions[~mask]=0
maxima=nd.maximum(inside,regions,index=np.arange(peak_count+1))
radius=maxima[regions];radius[~mask]=radius[tuple(nearest[:,~mask])]
radius=np.maximum(inside,nd.gaussian_filter(radius,sigma=max(1,18/pixel)))
height=cfg['height']-depth
raw_nearest=nd.distance_transform_edt(~raw_mask,return_distances=False,return_indices=True)
height[~raw_mask]=height[tuple(raw_nearest[:,~raw_mask])]
# Rendering materials clamp negative emissive; encode signed cm with positive bias.
packed=np.stack([signed+10000,radius,np.maximum(height,0),mask.astype(float)],axis=-1).astype(np.float32)
OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION}, {'RGBA':packed}).write(str(ROOT/'RoofDistance.exr'))
np.savez_compressed(ROOT/'distance.npz',distance=signed,radius=radius,mask=mask,height=height)
Image.fromarray(np.uint8(mask)*255).resize((1024,1024)).save(ROOT/'roof_mask.png')
stats={'resolution':depth.shape[0],'pixel_cm':pixel,'roof_components':count,'coverage':float(mask.mean()),'max_depth_cm':float(inside.max()),'minimum_border_padding_px':int(min(np.where(mask)[0].min(),np.where(mask)[1].min(),mask.shape[0]-1-np.where(mask)[0].max(),mask.shape[1]-1-np.where(mask)[1].max()))}
(ROOT/'bake_stats.json').write_text(json.dumps(stats,indent=2))
print(json.dumps(stats))
