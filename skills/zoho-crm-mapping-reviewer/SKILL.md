---
name: zoho-crm-mapping-reviewer
description: "Review, reconcile, and finalize field mappings for Zoho CRM migrations. Use when the user asks to handle custom properties, map CSV columns to Zoho fields, review migration mappings, create a mapping UI, decide whether to skip/create/map fields, or prepare owner-approved mapping decisions before a Zoho CRM import."
---

# Zoho CRM Mapping Reviewer

Use this skill before irreversible Zoho CRM imports when source fields, custom properties, picklists, owner fields, lookup fields, or ambiguous mappings need review.

## Default Workflow

1. Start from a migration run produced by `scripts/zoho_migration_prepare.py`.
2. Generate a mapping review package:

```bash
python scripts/zoho_mapping_review.py --run-dir <migration_runs/timestamp>
```

3. If CRM API metadata is available, let the script discover Zoho fields for each module. If metadata is unavailable, continue from `mapping_suggestions.csv` and mark unknown Zoho field matches as requiring review.
4. Open the static mapping UI:

```text
assets/zoho-mapping-reviewer/index.html
```

5. Load the cleaned import CSV and `mapping_review.json` into the UI.
6. Have the owner review each source column and export `mapping_decisions.json`.
7. Use `mapping_decisions.json` during the import wizard or API fallback. Do not map skipped/report-only fields.

## Decision Rules

- Auto-map only when the source header matches a writable Zoho field by API name, display label, or a high-confidence migration suggestion.
- Treat generated/report-only fields such as `Migration_Warnings` as `skip` unless the owner says otherwise.
- Treat `External_Source_ID` as `needs_field` unless the Zoho org has a confirmed matching custom field.
- Do not create custom fields automatically in v1. Mark missing fields as `needs_field` and pause for the owner to create the field or approve a fallback.
- Do not coerce picklist values silently. Flag picklist drift and either map to an allowed value, skip, or ask the owner to update Zoho.
- Prefer lookup mappings only when a reliable key exists, such as Account Name for Contact Account lookup or source IDs in both related files.

## Static UI

The bundled HTML/CSS/JS is intentionally static and publishable with the plugin. It does not need a server and does not send data anywhere. The user loads local files through the browser, edits mapping decisions, and downloads the reviewed JSON.

The reviewer auto-loads bundled sample files from `assets/zoho-mapping-reviewer/sample/` when opened without parameters. For a real migration run, open the UI with `?mapping=<url-encoded mapping_review.json path>&csv=<url-encoded cleaned csv path>` or use the file pickers.

Required bundled files:

- `assets/zoho-mapping-reviewer/index.html`
- `assets/zoho-mapping-reviewer/styles.css`
- `assets/zoho-mapping-reviewer/app.js`
- `assets/zoho-mapping-reviewer/sample/mapping_review.json`
- `assets/zoho-mapping-reviewer/sample/contacts_cleaned.csv`

## Output Contract

The review package uses:

```json
{
  "version": 1,
  "run_dir": "...",
  "modules": [
    {
      "module": "Contacts",
      "source_file": "contacts.csv",
      "clean_file": "...",
      "row_count": 2,
      "fields": [
        {
          "csv_header": "Email",
          "suggested_zoho_field": "Email",
          "selected_zoho_field": "Email",
          "action": "map",
          "confidence": "high",
          "required": false,
          "writable": true,
          "notes": ""
        }
      ]
    }
  ]
}
```

Accepted field actions:

- `map`: import this column into the selected Zoho field.
- `skip`: leave this source column out of the import.
- `needs_field`: Zoho field does not exist yet; owner must create or approve fallback.
- `fallback`: map into an approved catch-all field such as `Description`.

## Handoff To Migration Operator

When the mapping decisions are final, summarize:

```text
Mapping approved:
- Auto-mapped:
- Skipped:
- Needs Zoho field:
- Fallback mappings:
- Picklist/value issues:
```

Then continue with `zoho-crm-migration-operator`. The final import still requires explicit approval at the irreversible start step unless the user has approved that specific import.

