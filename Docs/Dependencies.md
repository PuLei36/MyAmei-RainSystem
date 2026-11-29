# Dependencies and distribution boundary

## Missing project packages in the public edition

Direct package links as reported by UE 5.8 Asset Registry. External engine/plugin mounts are supplied by Unreal, not bundled. Empty audio slots do not reproduce the original soundscape. Supply your own or relink independently licensed recordings in a private checkout.

|Missing package|Referenced by|Reference|
|---|---|---|
|`/Game/Sounds/Close_Thunder/CloseThunder_1`|`/Game/Weather/Thunderstorm/BP_ThunderstormController`|hard|
|`/Game/Sounds/Close_Thunder/CloseThunder_2`|`/Game/Weather/Thunderstorm/BP_ThunderstormController`|hard|
|`/Game/Sounds/Close_Thunder/CloseThunder_3`|`/Game/Weather/Thunderstorm/BP_ThunderstormController`|hard|
|`/Game/Sounds/Close_Thunder/CloseThunder_4`|`/Game/Weather/Thunderstorm/BP_ThunderstormController`|hard|
|`/Game/Sounds/Close_Thunder/CloseThunder_5`|`/Game/Weather/Thunderstorm/BP_ThunderstormController`|hard|
|`/Game/Sounds/Close_Thunder/CloseThunder_6`|`/Game/Weather/Thunderstorm/BP_ThunderstormController`|hard|
|`/Game/Sounds/Distant_Thunder/DistantThunderLoop`|`/Game/Weather/Thunderstorm/BP_ThunderstormController`|hard|
|`/Game/Sounds/Rain/CloseRainLoop`|`/Game/Blueprint/BP_weatherController`|hard|

## Intentionally excluded or replaced

|Original content|Public treatment and reason|
|---|---|
|`ChineseStreet`, `Singapore_Canal`, `QS_MM_Sample`, `UltraDynamicSky`|No pack assets, example levels, actor blueprints, models, textures, animations, recordings, or vendor parent materials. Their redistribution rights were not established.|
|`Lvl_ThirdPerson`, external actors/objects, baked courtyard roof field|The authored scene mixes vendor geometry, external actor packages and template data. Do not redistribute the map or its baked footprint. `RainReview.umap` and its rectangular canopy field are new. Only numerical settings/transforms of weather actors are preserved separately.|
|`Texture/` rain art, original flash plane, all `Sounds/`|Source artwork/recording rights are unconfirmed. Four procedural rain textures and a hand-defined two-triangle plane replace the required visuals at compatible paths. No original audio is included.|
|Storm cloud base and instance|The production material started as a duplicate of an engine graph. Include the project's custom lighting expression as HLSL, not the duplicated graph. The public cloud instance references an engine-installed parent; it does **not** reproduce the original cloud flash shader until the expression is integrated.|
|Character templates, motion samples, production footsteps|The public character package is an empty compatibility function on a Character, not the original pawn. The original notify, plus readable project-specific `PlayWetFootstep` and `UpdateWalkSprint` node graphs, are included. The four UDS puddle samples referenced in the graph export are not files in this repository.|
|Courtyard-specific wet material variants, vendor-derived material parents, torch art|Excluded where the upstream graph/art provenance or separation from commercial content was unclear. Original wetness, lens, curtain, decal, fog and roof material logic remains inspectable.|
|Private editor settings, service credentials, local Python config, recovery copies, caches, generated logs|Not release inputs. Public config is minimal and does not enable the Android file server.|

String references, plugin dependencies and runtime lookups are not a legal rights audit or a completeness proof. This is a source-review edition, not a replacement for the production art libraries.
