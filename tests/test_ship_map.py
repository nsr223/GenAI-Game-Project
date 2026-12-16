import re
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def test_ship_map_nodes_match_locations():
    locations = yaml.safe_load(
        (ROOT / "data/locations.yaml").read_text(encoding="utf-8")
    )["locations"]
    map_source = (ROOT / "frontend/static/map.js").read_text(encoding="utf-8")
    node_table = map_source.split("export const SHIP_MAP_NODES = {", 1)[1].split("\n};", 1)[0]
    node_ids = set(re.findall(r"^\s+(\w+):", node_table, re.MULTILINE))

    assert node_ids == set(locations)
