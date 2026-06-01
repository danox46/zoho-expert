#!/usr/bin/env python3
"""Build mapping review packages for Zoho CRM migrations."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


REPORT_ONLY_FIELDS = {"Migration_Warnings"}
GENERATED_SOURCE_ID_FIELDS = {"External_Source_ID"}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def sample_values(path: Path, header: str, limit: int = 3) -> list[str]:
    values: list[str] = []
    if not path.exists():
        return values
    for row in load_csv_rows(path):
        value = (row.get(header) or "").strip()
        if value and value not in values:
            values.append(value)
        if len(values) >= limit:
            break
    return values


def token_path() -> Path:
    base = os.environ.get("CRM_EXPERT_CONFIG_DIR")
    if base:
        return Path(base).expanduser() / "zoho-tokens.json"
    return Path.home() / ".config" / "zoho-expert" / "zoho-tokens.json"


def load_access_token() -> tuple[str, str] | None:
    path = token_path()
    if not path.exists():
        return None
    data = load_json(path)
    access_token = data.get("access_token")
    api_domain = data.get("api_domain")
    if not access_token or not api_domain:
        return None
    return str(api_domain).rstrip("/"), str(access_token)


def zoho_get(path: str) -> dict[str, Any] | None:
    token = load_access_token()
    if not token:
        return None
    api_domain, access_token = token
    url = f"{api_domain}/{path.lstrip('/')}"
    request = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Zoho-oauthtoken {access_token}",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.HTTPError, urllib.error.URLError, json.JSONDecodeError):
        return None


def field_index(module: str, use_api: bool) -> dict[str, dict[str, Any]]:
    if not use_api:
        return {}
    payload = zoho_get(f"/crm/v8/settings/fields?module={urllib.parse.quote(module)}")
    fields = payload.get("fields", []) if payload else []
    index: dict[str, dict[str, Any]] = {}
    for field in fields:
        label = str(field.get("field_label") or "")
        api_name = str(field.get("api_name") or "")
        if not label and not api_name:
            continue
        record = {
            "api_name": api_name,
            "field_label": label,
            "data_type": field.get("data_type"),
            "system_mandatory": bool(field.get("system_mandatory")),
            "writable": bool(field.get("view_type", {}).get("create", False)),
            "pick_list_values": [
                item.get("display_value") or item.get("actual_value")
                for item in field.get("pick_list_values", [])
                if item.get("display_value") or item.get("actual_value")
            ],
        }
        for key in {label, api_name, label.lower(), api_name.lower()}:
            if key:
                index[key] = record
    return index


def load_mapping_suggestions(path: Path) -> dict[tuple[str, str, str], dict[str, str]]:
    suggestions: dict[tuple[str, str, str], dict[str, str]] = {}
    if not path.exists():
        return suggestions
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            key = (
                row.get("source_file", ""),
                row.get("module", ""),
                row.get("csv_header", ""),
            )
            suggestions[key] = row
    return suggestions


def decide_field(
    header: str,
    suggested: str,
    confidence: str,
    notes: str,
    zoho_fields: dict[str, dict[str, Any]],
    clean_file: Path,
) -> dict[str, Any]:
    match = zoho_fields.get(suggested) or zoho_fields.get(suggested.lower()) or zoho_fields.get(header) or zoho_fields.get(header.lower())
    action = "map" if match and match.get("writable", True) else "needs_field"
    selected = match.get("field_label") if match else suggested
    final_confidence = confidence or ("high" if match else "low")
    final_notes = notes or ""

    if header in REPORT_ONLY_FIELDS:
        action = "skip"
        selected = ""
        final_confidence = "low"
        final_notes = (final_notes + " Report-only field; skip by default.").strip()
    elif header in GENERATED_SOURCE_ID_FIELDS and not match:
        action = "needs_field"
        selected = ""
        final_confidence = "low"
        final_notes = (final_notes + " Generated source ID; create/map a Zoho custom field before import if it must be retained.").strip()
    elif match and not match.get("writable", True):
        action = "skip"
        final_confidence = "low"
        final_notes = (final_notes + " Zoho field is not writable on create.").strip()

    return {
        "csv_header": header,
        "suggested_zoho_field": suggested,
        "selected_zoho_field": selected or "",
        "action": action,
        "confidence": final_confidence,
        "required": bool(match.get("system_mandatory")) if match else False,
        "writable": bool(match.get("writable", True)) if match else False,
        "zoho_api_name": match.get("api_name", "") if match else "",
        "zoho_data_type": match.get("data_type", "") if match else "",
        "pick_list_values": match.get("pick_list_values", []) if match else [],
        "sample_values": sample_values(clean_file, header),
        "notes": final_notes,
    }


def build_review(run_dir: Path, use_api: bool) -> dict[str, Any]:
    summary = load_json(run_dir / "validation_summary.json")
    suggestions = load_mapping_suggestions(run_dir / "mapping_suggestions.csv")
    modules: list[dict[str, Any]] = []

    for file_info in summary.get("files", []):
        module = file_info["module"]
        source_file = file_info["source_file"]
        clean_file = Path(file_info["clean_file"])
        rows = load_csv_rows(clean_file) if clean_file.exists() else []
        headers = list(rows[0].keys()) if rows else []
        zoho_fields = field_index(module, use_api)

        fields = []
        for header in headers:
            suggestion = suggestions.get((source_file, module, header), {})
            fields.append(
                decide_field(
                    header=header,
                    suggested=suggestion.get("suggested_zoho_field") or header,
                    confidence=suggestion.get("confidence") or "",
                    notes=suggestion.get("notes") or "",
                    zoho_fields=zoho_fields,
                    clean_file=clean_file,
                )
            )

        modules.append(
            {
                "module": module,
                "source_file": source_file,
                "clean_file": str(clean_file),
                "row_count": int(file_info.get("clean_rows", len(rows))),
                "rejected_rows": int(file_info.get("rejected_rows", 0)),
                "duplicate_candidates": int(file_info.get("duplicate_candidates", 0)),
                "duplicate_keys": file_info.get("duplicate_keys", []),
                "fields": fields,
                "zoho_metadata_loaded": bool(zoho_fields),
            }
        )

    return {
        "version": 1,
        "run_dir": str(run_dir),
        "generated_by": "zoho_mapping_review.py",
        "modules": modules,
    }


def write_decisions_markdown(review: dict[str, Any], path: Path) -> None:
    lines = ["# Zoho CRM Mapping Review", ""]
    for module in review["modules"]:
        lines.extend(
            [
                f"## {module['source_file']} -> {module['module']}",
                f"- Clean file: `{module['clean_file']}`",
                f"- Clean rows: {module['row_count']}",
                f"- Rejected rows: {module['rejected_rows']}",
                f"- Duplicate candidates: {module['duplicate_candidates']}",
                f"- Zoho metadata loaded: {module['zoho_metadata_loaded']}",
                "",
                "| Source column | Action | Zoho field | Confidence | Notes |",
                "| --- | --- | --- | --- | --- |",
            ]
        )
        for field in module["fields"]:
            lines.append(
                "| {csv_header} | {action} | {selected_zoho_field} | {confidence} | {notes} |".format(
                    csv_header=field["csv_header"],
                    action=field["action"],
                    selected_zoho_field=field["selected_zoho_field"],
                    confidence=field["confidence"],
                    notes=(field["notes"] or "").replace("|", "\\|"),
                )
            )
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Create a Zoho CRM mapping review package.")
    parser.add_argument("--run-dir", required=True, help="Migration run directory containing validation_summary.json.")
    parser.add_argument("--output", help="Output JSON path. Defaults to <run-dir>/mapping_review.json.")
    parser.add_argument("--no-api", action="store_true", help="Do not attempt Zoho CRM field metadata discovery.")
    args = parser.parse_args(argv)

    run_dir = Path(args.run_dir).expanduser().resolve()
    review = build_review(run_dir, use_api=not args.no_api)
    output_path = Path(args.output).expanduser().resolve() if args.output else run_dir / "mapping_review.json"
    output_path.write_text(json.dumps(review, indent=2, sort_keys=True), encoding="utf-8")
    markdown_path = run_dir / "mapping_review.md"
    write_decisions_markdown(review, markdown_path)
    print(json.dumps({"mapping_review": str(output_path), "mapping_review_markdown": str(markdown_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

