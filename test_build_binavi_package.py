"""Tests for build_binavi_package.py."""

from argparse import Namespace
import os
from pathlib import Path
import subprocess
import sys

from build_mapsforge_parallel import install_overlay
from igpsport_map_updater.build_binavi_package import run_command, workflow_commands


def _write(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"data")


def test_workflow_commands_use_linux_entry_point_and_packager(tmp_path):
    base = tmp_path / "IT00"
    _write(base / "Maps" / "IT000026022039Y27X07X0A5.map")
    _write(base / "Router" / "IT0000N.rtd")
    args = Namespace(
        base_dir=base,
        package_dir="packages",
        output_dir="output",
        name=None,
        label=None,
    )

    commands = workflow_commands(args)

    assert commands[0] == ["bash", "run.sh", str(base / "Maps"), "--resume"]
    assert commands[1][1] == "package_binavi.py"
    assert commands[1][2] == str(base)
    assert commands[1][-2:] == ["--label", "Italy"]


def test_workflow_commands_allow_name_override(tmp_path):
    base = tmp_path / "IT00"
    _write(base / "Maps" / "IT000026022039Y27X07X0A5.map")
    _write(base / "Router" / "IT0000N.rtd")
    args = Namespace(
        base_dir=base,
        package_dir="dist",
        output_dir="custom-output",
        name="BiNavi-Italy.zip",
        label=None,
    )

    commands = workflow_commands(args)

    assert "--output-dir" in commands[1]
    assert "custom-output" in commands[1]
    assert commands[1][-2:] == ["--name", "BiNavi-Italy.zip"]


def test_run_command_passes_current_environment_and_python(monkeypatch):
    captured = {}

    def fake_run(command, check, env):
        captured["command"] = command
        captured["check"] = check
        captured["env"] = env

    monkeypatch.setenv("MAP_WRITER_THREADS", "2")
    monkeypatch.setattr(subprocess, "run", fake_run)

    run_command(["bash", "run.sh"])

    assert captured["check"] is True
    assert captured["env"]["MAP_WRITER_THREADS"] == "2"
    assert captured["env"]["PYTHON"] == sys.executable
    assert captured["env"]["PATH"] == os.environ["PATH"]


def test_install_overlay_copies_from_temp_and_replaces_existing_target(tmp_path):
    source = tmp_path / "build" / "classes"
    target = tmp_path / "osmosis" / "lib" / "mapsforge-parallel-classes"
    source.mkdir(parents=True)
    target.mkdir(parents=True)
    (source / "MapFileWriter.class").write_bytes(b"patched")
    (target / "old.class").write_bytes(b"old")

    install_overlay(source, target)

    assert (source / "MapFileWriter.class").read_bytes() == b"patched"
    assert (target / "MapFileWriter.class").read_bytes() == b"patched"
    assert not (target / "old.class").exists()
