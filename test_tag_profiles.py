"""Tests for Mapsforge tag profile XML files."""

import xml.etree.ElementTree as ET
from pathlib import Path


NS = {"mf": "http://mapsforge.org/tag-mapping"}


def _tag_values(path, key):
    tree = ET.parse(path)
    return {
        node.attrib["value"]
        for node in tree.findall(".//mf:osm-tag", NS)
        if node.attrib.get("key") == key
    }


def test_binavi_profile_includes_navigation_roads_and_waterways():
    values = _tag_values(Path("tag-binavi.xml"), "highway")
    waterways = _tag_values(Path("tag-binavi.xml"), "waterway")

    assert {"primary", "residential", "cycleway"} <= values
    assert {"canal", "dam", "drain", "river", "stream"} <= waterways


def test_binavi_transform_maps_unhandled_roads_into_included_classes():
    text = Path("tag-binavi-transform.xml").read_text(encoding="utf-8")

    assert "motorway -&gt; trunk" in text
    assert "footway -&gt; cycleway" in text
