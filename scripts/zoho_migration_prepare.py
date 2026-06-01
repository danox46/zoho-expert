#!/usr/bin/env python3
"""Prepare generic CSV/XLSX files for Zoho CRM imports."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any


SUPPORTED_MODULES = ("Leads", "Contacts", "Accounts", "Deals", "Tasks", "Notes")

DEFAULT_MANDATORY_FIELDS = {
    "Leads": ["Last Name"],
    "Contacts": ["Last Name"],
    "Accounts": ["Account Name"],
    "Deals": ["Deal Name", "Closing Date", "Stage"],
    "Tasks": ["Subject"],
    "Notes": ["Note Content"],
}

DEFAULT_DUPLICATE_KEYS = {
    "Leads": ["Email"],
    "Contacts": ["Email"],
    "Accounts": ["Account Name"],
    "Deals": ["Deal Name", "Closing Date"],
    "Tasks": ["Subject"],
    "Notes": ["External_Source_ID"],
}

HEADER_ALIASES = {
    "account": "Account Name",
    "account name": "Account Name",
    "account_name": "Account Name",
    "company": "Account Name",
    "company name": "Account Name",
    "email": "Email",
    "email address": "Email",
    "e-mail": "Email",
    "firstname": "First Name",
    "first name": "First Name",
    "first_name": "First Name",
    "lastname": "Last Name",
    "last name": "Last Name",
    "last_name": "Last Name",
    "name": "Full Name",
    "phone": "Phone",
    "mobile": "Mobile",
    "mobile phone": "Mobile",
    "source": "Lead Source",
    "lead source": "Lead Source",
    "deal": "Deal Name",
    "deal name": "Deal Name",
    "opportunity": "Deal Name",
    "amount": "Amount",
    "close date": "Closing Date",
    "closing date": "Closing Date",
    "stage": "Stage",
    "task": "Subject",
    "task subject": "Subject",
    "subject": "Subject",
    "note": "Note Content",
    "notes": "Note Content",
    "note content": "Note Content",
    "description": "Description",
    "id": "External_Source_ID",
    "source id": "External_Source_ID",
    "external id": "External_Source_ID",
    "external_source_id": "External_Source_ID",
}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_CHARS_RE = re.compile(r"^[0-9+().\-\s]{7,}$")
DATE_RE = re.compile(r"^(\d{4}-\d{1,2}-\d{1,2}|\d{1,2}/\d{1,2}/\d{2,4})$")
SCRIPT_RE = re.compile(r"</?\s*script", re.IGNORECASE)


def load_config(path: Path | None) -> dict[str, Any]:
    if not path:
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def normalize_key(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.strip().lower()).strip()


def normalize_header(value: str, module_config: dict[str, Any]) -> str:
    raw = (value or "").strip().replace("\ufeff", "")
    aliases = {normalize_key(k): v for k, v in module_config.get("field_aliases", {}).items()}
    key = normalize_key(raw)
    if key in aliases:
        return aliases[key]
    if key in HEADER_ALIASES:
        return HEADER_ALIASES[key]
    pretty = re.sub(r"[_\-]+", " ", raw).strip()
    pretty = re.sub(r"\s+", " ", pretty)
    return pretty[:1].upper() + pretty[1:] if pretty else "Unnamed Field"


def unique_headers(headers: list[str]) -> list[str]:
    counts: Counter[str] = Counter()
    result: list[str] = []
    for header in headers:
        counts[header] += 1
        result.append(header if counts[header] == 1 else f"{header}_{counts[header]}")
    return result


def sanitize_cell(value: Any) -> str:
    text = "" if value is None else str(value)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = "\n".join(line.strip() for line in text.split("\n")).strip()
    return SCRIPT_RE.sub("[script]", text)


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        sample = handle.read(4096)
        handle.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample)
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(handle, dialect=dialect)
        headers = list(reader.fieldnames or [])
        rows = [{k or "": v or "" for k, v in row.items()} for row in reader]
    return headers, rows


def read_xlsx(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    try:
        from openpyxl import load_workbook  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "XLSX input requires openpyxl. Convert the file to CSV or install openpyxl."
        ) from exc
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook.active
    values = list(sheet.iter_rows(values_only=True))
    if not values:
        return [], []
    headers = ["" if value is None else str(value) for value in values[0]]
    rows = []
    for row in values[1:]:
        rows.append({headers[i]: "" if value is None else str(value) for i, value in enumerate(row)})
    return headers, rows


def read_table(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return read_csv(path)
    if suffix == ".xlsx":
        return read_xlsx(path)
    raise ValueError(f"Unsupported input file: {path.name}")


def guess_module(path: Path, config: dict[str, Any]) -> str:
    file_config = config.get("files", {}).get(path.name, {})
    if file_config.get("module"):
        module = file_config["module"]
        if module not in SUPPORTED_MODULES:
            raise SystemExit(f"Unsupported module for {path.name}: {module}")
        return module
    name = normalize_key(path.stem)
    guesses = [
        ("contact", "Contacts"),
        ("people", "Contacts"),
        ("lead", "Leads"),
        ("account", "Accounts"),
        ("company", "Accounts"),
        ("deal", "Deals"),
        ("opportunit", "Deals"),
        ("task", "Tasks"),
        ("note", "Notes"),
    ]
    for needle, module in guesses:
        if needle in name:
            return module
    return "Contacts"


def source_id_for(path: Path, row_number: int, row: dict[str, str]) -> str:
    raw = json.dumps(row, sort_keys=True, ensure_ascii=False)
    digest = hashlib.sha1(f"{path.name}:{row_number}:{raw}".encode("utf-8")).hexdigest()[:12]
    return f"{path.stem}-{row_number}-{digest}"


def row_is_blank(row: dict[str, str]) -> bool:
    return not any(value.strip() for value in row.values())


def invalid_email(value: str) -> bool:
    return bool(value) and not EMAIL_RE.match(value)


def invalid_phone(value: str) -> bool:
    return bool(value) and not PHONE_CHARS_RE.match(value)


def invalid_date(value: str) -> bool:
    return bool(value) and not DATE_RE.match(value)


def module_config(config: dict[str, Any], module: str) -> dict[str, Any]:
    return config.get("modules", {}).get(module, {})


def configured_list(config: dict[str, Any], module: str, key: str, default: list[str]) -> list[str]:
    value = module_config(config, module).get(key, default)
    return list(value or [])


def normalize_rows(path: Path, module: str, headers: list[str], rows: list[dict[str, str]], config: dict[str, Any]) -> tuple[list[str], list[dict[str, str]]]:
    mod_config = module_config(config, module)
    normalized_headers = unique_headers([normalize_header(header, mod_config) for header in headers])
    header_map = dict(zip(headers, normalized_headers))
    clean_rows: list[dict[str, str]] = []
    for idx, row in enumerate(rows, start=2):
        clean = {header_map.get(key, key): sanitize_cell(value) for key, value in row.items()}
        if row_is_blank(clean):
            continue
        if "External_Source_ID" not in clean or not clean["External_Source_ID"]:
            clean["External_Source_ID"] = source_id_for(path, idx, clean)
        clean_rows.append(clean)
    output_headers = list(dict.fromkeys(normalized_headers + ["External_Source_ID"]))
    return output_headers, clean_rows


def duplicate_signature(row: dict[str, str], keys: list[str]) -> str:
    return "||".join(row.get(key, "").strip().lower() for key in keys)


def validate_rows(
    module: str,
    rows: list[dict[str, str]],
    config: dict[str, Any],
) -> tuple[list[dict[str, str]], list[dict[str, str]], dict[str, Any]]:
    mandatory = configured_list(config, module, "mandatory_fields", DEFAULT_MANDATORY_FIELDS[module])
    duplicate_keys = configured_list(config, module, "duplicate_keys", DEFAULT_DUPLICATE_KEYS[module])
    picklists = module_config(config, module).get("picklists", {})
    strict_invalid = bool(module_config(config, module).get("reject_invalid_formats", False))

    seen: dict[str, int] = {}
    cleaned: list[dict[str, str]] = []
    rejected: list[dict[str, str]] = []
    warnings: dict[str, Counter[str]] = defaultdict(Counter)
    rejection_reasons: Counter[str] = Counter()
    duplicate_count = 0

    for row_number, row in enumerate(rows, start=2):
        reasons: list[str] = []
        row_warnings: list[str] = []
        missing = [field for field in mandatory if not row.get(field, "").strip()]
        if missing:
            reasons.append(f"missing mandatory: {', '.join(missing)}")

        signature = duplicate_signature(row, duplicate_keys)
        if any(row.get(key, "").strip() for key in duplicate_keys):
            if signature in seen:
                duplicate_count += 1
                row_warnings.append(f"duplicate candidate of row {seen[signature]} by {', '.join(duplicate_keys)}")
            else:
                seen[signature] = row_number

        for field, value in row.items():
            if "email" in field.lower() and invalid_email(value):
                row_warnings.append(f"invalid email in {field}")
                if strict_invalid:
                    reasons.append(f"invalid email in {field}")
            if field.lower() in {"phone", "mobile"} and invalid_phone(value):
                row_warnings.append(f"invalid phone in {field}")
                if strict_invalid:
                    reasons.append(f"invalid phone in {field}")
            if "date" in field.lower() and invalid_date(value):
                row_warnings.append(f"invalid date in {field}")
                if strict_invalid:
                    reasons.append(f"invalid date in {field}")
            allowed = picklists.get(field)
            if allowed and value and value not in allowed:
                row_warnings.append(f"picklist drift in {field}: {value}")

        if reasons:
            rejection_reasons.update(reasons)
            rejected.append({"__row_number": str(row_number), "__reasons": "; ".join(reasons), **row})
        elif not row_is_blank(row):
            row["Migration_Warnings"] = "; ".join(row_warnings)
            cleaned.append(row)
        for warning in row_warnings:
            warnings[warning].update([module])

    stats = {
        "mandatory_fields": mandatory,
        "duplicate_keys": duplicate_keys,
        "input_rows": len(rows),
        "clean_rows": len(cleaned),
        "rejected_rows": len(rejected),
        "duplicate_candidates": duplicate_count,
        "rejection_reasons": dict(rejection_reasons),
        "warnings": sorted(warnings.keys()),
    }
    return cleaned, rejected, stats


def write_csv(path: Path, rows: list[dict[str, str]], preferred_headers: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    headers = list(dict.fromkeys(preferred_headers + [key for row in rows for key in row.keys()]))
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def write_mapping(path: Path, source_file: str, module: str, headers: list[str], config: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mod_config = module_config(config, module)
    with path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["source_file", "module", "csv_header", "suggested_zoho_field", "confidence", "notes"],
        )
        if handle.tell() == 0:
            writer.writeheader()
        for header in headers:
            notes = []
            confidence = "medium"
            suggested = header
            if header in mod_config.get("field_aliases", {}).values() or header in HEADER_ALIASES.values():
                confidence = "high"
            if header == "Migration_Warnings":
                confidence = "low"
                notes.append("Review before mapping; often skip this field.")
            writer.writerow(
                {
                    "source_file": source_file,
                    "module": module,
                    "csv_header": header,
                    "suggested_zoho_field": suggested,
                    "confidence": confidence,
                    "notes": " ".join(notes),
                }
            )


def write_checklist(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# Zoho CRM Import Checklist",
        "",
        "Default import path: Zoho CRM native UI import/data migration wizard.",
        "Do not click the final import-start button until the owner explicitly approves.",
        "",
    ]
    for item in summary["files"]:
        lines.extend(
            [
                f"## {item['source_file']} -> {item['module']}",
                f"- Clean file: `{item['clean_file']}`",
                f"- Rejected rows file: `{item['rejected_file']}`",
                f"- Clean rows: {item['clean_rows']}",
                f"- Rejected rows: {item['rejected_rows']}",
                f"- Duplicate key: {', '.join(item['duplicate_keys'])}",
                f"- Duplicate candidates: {item['duplicate_candidates']}",
                "- Import mode default: `Both` if the duplicate key is reliable; otherwise `Add as new` with duplicate-skip.",
                "- Automations/workflows: disable by default unless explicitly requested.",
                "- Email notification: enable when available.",
                "",
            ]
        )
    path.write_text("\n".join(lines), encoding="utf-8")


def prepare(args: argparse.Namespace) -> None:
    input_dir = Path(args.input).expanduser().resolve()
    if not input_dir.exists() or not input_dir.is_dir():
        raise SystemExit(f"Input directory not found: {input_dir}")
    config = load_config(Path(args.config).expanduser().resolve() if args.config else None)
    output_root = Path(args.output).expanduser().resolve() if args.output else input_dir / "migration_runs"
    run_dir = output_root / timestamp()
    clean_dir = run_dir / "cleaned"
    rejected_dir = run_dir / "rejected_rows"
    mapping_path = run_dir / "mapping_suggestions.csv"

    files = sorted(
        path for path in input_dir.iterdir() if path.is_file() and path.suffix.lower() in {".csv", ".xlsx"}
    )
    if not files:
        raise SystemExit(f"No CSV or XLSX files found in {input_dir}")

    summary: dict[str, Any] = {
        "input_dir": str(input_dir),
        "run_dir": str(run_dir),
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "files": [],
    }

    for source in files:
        module = guess_module(source, config)
        raw_headers, raw_rows = read_table(source)
        normalized_headers, normalized_rows = normalize_rows(source, module, raw_headers, raw_rows, config)
        normalized_rows = [row for row in normalized_rows if not row_is_blank(row)]
        cleaned, rejected, stats = validate_rows(module, normalized_rows, config)
        output_headers = normalized_headers + ["Migration_Warnings"]

        clean_file = clean_dir / module / f"{source.stem}_cleaned.csv"
        rejected_file = rejected_dir / module / f"{source.stem}_rejected.csv"
        write_csv(clean_file, cleaned, output_headers)
        write_csv(rejected_file, rejected, ["__row_number", "__reasons"] + output_headers)
        write_mapping(mapping_path, source.name, module, output_headers, config)

        summary["files"].append(
            {
                "source_file": source.name,
                "module": module,
                "clean_file": str(clean_file),
                "rejected_file": str(rejected_file),
                **stats,
            }
        )

    summary_path = run_dir / "validation_summary.json"
    checklist_path = run_dir / "import_checklist.md"
    run_dir.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    write_checklist(checklist_path, summary)

    print(
        json.dumps(
            {
                "run_dir": str(run_dir),
                "validation_summary": str(summary_path),
                "import_checklist": str(checklist_path),
                "mapping_suggestions": str(mapping_path),
                "files": [
                    {
                        "source_file": item["source_file"],
                        "module": item["module"],
                        "clean_rows": item["clean_rows"],
                        "rejected_rows": item["rejected_rows"],
                        "duplicate_candidates": item["duplicate_candidates"],
                    }
                    for item in summary["files"]
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Prepare generic CSV/XLSX files for Zoho CRM imports.")
    parser.add_argument("--input", required=True, help="Folder containing source CSV/XLSX files.")
    parser.add_argument("--config", help="Optional migration-config.json path.")
    parser.add_argument("--output", help="Optional output root. Defaults to <input>/migration_runs.")
    args = parser.parse_args(argv)
    prepare(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

