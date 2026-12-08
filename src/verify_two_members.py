"""Run the official submission checks for a coach-approved team of two.

``python -m oms_lab verify-submission`` requires 4-5 members and stops there, before it
looks at the QC form, the review log or the XML files. This script swaps only that
member-count rule and then calls the unchanged ``validate_submission``.

    python -m src.verify_two_members
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from oms_lab import submission
from oms_lab.__main__ import _load_config

TEAM_SIZE = 2


def check_two_member_reports(root: Path) -> None:
    """Same roster and report rules as ``submission._check_reports``, for two members."""
    team = (root / "TEAM.md").read_text(encoding="utf-8-sig")
    section = team.partition("## Thành viên")[2].split("\n## ", 1)[0]
    roster = []
    for line in section.splitlines():
        columns = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(columns) == 4 and columns[0].isdigit() and columns[2]:
            if not columns[1] or not columns[3]:
                raise ValueError(f"TEAM.md: member {columns[2]} needs a name and assigned work")
            roster.append(columns[2].casefold())
    if len(roster) != TEAM_SIZE or len(roster) != len(set(roster)):
        raise ValueError(f"TEAM.md: list {TEAM_SIZE} members with distinct MSSVs")
    reports = [
        path for path in (root / "report/team").glob("*.md")
        if submission.is_individual_report(path.relative_to(root).as_posix())
    ]
    ids = {path.stem.split("_", 1)[0].casefold() for path in reports}
    if ids != set(roster) or len(ids) != len(reports):
        raise ValueError("report/team: submit exactly one individual report for each MSSV in TEAM.md")
    for path in reports:
        if not path.read_text(encoding="utf-8-sig").strip():
            raise ValueError(f"empty individual report: {path.name}")


def validate(root: Path, seat_map: dict, thresholds: dict) -> list[dict]:
    original = submission._check_reports
    submission._check_reports = check_two_member_reports
    try:
        return submission.validate_submission(root, seat_map, thresholds)
    finally:
        submission._check_reports = original


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="verify_two_members", description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".")
    parser.add_argument("--config", default="config/lab.yaml")
    args = parser.parse_args(argv)
    try:
        config = _load_config(args.config)
        validate(Path(args.root), config["_seat_map"], config["_thresholds"])
    except (OSError, ValueError, KeyError) as exc:
        print(f"invalid submission: {exc}", file=sys.stderr)
        return 2
    print("Submission checks OK for a team of 2. Pose coverage, QC evidence and reports need review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
