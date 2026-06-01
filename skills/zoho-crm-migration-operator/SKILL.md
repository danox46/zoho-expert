---
name: zoho-crm-migration-operator
description: "Prepare, clean, validate, map, browser-import, and verify generic CSV/XLSX migrations into Zoho CRM. Use when the user asks to migrate CRM data, import contacts/accounts/leads/deals/tasks/notes, clean a CSV for Zoho, move data into Zoho CRM, prepare a Zoho import package, or run Zoho CRM's native import/data migration wizard."
---

# Zoho CRM Migration Operator

Use this skill for Zoho CRM data migrations. The default source is generic CSV/XLSX, the default target is Zoho CRM, and the default execution path is Zoho CRM's native UI import or data migration wizard, assisted through the browser.

Do not start an irreversible import without explicit owner approval at the final Zoho confirmation step. Preparing files, validating data, mapping fields, uploading files, and navigating the wizard are preparation steps. Clicking `Finish`, `Start Import`, or any equivalent action that starts the import requires approval.

## Goals

- Clean and normalize source CRM data without overwriting originals.
- Produce Zoho-friendly import files for Leads, Contacts, Accounts, Deals, Tasks, and Notes.
- Validate mandatory fields, duplicate keys, likely picklist drift, and unsafe content before upload.
- Produce owner-reviewable mapping files before import.
- Prefer Zoho's native import/migration wizard for first-run migrations.
- Use Bulk Write API only as a future or explicit fallback for repeatable/high-volume jobs.

## Required Inputs

Identify or ask for:

- Source folder containing CSV/XLSX files.
- Target Zoho CRM org and modules.
- Desired import mode: default to `Both` when a reliable unique key exists, otherwise `Add as new` with duplicate-skip when Zoho offers it.
- Duplicate key: prefer Email for Contacts/Leads, Account Name for Accounts, Deal Name plus Closing Date for Deals, and `External_Source_ID` when source IDs are reliable.
- Whether workflow/automation triggers should run. Default is off.
- Owner/default assignment preferences. Default is current Zoho owner if not specified.

If the user provides only files, run the prep script first and use its report to identify missing decisions.

## Prep Workflow

1. Inspect source files.
   - Use `scripts/zoho_migration_prepare.py --input <folder>` to create a timestamped migration run.
   - Pass `--config <migration-config.json>` when the user provides module mappings, mandatory fields, picklists, or duplicate keys.
   - Never edit source files.

2. Review outputs.
   - Read `validation_summary.json` and `import_checklist.md`.
   - Confirm each file mapped to the intended module.
   - Review `rejected_rows` before import. Do not upload rejected rows unless the owner explicitly accepts the risk.
   - Review `mapping_suggestions.csv` for unmapped or suspicious fields.

3. Discover Zoho CRM metadata.
   - Use `scripts/zoho_api.py token-status` and read-only CRM API calls when a valid CRM token exists.
   - Prefer reading modules, fields, layouts, users, and org context before final mapping.
   - If API metadata is unavailable, use the browser to inspect Zoho module import screens.
   - Do not create custom fields automatically in v1. Report missing fields and pause for owner decision.
   - Treat `External_Source_ID` as preserved source data, but map it only when a matching Zoho custom field is confirmed or the owner approves a fallback.

4. Build and review mapping files.
   - Run `scripts/zoho_mapping_review.py --run-dir <migration_run_dir>` after prep and metadata discovery.
   - Read `mapping_review.json` and `mapping_review.md`.
   - Open `assets/zoho-mapping-reviewer/index.html` for owner review. The UI auto-loads bundled sample files only; for real runs, load the generated `mapping_review.json` and the cleaned CSV with file pickers or URL params.
   - Save/export the owner's reviewed decisions as `mapping_decisions.json` in the migration run directory.
   - Treat `mapping_decisions.json` as the source of truth for field mapping, skipped fields, custom-field gaps, and fallback mappings.
   - Do not proceed to upload/import while any field action remains `needs_field` unless the owner explicitly approves skipping it or approves a fallback.

5. Prepare the browser import.
   - Open the correct Zoho CRM org.
   - Navigate to the target module's import flow or the Data Migration wizard.
   - Upload the cleaned file for one module at a time unless the wizard explicitly supports the selected package.
   - Select layout and import mode using the prepared checklist.
   - Map fields from the cleaned CSV to Zoho CRM fields using `mapping_decisions.json`; use `mapping_suggestions.csv` only as an unreviewed fallback during preparation.
   - Skip fields whose reviewed action is `skip`.
   - For fields whose reviewed action is `fallback`, map only to the owner-approved fallback Zoho field.
   - Disable workflow/automation triggers by default unless the owner explicitly asked to trigger automations.
   - Enable email notification when available.

6. Pause before import start.
   - Before clicking `Finish`, `Start Import`, or equivalent, summarize:
     - Zoho org and module
     - file path and row count
     - mapping files used: `mapping_review.json` and `mapping_decisions.json`
     - mapped, skipped, fallback, and unresolved field counts
     - import mode and duplicate key
     - owner/default values
     - workflow/automation setting
     - rejected row count and duplicate count
     - irreversible effect
   - Ask for explicit approval to start that import.

7. Execute and verify after approval.
   - Start the import only after approval.
   - Capture the import status or completion screen.
   - Download or record result details when Zoho provides them.
   - Spot-check created/updated records in the module.
   - Report imported, skipped, failed, and pending counts.

## Data Rules

- Preserve source IDs in `External_Source_ID`. If no reliable ID exists, generate a stable per-row source ID.
- Trim whitespace and normalize line breaks.
- Remove fully blank rows.
- Sanitize `<script` and `</script` fragments so Zoho import data does not contain script tags.
- Reject rows missing module mandatory fields.
- Flag invalid-looking emails, phones, and dates; do not reject unless the field is mandatory or configured as strict.
- Flag likely picklist drift when config provides allowed values.
- Keep duplicate rows in the cleaned import only when Zoho can safely deduplicate through the chosen import mode; otherwise reject or pause.

## Config Shape

The prep script accepts an optional `migration-config.json`:

```json
{
  "files": {
    "contacts.csv": { "module": "Contacts" }
  },
  "modules": {
    "Contacts": {
      "mandatory_fields": ["Last Name"],
      "duplicate_keys": ["Email"],
      "picklists": {
        "Lead Source": ["Website", "Referral"]
      },
      "field_aliases": {
        "email address": "Email"
      }
    }
  }
}
```

Use config to remove ambiguity; do not require it for basic generic CSV prep.

## Output Shape

For prep results:

```text
Prepared migration run: <path>
Modules: <module counts>
Ready files: <cleaned files>
Blocked rows: <rejected row counts and reasons>
Review before import: <mapping/checklist paths>
Mapping review: <mapping_review.json path>
Mapping decisions: <mapping_decisions.json path, or "pending owner review">
```

For final import approval:

```text
Ready to start Zoho import:
- Org/module:
- File:
- Rows:
- Mapping review:
- Mapping decisions:
- Fields mapped/skipped/fallback/unresolved:
- Mode:
- Duplicate key:
- Automations:
- Rejected rows:
- Irreversible action:

Please approve starting this import.
```

For final handoff:

```text
Imported:
Failed/skipped:
Verification:
Follow-up cleanup:
```

