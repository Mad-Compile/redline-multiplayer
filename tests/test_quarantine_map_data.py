from redline.gameplay.quarantine_map_data import (
    load_quarantine_facility,
    validate_quarantine_facility,
)


def test_quarantine_map_preserves_all_30_source_rooms():
    layout = load_quarantine_facility()
    assert len(layout["rooms"]) == 30
    assert layout["width"] == 4358.8
    assert layout["height"] == 2557.2


def test_quarantine_map_keeps_dead_wall_survivor_bands_in_source_order():
    layout = load_quarantine_facility()
    assert [band["zone"] for band in layout["bands"]] == [
        "dead", "dead", "wall", "survivor", "survivor", "survivor"
    ]


def test_quarantine_map_retains_source_objective_and_exit_markers():
    layout = load_quarantine_facility()
    flags = {flag for room in layout["rooms"] for flag in room["flags"]}
    assert {"zombie", "survivor", "loot", "objective", "exit"} <= flags


def test_quarantine_map_rejects_out_of_bounds_rooms():
    layout = load_quarantine_facility()
    layout["rooms"][0]["x"] = layout["width"] + 1
    try:
        validate_quarantine_facility(layout)
    except ValueError as exc:
        assert "outside source canvas" in str(exc)
    else:
        raise AssertionError("out-of-bounds room was accepted")


def test_quarantine_map_has_one_unique_supplied_image_per_room():
    layout = load_quarantine_facility()
    images = [room.get("source_asset") for room in layout["rooms"]]
    assert len(images) == 30
    assert all(images)
    assert len(set(images)) == 30
    assert layout["unassigned_archive_asset"].endswith(".png")
