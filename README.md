**English** | [简体中文](README.zh-CN.md)

# myAmei | Real-Time Rain System

## Running the project

1. Install Git LFS, clone this repository, and run `git lfs pull` from the repository root.
2. Open `myAmei.uproject` in **Unreal Engine 5.8**. The project loads `Content/Portfolio/RainReview.umap` by default; no scene setup is needed.
3. Select `Weather controls` in the Outliner, set `Rain Amount` (0–1) in Details, then click **Play**. Try `0` and `1` in separate runs to compare drop density and the ground wetness mask under the canopy.

The public map demonstrates rain on simple geometry. The full courtyard shown below and the rain and thunder recordings are not included.

[Architecture](Docs/Architecture.md) · [Asset manifest](Docs/AssetManifest.md) · [Dependencies and substitutions](Docs/Dependencies.md) · [Validation](Docs/Verification.md)

A first-person rain system in Unreal Engine 5.8, built with Niagara, Blueprints, and HLSL. A single rain intensity drives three representations of water: particles in the air, wetness on surfaces, and droplets on the lens. The same input drives the transition from an overcast sky to a thunderstorm.

- **Precipitation:** particle rain and splashes, spline-based runoff along eaves.
- **Surface shading:** puddle ripples, directional streaks, and a baked distance field for roof shelter.
- **Atmosphere and sound:** volumetric clouds and fog, localized lightning, delayed thunder, and animation-driven wet footsteps.

![Rain in the courtyard](https://github.com/PuLei36/notes/blob/note/images/%E9%9B%A8%E5%A4%A9.jpg?raw=true)

## Precipitation

**Falling rain:** separate Niagara sprite emitters render descending drops and short-lived splashes. Rain intensity scales the drop emission rate. It does not scale the entire particle simulation, so a heavier shower produces more drops without making them fall faster.

**Runoff:** a spline traces the lip of an eave. Its length is divided into mesh segments that form a continuous vertical sheet of water. A particle emitter samples positions on the same curve for individual drops, keeping the sheet and spray aligned around corners. Emission is specified per metre: extending the eave increases the total rate instead of stretching the same number of drops over a longer edge.

## Surface shading

**Wetness and ripples:** wet shading blends base color, roughness, and normals. On paving, four fixed world-space grids distribute ripple events. Rain intensity controls the probability of an event and brings in additional layers as the shower strengthens. Each ring expands and fades over its own lifetime. Puddle and upward-facing masks restrict the rings to plausible surfaces; an edge fade prevents them from ending in a hard cut. Local decals use rain-scaled opacity to add ripple detail.

**Surface orientation:** wall caps and stair treads show drops on their upper faces, while the sides carry downward streaks. Railings retain the wet color and specular response but omit the puddle layer. A wet wall can therefore catch the light without looking like a vertical pool.

**Roof shelter:** a top-down orthographic capture is baked into a texture containing signed distance to the roof edge, a local interior radius, and roof height. The shader looks up the field using world XY and compares surface height with roof height: a surface *above* a canopy must not inherit its shelter. Above half rain intensity, `smoothstep(0.5, 1, rain)` advances the wet boundary under the eaves. The local radius preserves a dry core under narrow roofs; noise can shorten the advance but never push it past the distance limit. This is a static ground-shading mask, not particle collision or a per-storey shelter simulation. Moving a roof requires a rebake.

## Lens rain

**Distortion:** droplet normals offset the screen UVs used to sample scene color; downward streaks add a separate distortion layer. The droplet texture's alpha channel offsets the phase of each drop's fade cycle. Changing the visible fraction of the cycle changes how many drops appear at once without changing their UV scale or apparent size. Irregular coverage masks crossfade from one region to the next, so the whole lens never blinks in unison.

## Atmosphere and lightning

**Weather response:** normalized rain intensity interpolates sunlight, cloud shading, cloud-base altitude, cloud thickness, and the densities of two height-fog layers between clear and storm settings. Local lights use separate clamped intensity ranges. Scene targets are cached and refreshed periodically; a rain change can update the bound effects without a scene search every frame.

**Storm scheduling:** ambient glow, short cloud pulses, and major strikes accumulate activity independently at rain-dependent rates. Three slots can hold overlapping cloud events; one is reserved for a major strike so a weak pulse cannot displace it. Each event retains a world-space center, animated radius, and pulse envelope. The cloud material weights a bright core and a softer surrounding glow by the cloud's existing structure, approximating illumination inside the volume without another 3D noise pass. Only a major strike adds a mesh bolt, scene flash, and exposure change.

## Audio and movement

**Rain and thunder:** rain controls the level of a continuous ambience loop. Distant thunder fades in with storm activity, while an individual strike schedules its own report after distance divided by a configurable propagation speed, plus a small timing variation.

**Wet footsteps:** foot-contact notifications keep splashes in step with walk and sprint animations. A notification checks rain, movement, and grounded state, then traces downward from the foot before cycling through puddle samples. This tests physical contact, not the rendered wetness mask.

## Third-party assets

This portfolio presents the rain rendering and integration work. The courtyard uses third-party environment art, and the wet footsteps use puddle recordings from Ultra Dynamic Sky. The original courtyard level and third-party source assets are not distributed.
