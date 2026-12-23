#!/usr/bin/env python3
"""Build the patched Mapsforge writer classes for an Osmosis installation."""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path


MAPSFORGE_VERSION = "0.27.0"
SOURCE_URL = (
    "https://github.com/mapsforge/mapsforge/archive/refs/tags/"
    f"{MAPSFORGE_VERSION}.zip"
)
PATCH_PATH = Path(__file__).resolve().parent / "patches/mapsforge/0.27.0-parallel-tile-writer.patch"
OVERLAY_NAME = "mapsforge-parallel-classes"


def run(command: list[str], *, cwd: Path | None = None) -> None:
    subprocess.run(command, cwd=cwd, check=True)


def install_overlay(source_dir: Path, target_dir: Path) -> None:
    with tempfile.TemporaryDirectory(prefix=f".{OVERLAY_NAME}-", dir=target_dir.parent) as staging:
        staging_dir = Path(staging)
        staged_overlay = staging_dir / "new"
        backup_overlay = staging_dir / "previous"
        shutil.copytree(source_dir, staged_overlay)

        if target_dir.exists():
            target_dir.replace(backup_overlay)
        try:
            staged_overlay.replace(target_dir)
        except OSError:
            if backup_overlay.exists() and not target_dir.exists():
                backup_overlay.replace(target_dir)
            raise


def build(osmosis_dir: Path, source_cache: Path) -> Path:
    lib_dir = osmosis_dir / "lib"
    writer_jar = lib_dir / f"mapsforge-map-writer-{MAPSFORGE_VERSION}-jar-with-dependencies.jar"
    if not writer_jar.is_file():
        raise FileNotFoundError(f"Mapsforge writer JAR not found: {writer_jar}")
    if not PATCH_PATH.is_file():
        raise FileNotFoundError(f"Mapsforge patch not found: {PATCH_PATH}")

    java_home = os.environ.get("JAVA_HOME")
    java_home_javac = (
        Path(java_home) / "bin" / ("javac.exe" if os.name == "nt" else "javac")
        if java_home
        else None
    )
    if java_home_javac is not None:
        javac = str(java_home_javac) if java_home_javac.is_file() else None
    else:
        javac = shutil.which("javac")
    git = shutil.which("git")
    if not javac:
        raise RuntimeError("A JDK is required to build the parallel writer (javac not found).")
    if not git:
        raise RuntimeError("Git is required to apply the pinned Mapsforge source patch.")

    patch_hash = hashlib.sha256(PATCH_PATH.read_bytes()).hexdigest()
    target_dir = lib_dir / OVERLAY_NAME
    stamp = target_dir / ".build-info"
    expected_stamp = (
        f"mapsforge={MAPSFORGE_VERSION}\n"
        f"target-java=17\n"
        f"patch-sha256={patch_hash}\n"
    )
    if stamp.is_file() and stamp.read_text(encoding="utf-8") == expected_stamp:
        print(f"Patched Mapsforge writer is up to date: {target_dir}")
        return target_dir

    source_cache.parent.mkdir(parents=True, exist_ok=True)
    if not source_cache.exists():
        print(f"Downloading Mapsforge {MAPSFORGE_VERSION} source...")
        request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "BiNavi-map-compiler"})
        temporary_archive = source_cache.with_name(f"{source_cache.name}.part")
        try:
            with urllib.request.urlopen(request, timeout=120) as response, temporary_archive.open("wb") as archive:
                shutil.copyfileobj(response, archive)
            temporary_archive.replace(source_cache)
        finally:
            temporary_archive.unlink(missing_ok=True)

    jar_files = sorted(lib_dir.glob("*.jar"))
    classpath = os.pathsep.join(str(path) for path in jar_files)
    source_paths = (
        "mapsforge-map-writer/src/main/java/org/mapsforge/map/writer/MapFileWriter.java",
        "mapsforge-map-writer/src/main/java/org/mapsforge/map/writer/HDTileBasedDataProcessor.java",
        "mapsforge-map-writer/src/main/java/org/mapsforge/map/writer/RAMTileBasedDataProcessor.java",
        "mapsforge-map-writer/src/main/java/org/mapsforge/map/writer/model/TDWay.java",
    )

    with tempfile.TemporaryDirectory(prefix="mapsforge-parallel-") as temporary:
        temporary_dir = Path(temporary)
        with zipfile.ZipFile(source_cache) as archive:
            base_dir = temporary_dir.resolve()
            if any(
                not (temporary_dir / member.filename).resolve().is_relative_to(base_dir)
                for member in archive.infolist()
            ):
                raise RuntimeError("Downloaded Mapsforge archive contains an invalid path.")
            archive.extractall(temporary_dir)
        source_roots = list(temporary_dir.glob("mapsforge-*"))
        if len(source_roots) != 1 or not source_roots[0].is_dir():
            raise RuntimeError("Downloaded Mapsforge source archive has an unexpected layout.")
        source_root = source_roots[0]

        run([git, "apply", "--unidiff-zero", "--check", str(PATCH_PATH)], cwd=source_root)
        run([git, "apply", "--unidiff-zero", str(PATCH_PATH)], cwd=source_root)

        output_dir = temporary_dir / "classes"
        output_dir.mkdir()
        run(
            [
                javac,
                "-encoding",
                "UTF-8",
                "--release",
                "17",
                "-cp",
                classpath,
                "-d",
                str(output_dir),
                *(str(source_root / path) for path in source_paths),
            ]
        )
        (output_dir / ".build-info").write_text(expected_stamp, encoding="utf-8")

        install_overlay(output_dir, target_dir)

    print(f"Built patched Mapsforge writer classes: {target_dir}")
    return target_dir


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--osmosis-dir", type=Path, required=True)
    parser.add_argument(
        "--source-cache",
        type=Path,
        default=Path(__file__).resolve().parent / "tmp/mapsforge-0.27.0-source.zip",
    )
    arguments = parser.parse_args()
    try:
        build(arguments.osmosis_dir.resolve(), arguments.source_cache.resolve())
    except (OSError, RuntimeError, subprocess.CalledProcessError, zipfile.BadZipFile) as error:
        print(f"ERROR: Could not build patched Mapsforge writer: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
