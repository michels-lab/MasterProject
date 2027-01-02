#!/usr/bin/env python3
"""Read-only QuickCup case registry and campaign CSV coverage check.

Run from any working directory:
    python3 Analysis/analysis_tools/check_run_registry.py
    python3 Analysis/analysis_tools/check_run_registry.py --require-consolidated

No solver invocation, file writes or cleanup.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "RUN_CASE_REGISTRY.csv"
CASES_DIR = ROOT / "Sources/cases_controlled_buoyancy"
CAMPAIGN = ROOT / "Analysis/analysis_results" / "full_campaign_audit" / "case_metrics.csv"

VALID_STATES = {"PREPARED_NOT_RUN", "RUNNING", "FAILED", "RUN_VERIFIED",
                "EVIDENCE_PUSHED", "RUN_FAILED_PRESERVED",
                "RUN_COMPLETE_REPORTED", "FINAL_STATUS_UNVERIFIED"}
VALID_ANALYSIS = {"NOT_ANALYZED", "ANALYSIS_VERIFIED",
                  "PRELIMINARY_COMPARISON", "AUDIT_MANIFEST_VERIFIED",
                  "AUDIT_PENDING", "AUDIT_REPORTED_MANIFEST_PENDING"}
EXTERNAL_RUN_GROUPS = {"ADAPTIVE_200S_LAPTOP", "FIXED_200S_LAPTOP", "FIXED_200S_LAB"}


def external_run_names(registry: list[dict[str, str]]) -> set[str]:
    """Campaign rows identify external executions, not local case directories."""
    return {row["case"].strip() for row in registry
            if row.get("group", "").strip() in EXTERNAL_RUN_GROUPS
            and row.get("case", "").strip()}

VALID_COVERAGE = {"YES", "NO"}


def csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise ValueError(f"Missing CSV: {path.relative_to(ROOT)}")
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def existing_registry_case_dirs(
    registry: list[dict[str, str]], controlled_dir: Path, three_d_dir: Path
) -> set[str]:
    """Find real case folders; registered 3D pilot categories use cases_3d."""
    found = {p.name for p in controlled_dir.iterdir() if p.is_dir()} if controlled_dir.is_dir() else set()
    for row in registry:
        group = row.get("group", "").strip()
        name = row.get("case", "").strip()
        if group.startswith("THREE_D_") and name and (three_d_dir / name).is_dir():
            found.add(name)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--require-consolidated",
        action="store_true",
        help="Fail when any fully verified case is absent from the historical campaign CSV.",
    )
    args = parser.parse_args()
    try:
        registry = csv_rows(REGISTRY)
        campaign = csv_rows(CAMPAIGN)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 2

    errors: list[str] = []
    info: list[str] = []
    names = [row.get("case", "").strip() for row in registry]
    audited = [row.get("case", "").strip() for row in campaign]
    if not names or not audited or not all(names) or not all(audited):
        errors.append("Registry or campaign CSV has missing/empty case rows.")
    if len(names) != len(set(names)):
        errors.append("Duplicate case names in RUN_CASE_REGISTRY.csv.")
    if len(audited) != len(set(audited)):
        errors.append("Duplicate case names in case_metrics.csv.")
    case_set = set(names)
    audit_set = set(audited)
    # The historical campaign includes the legacy controlled 2D cases.
    # All EXPLICITLY registered THREE_D_* categories (restart, topology,
    # curvilinear blockMesh, STEP/Gmsh) live under Sources/cases_3d/, not only the
    # first 3D clean-restart pilot. Never auto-register unlisted experiments
    # or upgrade a registered 3D mesh to a RUN_VERIFIED CFD result.
    disk_set = existing_registry_case_dirs(registry, CASES_DIR, ROOT / "Sources/cases_3d")
    unregistered = sorted(disk_set - case_set)
    external = external_run_names(registry)
    absent_dirs = sorted(case_set - disk_set - external)
    unregistered_csv = sorted(audit_set - case_set)
    if unregistered:
        errors.append("Case directories not in registry: " + ", ".join(unregistered))
    if absent_dirs:
        errors.append("Registry entries without case directories: " + ", ".join(absent_dirs))
    if unregistered_csv:
        errors.append("Audited cases missing from registry: " + ", ".join(unregistered_csv))

    verified: list[str] = []
    not_fully_verified: list[str] = []
    for row in registry:
        name = row.get("case", "").strip()
        state = row.get("run_status", "").strip()
        analysis = row.get("analysis_status", "").strip()
        coverage = row.get("in_full_campaign_audit", "").strip()
        if state not in VALID_STATES or analysis not in VALID_ANALYSIS or coverage not in VALID_COVERAGE:
            errors.append(f"{name}: invalid state/analysis/coverage field.")
        present = name in audit_set
        if (coverage == "YES") != present:
            errors.append(f"{name}: registry campaign-coverage flag disagrees with case_metrics.csv.")
        if state == "RUN_VERIFIED" and analysis == "ANALYSIS_VERIFIED":
            verified.append(name)
        else:
            not_fully_verified.append(name)
            if present:
                errors.append(f"{name}: not fully verified but included in campaign CSV.")
        evidence = row.get("evidence_file", "").strip()
        if evidence and not (ROOT / evidence).is_file():
            errors.append(f"{name}: evidence file not found: {evidence}")

    outside = sorted(set(verified) - audit_set)
    info.append(f"Case directories: {len(disk_set)}; registered: {len(names)}; fully verified for historical analysis: {len(verified)}.")
    info.append(f"External execution rows (no local directory required): {len(external)}. Manifest evidence is not physical validation.")
    info.append(f"Campaign CSV rows: {len(audited)}; verified cases absent from CSV: {len(outside)}.")
    if outside:
        info.append("Verified but outside historical campaign: " + ", ".join(outside))
    if not_fully_verified:
        info.append("Not fully verified for historical analysis: " + ", ".join(sorted(not_fully_verified)))
    for line in info:
        print(line)
    for line in errors:
        print("ERROR:", line)
    if args.require_consolidated and outside:
        print("ERROR: Strict full consolidation failed; missing verified cases:", ", ".join(outside))
        return 1
    if errors:
        return 1
    if outside:
        print("WARNING: Campaign CSV is a historical subset, not a full all-case consolidation.")
    else:
        print("PASS: Registry, case directories and campaign CSV coverage are consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
