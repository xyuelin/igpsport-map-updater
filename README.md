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
- Java 17+
- Internet access and several GB of free disk space
- Windows PowerShell, or Bash on Linux/macOS

Osmosis and the Mapsforge writer are downloaded on the first build. Linux and
macOS also need `curl`, `unzip`, and `bc`.

## Build a BiNavi package

Extract the official BiNavi ZIP, then run the compiler with the extracted
package directory (the directory containing `Maps/` and `Router/`):

```bash
uv sync
uv run python build_binavi_package.py path/to/extracted-binavi-package
```

PowerShell:

```powershell
uv sync
uv run python build_binavi_package.py path\to\extracted-binavi-package
```

The compiler generates the main map and writes a ZIP to `packages/`. Use
`--dry-run` to print the map-generation and packaging commands without
executing them. Optional `--label`, `--name`, `--package-dir`, and
`--output-dir` arguments customize the package.

On Linux/macOS, the Docker image can provide Java and the map-generation
environment:

```bash
docker build -t binavi-map-compiler .
./docker-run.sh path/to/extracted-binavi-package
```

Windows Docker Desktop:

```powershell
docker build -t binavi-map-compiler .
.\docker-run.ps1 path\to\extracted-binavi-package
```

The Docker helpers mount the input package and the `download/`, `tmp/`,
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
