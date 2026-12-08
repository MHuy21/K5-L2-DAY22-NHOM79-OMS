import csv
import json
from pathlib import Path

import pytest

import oms_lab
from oms_lab.__main__ import _load_config
from oms_lab.submission import validate_submission
from oms_lab.xmlio import write_images_xml
from src import compare_double, verify_two_members

CONFIG = Path(oms_lab.__file__).resolve().parents[1] / "config/lab.yaml"
NAMES = [f"d22_wb{index:02}.jpg" for index in range(1, 21)]
POSE_NAMES = [NAMES[i - 1] for i in (1, 3, 4, 5, 8, 9, 13, 20)]


def person(bbox=(10, 10, 210, 410), seat="S3", **attrs):
    values = {"seat": seat, "age": "adult", "belt": "unknown", "can_review": "false", **attrs}
    return {"label": "person", "bbox": list(bbox), "attributes": values}


def skeleton(shift=None, seat="S3"):
    points = [{"id": i, "x": 20.0 + i, "y": 30.0 + i, "state": "visible"} for i in range(1, 18)]
    for point_id, dx in (shift or {}).items():
        points[point_id - 1]["x"] += dx
    return {"label": "person", "points": points, "attributes": {"seat": seat}}


def write_xml(path, names, boxes=None, poses=None):
    images = [
        {"name": n, "width": 960, "height": 640, "boxes": (boxes or {}).get(n, []), "poses": (poses or {}).get(n, [])}
        for n in names
    ]
    write_images_xml(images, path)


def write_manifest(path):
    rows = [
        {"file_name": n, "image_uid": f"uid{i}", "width": 960, "height": 640,
         "split": "work", "pose_required": n in POSE_NAMES}
        for i, n in enumerate(NAMES)
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def run_compare(tmp_path):
    write_manifest(tmp_path / "images.jsonl")
    code = compare_double.main([
        "--first", str(tmp_path / "first"), "--second", str(tmp_path / "second"),
        "--manifest", str(tmp_path / "images.jsonl"), "--out", str(tmp_path / "out"),
        "--config", str(CONFIG),
    ])
    if code:
        return code, []
    with (tmp_path / "out/disagreements.csv").open(encoding="utf-8", newline="") as stream:
        return code, list(csv.DictReader(stream))


def test_identical_passes_have_no_disagreement(tmp_path):
    image = NAMES[7]
    for side in ("first", "second"):
        write_xml(tmp_path / side / "oms.xml", [image], boxes={image: [person()]})
        write_xml(tmp_path / side / "pose.xml", [image], poses={image: [skeleton()]})
    assert run_compare(tmp_path) == (0, [])


def test_reports_attribute_loose_box_and_missing_box(tmp_path):
    image = NAMES[10]
    write_xml(tmp_path / "first/oms.xml", [image], boxes={image: [person(), person((500, 10, 700, 400), seat="S5")]})
    write_xml(tmp_path / "second/oms2_A.xml", [image], boxes={image: [person((10, 10, 210, 340), belt="fastened")]})
    code, rows = run_compare(tmp_path)
    assert code == 0
    assert [row["issue"] for row in rows] == ["box_belt_differs", "box_iou_low", "box_only_in_first"]
    assert rows[2]["seat"] == "S5"


def test_pose_only_image_is_not_compared_for_boxes(tmp_path):
    boxed, posed = NAMES[7], NAMES[19]
    write_xml(tmp_path / "first/oms.xml", [boxed, posed], boxes={boxed: [person()], posed: [person()]})
    write_xml(tmp_path / "first/pose.xml", [posed], poses={posed: [skeleton()]})
    write_xml(tmp_path / "second/oms2_B.xml", [boxed], boxes={boxed: [person()]})
    write_xml(tmp_path / "second/pose2_B.xml", [posed], poses={posed: [skeleton()]})
    assert run_compare(tmp_path) == (0, [])


def test_pose_points_beyond_tolerance_are_listed(tmp_path):
    image = NAMES[12]
    write_xml(tmp_path / "first/pose.xml", [image], poses={image: [skeleton(), skeleton(seat="S5")]})
    write_xml(tmp_path / "second/pose2_B.xml", [image], poses={image: [skeleton({10: 12, 11: 3})]})
    code, rows = run_compare(tmp_path)
    assert code == 0
    assert [(row["issue"], row["detail"]) for row in rows] == [
        ("pose_points_differ", "10:12px"), ("pose_only_in_first", ""),
    ]


def test_rejects_unknown_file_name(tmp_path):
    write_xml(tmp_path / "first/oms.xml", [NAMES[0]])
    write_xml(tmp_path / "second/annotations.xml", [NAMES[0]])
    assert run_compare(tmp_path)[0] == 2


def make_submission(root, members):
    write_manifest(root / "qc/pack_manifest.jsonl")
    for stage in ("before", "after"):
        write_xml(root / f"exports/{stage}/oms.xml", NAMES, boxes={n: [person()] for n in POSE_NAMES})
        write_xml(root / f"exports/{stage}/pose.xml", POSE_NAMES, poses={n: [skeleton()] for n in POSE_NAMES})
    form = "item,question,answer,evidence,reviewer\n" + "".join(f"{i},q,yes,img,r\n" for i in range(1, 9))
    (root / "qc/qc_form.csv").write_text(form, encoding="utf-8")
    (root / "qc/review_log.csv").write_text("image,issue,status,reason,reviewer\n", encoding="utf-8")
    (root / "report/team").mkdir(parents=True)
    (root / "report/team/group_report.md").write_text("report", encoding="utf-8")
    table = "## Thành viên\n\n| STT | Họ tên | MSSV | Vai trò |\n|---:|---|---|---|\n"
    for index in range(1, members + 1):
        table += f"| {index} | Ten {index} | 2A{index} | work |\n"
        (root / f"report/team/2A{index}_Ten.md").write_text("mine", encoding="utf-8")
    (root / "TEAM.md").write_text(table, encoding="utf-8")


def test_two_member_submission_passes_where_official_check_stops(tmp_path):
    make_submission(tmp_path, 2)
    config = _load_config(str(CONFIG))
    with pytest.raises(ValueError, match="4 or 5 members"):
        validate_submission(tmp_path, config["_seat_map"], config["_thresholds"])
    assert verify_two_members.validate(tmp_path, config["_seat_map"], config["_thresholds"])
    # the official rule is restored afterwards
    with pytest.raises(ValueError, match="4 or 5 members"):
        validate_submission(tmp_path, config["_seat_map"], config["_thresholds"])


def test_two_member_check_still_runs_later_checks(tmp_path):
    make_submission(tmp_path, 2)
    (tmp_path / "qc/qc_form.csv").write_text("item,question,answer,evidence,reviewer\n", encoding="utf-8")
    assert verify_two_members.main(["--root", str(tmp_path), "--config", str(CONFIG)]) == 2


def test_two_member_check_rejects_other_team_sizes(tmp_path):
    make_submission(tmp_path, 3)
    assert verify_two_members.main(["--root", str(tmp_path), "--config", str(CONFIG)]) == 2
