#!/usr/bin/env python3
"""Aggregate the 251 per-route JILI public static capture reports; no network access."""
from __future__ import annotations
import json
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(".")
CAP = ROOT / "recovery" / "trial-captures"
STATUS = ROOT / "data" / "jili-recovery-status.json"
CATALOG = ROOT / "data" / "jili-catalog.json"
EXPECTED = 251

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    status = read_json(STATUS)
    catalog = read_json(CATALOG)
    games = status.get("games", [])
    expected_ids = [int(g["catalogueId"]) for g in games if g.get("trialRoute")]
    if len(expected_ids) != EXPECTED:
        raise SystemExit(f"Expected {EXPECTED} trial routes in status file; found {len(expected_ids)}")

    rows = []
    missing_reports = []
    all_hashes = defaultdict(list)
    ext_counts = Counter()
    total_files = total_bytes = total_errors = 0
    for index, game_id in enumerate(expected_ids):
        batch_path = CAP / f"BATCH-CAPTURE-REPORT-{index}.json"
        if not batch_path.exists():
            missing_reports.append({"slot": index, "catalogue_id": game_id, "reason": "batch report missing"})
            continue
        batch = read_json(batch_path)
        results = batch.get("results", [])
        match = next((x for x in results if int(x.get("id", -1)) == game_id), None)
        if match is None:
            missing_reports.append({"slot": index, "catalogue_id": game_id, "reason": "game absent from batch report"})
            continue
        report_path = CAP / str(game_id) / "CAPTURE-REPORT.json"
        if not report_path.exists():
            missing_reports.append({"slot": index, "catalogue_id": game_id, "reason": "per-game capture report missing"})
            continue
        report = read_json(report_path)
        assets = report.get("captured", [])
        for asset in assets:
            digest = asset.get("sha256")
            if digest:
                all_hashes[digest].append({"id": game_id, "path": asset.get("repository_path")})
            suffix = Path(asset.get("url_path", "")).suffix.lower() or "[no extension]"
            ext_counts[suffix] += 1
        files = int(report.get("captured_count", 0))
        size = int(report.get("captured_bytes", 0))
        errors = len(report.get("errors", []))
        total_files += files
        total_bytes += size
        total_errors += errors
        rows.append({
            "slot": index, "catalogue_id": game_id,
            "title": report.get("catalogue_title") or match.get("title"),
            "files": files, "bytes": size, "errors": errors,
            "complete_package_verified": bool(report.get("complete_package_verified", False)),
            "gameplay_verified": False
        })

    catalogue_only = [g for g in games if not g.get("trialRoute")]
    partial_prior = [g for g in games if str(g.get("recoveryStatus", "")).startswith("partial")]
    repeated_hashes = {h: uses for h, uses in all_hashes.items() if len(uses) > 1}
    zero_files = [r for r in rows if r["files"] == 0]
    with_errors = [r for r in rows if r["errors"] > 0]
    audit = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "scope": "JILI public catalogue static capture audit only",
        "catalogue_entries": len(catalog.get("games", [])),
        "unique_catalogue_ids": len({g.get("id") for g in catalog.get("games", [])}),
        "expected_trial_routes": len(expected_ids),
        "batch_reports_found": len(rows) + len(missing_reports),
        "per_game_reports_found": len(rows),
        "catalogue_only_entries": len(catalogue_only),
        "prior_partial_recovery_entries": len(partial_prior),
        "captured_games_with_one_or_more_files": sum(1 for r in rows if r["files"] > 0),
        "zero_file_games": zero_files,
        "games_with_capture_errors": with_errors,
        "total_static_files": total_files,
        "total_captured_bytes": total_bytes,
        "total_capture_errors": total_errors,
        "unique_asset_sha256_count": len(all_hashes),
        "reused_asset_hash_count": len(repeated_hashes),
        "file_extension_counts": dict(sorted(ext_counts.items())),
        "missing_reports": missing_reports,
        "complete_packages_verified": 0,
        "authorized_launch_integrations_verified": 0,
        "gameplay_verified": 0,
        "limitations": [
            "This audit aggregates anonymous public HTML/CSS-referenced static captures only.",
            "Runtime-loaded assets, private resources, server-side components, and authorization-dependent launch flows are not established.",
            "A capture report or non-empty asset list does not prove a complete package or playable game.",
            "No gameplay actions, betting, login, private API calls, or access-control bypasses were performed."
        ],
        "games": rows
    }
    (CAP / "AGGREGATE-CAPTURE-AUDIT.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md = [
        "# JILI 276-game public static capture audit",
        "",
        f"- Generated: {audit['generated_at']}",
        f"- Catalogue: {audit['catalogue_entries']} entries / {audit['unique_catalogue_ids']} unique IDs",
        f"- Public trial routes: {audit['expected_trial_routes']}",
        f"- Per-game reports found: {audit['per_game_reports_found']}",
        f"- Catalogue-only entries: {audit['catalogue_only_entries']}",
        f"- Prior partial-recovery entries in status file: {audit['prior_partial_recovery_entries']}",
        f"- Games with captured files: {audit['captured_games_with_one_or_more_files']}",
        f"- Total static files: {total_files}",
        f"- Total captured bytes: {total_bytes}",
        f"- Total capture errors: {total_errors}",
        f"- Unique asset SHA-256 values: {len(all_hashes)}",
        f"- Reused asset hashes: {len(repeated_hashes)}",
        f"- Complete packages verified: 0",
        f"- Authorized launch integrations verified: 0",
        f"- Gameplay verified: 0",
        "",
        "## Missing or problematic reports",
        ""
    ]
    if missing_reports:
        md += [f"- Slot {x['slot']} / ID {x['catalogue_id']}: {x['reason']}" for x in missing_reports]
    else:
        md.append("- None.")
    md += ["", "## Games with zero captured files", ""]
    md += [f"- {x['title']} (ID {x['catalogue_id']})" for x in zero_files] or ["- None."]
    md += ["", "## Games with capture errors", ""]
    md += [f"- {x['title']} (ID {x['catalogue_id']}): {x['errors']} error(s)" for x in with_errors] or ["- None."]
    md += ["", "## Limitations", ""] + [f"- {x}" for x in audit["limitations"]] + [""]
    (CAP / "AGGREGATE-CAPTURE-AUDIT.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({k: audit[k] for k in [
        "catalogue_entries", "expected_trial_routes", "per_game_reports_found",
        "catalogue_only_entries", "prior_partial_recovery_entries",
        "captured_games_with_one_or_more_files", "total_static_files",
        "total_captured_bytes", "total_capture_errors", "unique_asset_sha256_count",
        "reused_asset_hash_count", "complete_packages_verified", "gameplay_verified"
    ]}, ensure_ascii=False))

if __name__ == "__main__":
    main()

# Audit workflow trigger: rerun aggregation after workflow registration.
