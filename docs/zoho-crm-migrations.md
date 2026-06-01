# Zoho CRM Migrations

Zoho Expert migrations use Zoho CRM's native UI import or data migration wizard by default. The local prep script cleans and packages source files, then Codex can browser-assist the upload and mapping flow. Starting the final import always requires explicit owner approval.

## Prepare Files

```powershell
python scripts\zoho_migration_prepare.py --input C:\path\to\source-folder
```

Optional config:

```powershell
python scripts\zoho_migration_prepare.py --input C:\path\to\source-folder --config C:\path\to\migration-config.json
```

The script writes a timestamped folder under `migration_runs` with:

- `cleaned/`: Zoho-ready CSV files by module.
- `rejected_rows/`: rows blocked by mandatory-field or strict-format failures.
- `mapping_suggestions.csv`: suggested CSV-to-Zoho field mapping.
- `validation_summary.json`: machine-readable run summary.
- `import_checklist.md`: browser import checklist.

## Config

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

## Import Rules

- Use Zoho CRM's native import/data migration wizard for v1.
- Import one module at a time unless Zoho's wizard explicitly supports the selected package.
- Default to `Both` when the duplicate key is reliable; otherwise use `Add as new` with duplicate-skip when available.
- Disable workflows/automations by default.
- Enable email notification when available.
- Pause before `Finish`, `Start Import`, or equivalent final import action.

## Verification

After the import starts, verify the Zoho result screen or import history, then spot-check records in the target module. Report imported, skipped, failed, and pending counts when Zoho provides them.

