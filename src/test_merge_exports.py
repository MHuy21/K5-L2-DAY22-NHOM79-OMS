from oms_lab.normalize import load_manifest_by_name, normalize_xml
from src import merge_exports
from src.test_compare_double import NAMES, POSE_NAMES, person, skeleton, write_manifest, write_xml


def run(tmp_path, out_name, parts):
    write_manifest(tmp_path / "manifest.jsonl")
    return merge_exports.main([
        *map(str, parts), "--out", str(tmp_path / "out" / out_name), "--manifest", str(tmp_path / "manifest.jsonl"),
    ])


def two_halves(tmp_path):
    write_xml(tmp_path / "a.xml", NAMES[:10], boxes={NAMES[0]: [person(belt="fastened")]})
    write_xml(tmp_path / "b.xml", NAMES[10:], boxes={NAMES[19]: [person(seat="S5")]})
    return [tmp_path / "b.xml", tmp_path / "a.xml"]


def test_merges_in_name_order_without_meta_and_keeps_attributes(tmp_path):
    parts = two_halves(tmp_path)
    text = parts[0].read_text(encoding="utf-8")
    parts[0].write_text(text.replace("<annotations>", "<annotations><meta><owner>someone</owner></meta>"), "utf-8")
    assert run(tmp_path, "oms.xml", parts) == 0
    merged = tmp_path / "out/oms.xml"
    assert "someone" not in merged.read_text(encoding="utf-8")
    payload = normalize_xml(merged, load_manifest_by_name(tmp_path / "manifest.jsonl"), reject_metadata=True)
    assert [row["file_name"] for row in payload["images"]] == NAMES
    assert [(box["seat"], box["belt"]) for box in payload["boxes"]] == [("S3", "fastened"), ("S5", "unknown")]


def test_merges_pose_parts_and_keeps_skeletons(tmp_path):
    for part, names in (("a.xml", POSE_NAMES[:4]), ("b.xml", POSE_NAMES[4:])):
        write_xml(tmp_path / part, names, poses={names[0]: [skeleton()]})
    assert run(tmp_path, "pose.xml", [tmp_path / "a.xml", tmp_path / "b.xml"]) == 0
    payload = normalize_xml(tmp_path / "out/pose.xml", load_manifest_by_name(tmp_path / "manifest.jsonl"))
    assert len(payload["images"]) == 8
    assert [len(pose["points"]) for pose in payload["poses"]] == [17, 17]


def test_rejects_missing_duplicate_and_wrong_kind(tmp_path):
    parts = two_halves(tmp_path)
    assert run(tmp_path, "oms.xml", parts[:1]) == 2
    assert run(tmp_path, "oms.xml", [*parts, parts[0]]) == 2
    write_xml(tmp_path / "a.xml", NAMES[:10], poses={NAMES[0]: [skeleton()]})
    assert run(tmp_path, "oms.xml", parts) == 2
    assert not (tmp_path / "out/oms.xml").exists()
