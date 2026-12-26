# Lessons from X bookmarks and likes (2026-12-14)

Read on 2026-12-14 from the user's X bookmarks (365 posts) and likes (446 posts), filtered for 3D, rendering,
mapping, simulation and data-center layout. About 25 were relevant. Posts are summarised, not quoted.

## What the posts point at, and what was done

| Idea (source post) | Applied here | Status |
|---|---|---|
| Panoramic terrain maps with imagery draped on them (Milos, forge3d) | Sentinel-2 frames already in `data/site-records.json` now sit under the noise map, with a date picker and an opacity slider (`tools/sat_overlay.py` -> `data/sat-overlay.js`) | Done |
| Drainage and profile views drawn along any line (Travis Senter) | "Level against distance from the fence": one line per side, the limit, and where each side drops under it | Done |
| GIS scenes with stacked custom WebGL layers (Despierre Corporon, ArcGIS) | Layer switches on the noise map: satellite, noise colours, limit line, roads and woods, buildings and walls, sources, homes, listening points, reported places; `?layers=` in the URL | Done |
| Drone and satellite counts of modular units on slabs, matched to shipping records (Hunterbrook, Lordstown OH) | Imagery frames are dated; counting yard equipment from them would check the twins' generator and cooler counts | Backlog |
| 400 MW modular campus built in six months (Fluidstack / Blackbird) | A modular-campus twin: repeated blocks let the layout studies below be tried at campus scale | Backlog |
| One click from a LiDAR or SLAM scan to a 3D model (Moving Atoms); LiDAR finds in NASA data (Miotti) | USGS 3DEP lidar for real sites would give terrain and building heights for the barrier terms | Backlog |
| Describe a factory in one line and get a simulation (Saifoulline); a 3D engine aimed at agents (Parikh); a Blender animation skill (teardown) | `tools/blender_render.py` already renders stills and fly-throughs; a layout-variant fly-through per twin is the next use | Backlog |
| 1280x1024 thermal drones (Jason H. Lu) | Thermal imagery would locate running chillers and generators on real sites | Idea only |

## Layouts that move the noise

Built on 2026-12-14 as a "Layout" choice on the noise page and in the 3D viewer's noise panel, one at a time, each
combined with the mitigations (`LAYOUTS` in `tools/noise.py`):

- **Plant on the far side** (`far`): generators, coolers and transformers on the home side of the building's centre
  line are mirrored to the other side, so the hall stands between them and the nearest home. The other side gets louder.
- **Halls outside, plant inside** (`inner`): the building outline is kept, the halls become a ring around a central
  yard open to the sky, and the ground-level plant sits on an even grid in the yard (+3 dB for reflections below the
  roofline). Roof units stay on the roof. Where the yard is too small for the plant, the description says so.
- **Courtyard for the generators** (`courtyard`, reference designs only): the existing one-yard version, now a layout.

Reference designs compute every layout with every combination of mitigations. Real sites take hours per case, so a
moved layout there is computed alone and with all mitigations together; the page snaps other choices to the nearer one.

Still to do: generator exhaust direction (needs a directivity term), a separate on-site generation block behind its own
berm, and moving the parts in the 3D model to match the chosen layout (today only the noise colours change).
