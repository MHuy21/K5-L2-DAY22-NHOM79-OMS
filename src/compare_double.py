"""List disagreements between two independent annotation passes, for the reviewer.

It does not decide who is right, and it cannot see objects that both passes missed.

    python -m src.compare_double --first exports/before --second work/double \
        --manifest work/images.jsonl --out reports/double

File names say what a pass covers: ``oms*.xml`` holds boxes, ``pose*.xml`` holds skeletons.
Only images present in the second pass are compared.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import yaml

from oms_lab.match import match_boxes
from oms_lab.normalize import load_manifest_by_name, normalize_xml
from oms_lab.pose_score import score_pose
from oms_lab.schema import iou_pass_threshold

COLUMNS = ("image", "issue", "seat", "detail", "first_id", "second_id")


def load_pass(source: Path, manifest: dict[str, dict]) -> dict:
    """Read every XML of one pass. Returns covered image names and annotations per kind."""
    files = sorted(source.rglob("*.xml")) if source.is_dir() else [source]
    if not files:
        raise ValueError(f"no XML in {source}")
    loaded = {kind: {"images": {}, "rows": defaultdict(list)} for kind in ("boxes", "poses")}
    for path in files:
        name = path.name.casefold()
        if name.startswith("oms"):
            kind = "boxes"
        elif name.startswith("pose"):
            kind = "poses"
        else:
            raise ValueError(f"{path.name}: rename to oms*.xml or pose*.xml")
        payload = normalize_xml(path, manifest)
        names = {}
        for image in payload["images"]:
            file_name = image["file_name"]
            if file_name not in manifest:
                raise ValueError(f"{path.name}: {file_name} is not in the manifest")
            if file_name in loaded[kind]["images"]:
                raise ValueError(f"{path.name}: {file_name} already appears in another {kind} file")
            loaded[kind]["images"][file_name] = path.name
            names[image["image_uid"]] = file_name
        for row in payload[kind]:
            loaded[kind]["rows"][names[row["image_uid"]]].append(row)
    return loaded


def _row(image: str, issue: str, seat, detail: str = "", first: str = "", second: str = "") -> dict:
    return dict(zip(COLUMNS, (image, issue, seat or "", detail, first, second)))


def diff_boxes(image: str, first: list[dict], second: list[dict], thresholds: dict) -> list[dict]:
    linked = match_boxes(first, second, min_iou=float(thresholds["association_iou"]))
    out = []
    for pair in linked["matches"]:
        a, b = pair["gold"], pair["pred"]
        ids = (a["annotation_uid"], b["annotation_uid"])
        for field in ("label", "seat", "age", "belt", "can_review", "occluded"):
            if a.get(field) != b.get(field):
                detail = f"first={a.get(field)} second={b.get(field)}"
                out.append(_row(image, f"box_{field}_differs", a.get("seat"), detail, *ids))
        bar = iou_pass_threshold(a["bbox"], thresholds)
        if bar is not None and pair["iou"] + 1e-9 < bar:
            out.append(_row(image, "box_iou_low", a.get("seat"), f"iou={pair['iou']:.2f} bar={bar:.2f}", *ids))
    for a in linked["unmatched_gold"]:
        out.append(_row(image, "box_only_in_first", a.get("seat"), a["label"], first=a["annotation_uid"]))
    for b in linked["unmatched_pred"]:
        out.append(_row(image, "box_only_in_second", b.get("seat"), b["label"], second=b["annotation_uid"]))
    return out


def _distance(a: dict, b: dict) -> float:
    """Mean point distance, used to pair two skeletons that share a seat."""
    other = {pt["id"]: pt for pt in b["points"]}
    gaps = [
        abs(pt["x"] - other[pt["id"]]["x"]) + abs(pt["y"] - other[pt["id"]]["y"])
        for pt in a["points"]
        if pt["x"] is not None and other.get(pt["id"], {}).get("x") is not None
    ]
    return sum(gaps) / len(gaps) if gaps else float("inf")


def _point_differences(a: dict, b: dict, thresholds: dict) -> list[str]:
    other = {pt["id"]: pt for pt in b["points"]}
    notes = []
    for pt in sorted(a["points"], key=lambda row: row["id"] or 0):
        match = other.get(pt["id"])
        if match is None:
            notes.append(f"{pt['id']}:missing")
            continue
        if pt["state"] != match["state"]:
            notes.append(f"{pt['id']}:{pt['state']}/{match['state']}")
        if pt["x"] is None or match["x"] is None:
            continue
        both_visible = pt["state"] == match["state"] == "visible"
        tolerance = thresholds["pose_visible_tol_px" if both_visible else "pose_occluded_tol_px"]
        gap = max(abs(pt["x"] - match["x"]), abs(pt["y"] - match["y"]))
        if gap > tolerance:
            notes.append(f"{pt['id']}:{gap:.0f}px")
    return notes


def diff_poses(image: str, first: list[dict], second: list[dict], thresholds: dict) -> tuple[list[dict], list[dict]]:
    """Pair skeletons by seat. Returns disagreement rows and per-pair scores."""
    out, scores = [], []
    free = list(second)
    for a in first:
        same_seat = [b for b in free if b["seat"] == a["seat"]]
        if not same_seat:
            out.append(_row(image, "pose_only_in_first", a["seat"], first=a["annotation_uid"]))
            continue
        b = min(same_seat, key=lambda candidate: _distance(a, candidate))
        free.remove(b)
        scores.append({"image": image, "seat": a["seat"], **score_pose(a["points"], b["points"], thresholds)})
        notes = _point_differences(a, b, thresholds)
        if notes:
            ids = (a["annotation_uid"], b["annotation_uid"])
            out.append(_row(image, "pose_points_differ", a["seat"], "; ".join(notes), *ids))
    for b in free:
        out.append(_row(image, "pose_only_in_second", b["seat"], second=b["annotation_uid"]))
    return out, scores


def compare(first: dict, second: dict, thresholds: dict) -> tuple[list[dict], dict]:
    rows, scores = [], []
    for kind in ("boxes", "poses"):
        missing = second[kind]["images"].keys() - first[kind]["images"].keys()
        if missing:
            raise ValueError(f"first pass has no {kind} for {sorted(missing)}")
        for image in sorted(second[kind]["images"]):
            a = first[kind]["rows"].get(image, [])
            b = second[kind]["rows"].get(image, [])
            if kind == "boxes":
                rows.extend(diff_boxes(image, a, b, thresholds))
            else:
                found, scored = diff_poses(image, a, b, thresholds)
                rows.extend(found)
                scores.extend(scored)
    summary = {
        "box_images": sorted(second["boxes"]["images"]),
        "pose_images": sorted(second["poses"]["images"]),
        "n_disagreements": len(rows),
        "pose_pairs": scores,
    }
    return rows, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="compare_double", description=__doc__.splitlines()[0])
    parser.add_argument("--first", required=True, help="folder with the first-pass oms.xml and pose.xml")
    parser.add_argument("--second", required=True, help="folder with the independent second-pass XML files")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--config", default="config/lab.yaml")
    args = parser.parse_args(argv)
    try:
        config = Path(args.config)
        lab = yaml.safe_load(config.read_text(encoding="utf-8"))
        thresholds_path = config.resolve().parent.parent / lab["thresholds"]
        thresholds = yaml.safe_load(thresholds_path.read_text(encoding="utf-8"))
        manifest = load_manifest_by_name(Path(args.manifest))
        if not manifest:
            raise ValueError(f"manifest is missing or empty: {args.manifest}")
        rows, summary = compare(
            load_pass(Path(args.first), manifest), load_pass(Path(args.second), manifest), thresholds,
        )
    except (OSError, ValueError, SyntaxError) as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        return 2
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "disagreements.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"compared boxes on {len(summary['box_images'])} images and poses on "
        f"{len(summary['pose_images'])} images: {len(rows)} disagreement(s) -> {out / 'disagreements.csv'}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
