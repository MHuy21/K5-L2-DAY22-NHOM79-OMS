"""Merge each member's CVAT export into one submission XML.

Each member labels their own images in their own CVAT, then exports "CVAT for images 1.1".

    python -m src.merge_exports --out exports/before/oms.xml work/parts/oms_A.xml work/parts/oms_B.xml
    python -m src.merge_exports --out exports/before/pose.xml work/parts/pose_A.xml work/parts/pose_B.xml

The output name decides what is expected: ``oms.xml`` needs all work images and no skeleton,
``pose.xml`` needs the pose images and no box. Annotations are copied unchanged. CVAT
``<meta>`` (account names) is left out.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

from oms_lab.normalize import load_manifest_by_name, normalize_xml
from oms_lab.xmlio import _read_cvat_root


def merge(parts: list[Path], manifest: dict[str, dict], kind: str) -> bytes:
    if kind == "oms":
        expected, forbidden = set(manifest), "skeleton"
    else:
        expected = {name for name, row in manifest.items() if row["pose_required"] is True}
        forbidden = "box"
    images = {}
    for path in parts:
        normalize_xml(path, manifest)  # rejects an image whose size differs from the manifest
        for image in _read_cvat_root(path).findall("image"):
            name = image.get("name")
            if name not in expected:
                raise ValueError(f"{path.name}: {name} is not expected in {kind}.xml")
            if name in images:
                raise ValueError(f"{path.name}: {name} already comes from another part")
            if image.find(forbidden) is not None:
                raise ValueError(f"{path.name}: {name} contains a {forbidden}, wrong task for {kind}.xml")
            images[name] = image
    missing = sorted(expected - set(images))
    if missing:
        raise ValueError(f"no part provides {missing}")
    root = Element("annotations")
    SubElement(root, "version").text = "1.1"
    for index, name in enumerate(sorted(images)):
        images[name].set("id", str(index))
        root.append(images[name])
    return tostring(root, encoding="utf-8", xml_declaration=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="merge_exports", description=__doc__.splitlines()[0])
    parser.add_argument("parts", nargs="+", help="CVAT exports to merge")
    parser.add_argument("--out", required=True, help="target oms.xml or pose.xml")
    parser.add_argument("--manifest", default="qc/pack_manifest.jsonl")
    args = parser.parse_args(argv)
    out = Path(args.out)
    try:
        if out.name not in {"oms.xml", "pose.xml"}:
            raise ValueError("--out must be named oms.xml or pose.xml")
        manifest = load_manifest_by_name(Path(args.manifest))
        if not manifest:
            raise ValueError(f"manifest is missing or empty: {args.manifest}")
        data = merge([Path(part) for part in args.parts], manifest, out.stem)
    except (OSError, ValueError, SyntaxError) as exc:
        print(f"invalid input: {exc}", file=sys.stderr)
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"merged {len(args.parts)} part(s) -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
