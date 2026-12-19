"""Source-derived data loader for the user's 30-room Quarantine Facility map.

This is kept separate from the existing 39-location MAP 01 dataset. The source
HTML provides room artwork and canvas coordinates, but does not define reliable
doorway/corridor connectivity; do not infer walkable paths from room rectangles.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_LAYOUT_PATH = Path(__file__).resolve().parents[2] / "assets" / "maps" / "quarantine_facility_30.json"
_ALLOWED_ZONES = {"dead", "wall", "survivor"}
_ALLOWED_FLAGS = {"zombie", "survivor", "loot", "objective", "exit"}


@lru_cache(maxsize=1)
def load_quarantine_facility() -> dict:
    """Load and validate the exact 30-room user-authored layout."""
    with _LAYOUT_PATH.open("r", encoding="utf-8") as source:
        layout = json.load(source)
    validate_quarantine_facility(layout)
    return layout


def validate_quarantine_facility(layout: dict) -> None:
    if layout.get("source") != "Quarantine Facility Map.html":
        raise ValueError("Unexpected quarantine map source")
    width, height = layout.get("width"), layout.get("height")
    if not isinstance(width, (int, float)) or not isinstance(height, (int, float)):
        raise ValueError("Map dimensions must be numeric")
    if width <= 0 or height <= 0:
        raise ValueError("Map dimensions must be positive")

    rooms = layout.get("rooms")
    if not isinstance(rooms, list) or len(rooms) != 30:
        raise ValueError("Quarantine Facility map must contain exactly 30 rooms")
    ids = set()
    for room in rooms:
        room_id = room.get("id")
        if room_id in ids:
            raise ValueError(f"Duplicate room id: {room_id}")
        ids.add(room_id)
        if room.get("zone") not in _ALLOWED_ZONES:
            raise ValueError(f"Invalid zone for room {room_id}")
        x, y = room.get("x"), room.get("y")
        w, h = room.get("width"), room.get("height")
        if not all(isinstance(value, (int, float)) for value in (x, y, w, h)):
            raise ValueError(f"Non-numeric bounds for room {room_id}")
        if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > width or y + h > height:
            raise ValueError(f"Room outside source canvas: {room_id}")
        flags = set(room.get("flags", []))
        if not flags.issubset(_ALLOWED_FLAGS):
            raise ValueError(f"Unknown flags for room {room_id}: {flags - _ALLOWED_FLAGS}")

    bands = layout.get("bands")
    if not isinstance(bands, list) or len(bands) != 6:
        raise ValueError("Source layout must retain all six territory bands")
    if [band["zone"] for band in bands] != [
        "dead", "dead", "wall", "survivor", "survivor", "survivor"
    ]:
        raise ValueError("Territory bands no longer match the supplied layout")
