# Attribution and Map Distribution

This repository contains tooling for compiling BiNavi Mapsforge `.map` files from OpenStreetMap data. Generated map files are not stored in Git by default because they are large binary artifacts and are derived from third-party map data.

## Third-Party Build Source

The parallel tile-writer patch in `patches/mapsforge/` modifies Mapsforge 0.27.0
source code, which is distributed under the Apache License 2.0. The build
downloads the upstream source from
https://github.com/mapsforge/mapsforge/tree/0.27.0 and compiles only the
patched writer classes at runtime. The patch is provided under the same
license.

## Required Attribution

If you publish generated maps, include this attribution with the release, download page, or other distribution location:

```text
Map data copyright OpenStreetMap contributors.
OpenStreetMap data is available under the Open Database License (ODbL):
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/
```

Also include this project-specific notice:

```text
These files are unofficial community-generated BiNavi maps.
They are not produced, reviewed, endorsed, or supported by iGPSPORT.
```

## Recommended Sharing Notes

When sharing generated `.map` files through Google Drive, GitHub Releases, or another download location, include enough information for users to understand and reproduce the artifacts:

```text
Unofficial BiNavi Mapsforge maps generated with:
- Repository: https://github.com/xyuelin/igpsport-map-updater
- Generator commit: <commit-hash>
- Source data: OpenStreetMap via Geofabrik
- Source date: <YYMMDD or YYYY-MM-DD from the generated filenames/log output>
- Original iGPSPORT map set: <country/region/device source, if known>

Attribution:
Map data copyright OpenStreetMap contributors.
OpenStreetMap data is available under the Open Database License (ODbL):
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/

Disclaimer:
These files are unofficial community-generated BiNavi maps.
They are not produced, reviewed, endorsed, or supported by iGPSPORT.
Use at your own risk and keep a backup of your original device maps.
```

## Sharing Guidance

- Prefer Google Drive, GitHub Releases, or another artifact/download location for generated `.map` files.
- Do not commit generated maps to normal Git history.
- Keep the matching source inputs reproducible: generator commit, original map filenames, generated `maps.csv`, and OpenStreetMap source date.
- Put the BiNavi README next to shared map files.
- Include the BiNavi README in each ZIP if users may download ZIP files individually.
- If you modify the process or combine data sources, document that in the sharing notes.

This is practical project guidance, not legal advice. If you publish generated maps at scale or commercially, review the ODbL terms directly.
