# Release checks

- Live Unreal MCP enumerated `/Game` in the production editor and inspected asset types and direct references for 122 candidates, including the production map. Original placement/settings of 14 weather-related actors were recorded separately. The production project was not saved by the export.
- UE 5.8 commandlet created a new map then reopened it in a separate process. 44 public map/asset packages were registered; all 43 non-map assets returned objects on load. The map returned 15 editor actors.
- Final unattended check: **0 errors, 26 warnings** (missing node GUID on existing Blueprint comments). This was a NullRHI inspection, **not** a rendered PIE, audio, shader compilation, cook, or packaged-build test.
- 34 binary assets are byte-identical to originals. The roof parameter collection is calibrated for the review canopy; substitute packages are identified individually in the manifest.
- 8 unresolved project package names, all sound waves; see the dependency report. Soft links and runtime feature differences are documented separately.
