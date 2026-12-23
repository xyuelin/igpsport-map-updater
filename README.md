# BiNavi Map Compiler

Compile the main visual map in an extracted official BiNavi package from
OpenStreetMap data. The generated Mapsforge map replaces only the parseable
country map in `Maps/`; the other `Maps/` files and `Router/` files are copied
unchanged into the output ZIP.

**Limitations:** contour/elevation maps and routing files are not compiled.
Generated maps are experimental and unofficial. Back up your device's maps
before installing an update.

## Requirements

- Python 3.12+ and [uv](https://docs.astral.sh/uv/)
- JDK 17+ (the compiler builds a small Mapsforge writer overlay on first run)
- Git
- Internet access and several GB of free disk space
- Linux with Bash

Osmosis and the Mapsforge writer are downloaded on the first build. The
version-pinned Mapsforge 0.27.0 sources are patched and compiled with `javac`;
the resulting classes are cached in the Osmosis installation. The build also
needs `curl`, `unzip`, and `bc`.

## Build a BiNavi package

Extract the official BiNavi ZIP, then run the compiler with the extracted
package directory (the directory containing `Maps/` and `Router/`):

```bash
uv sync
uv run python build_binavi_package.py path/to/extracted-binavi-package
```

The command generates the replacement main `.map` in `output/`; it does not
create a ZIP. Use `--dry-run` to print the map-generation command without
executing it. To package the generated map with the original BiNavi files,
run `uv run python package_binavi.py path/to/extracted-binavi-package`
separately.

Mapsforge's original `threads` option only parallelizes part of way geometry
preprocessing. This build also processes map tiles concurrently and writes
their data and indexes back in the original tile order, so the result remains
one complete `.map` file. Set `MAP_WRITER_THREADS` to control the worker count;
for example, `MAP_WRITER_THREADS=8`. Higher values use more memory for
per-worker tile buffers, so increase gradually and benchmark on the target
server.

The Docker image can provide the Linux map-generation environment:

```bash
docker build -t binavi-map-compiler .
./docker-run.sh path/to/extracted-binavi-package
```

The Docker helper mounts the input package and the `download/`, `tmp/`,
`output/`, and `packages/` working directories.

## Build stages

1. Read the original country's main map filename from `Maps/`.
2. Derive its tile bounds and select OpenStreetMap PBF and polygon sources
   from Geofabrik.
3. Filter and compile the source data into a Mapsforge `.map` file.
4. Package the generated map with the unchanged official router and auxiliary
   map files, a manifest, and the BiNavi installation README.

The compiler uses `tag-binavi.xml` and `tag-binavi-transform.xml` for its
included OSM features. Build artifacts and downloads are kept in the local
`download/`, `tmp/`, `output/`, and `packages/` directories.

## Attribution

Generated map data is © OpenStreetMap contributors and available under the
ODbL: https://www.openstreetmap.org/copyright

Distribution attribution and usage notes are in
[`ATTRIBUTION.md`](ATTRIBUTION.md). These experimental maps are not produced,
reviewed, endorsed, or supported by iGPSPORT.
