# Zoho Expert

Practical Zoho CRM and operations skills for Codex.

Zoho Expert is a public Codex skill pack for small-business CRM work: API readiness, lead follow-up, migrations, field mapping, workflows, scoring, settings, inventory sync, POS readiness, and campaign staging from approved content packets.

Lightly branded by [Automated & CO](https://automatedandco.danienremoto.com/). The skills are intentionally generic: bring your own Zoho account, organization, fields, forms, scheduling link, and approval policy.

Need help turning this into a working CRM flow? Automated & CO has a focused implementation page here:

https://automatedandco.danienremoto.com/campanas/zoho-expert/?utm_source=github&utm_medium=referral&utm_campaign=zoho_expert_launch_2026_06&utm_content=github_readme_cta&utm_term=repo_reader

## What is included

- `zoho-api-readiness-wizard`: OAuth, scopes, datacenter, product access, and API troubleshooting.
- `lead-follow-up-operator`: simple lead follow-up loops using Zoho CRM plus owner-approved review.
- `zoho-crm-migration-operator`: CSV/XLSX preparation, import planning, and verification.
- `zoho-crm-mapping-reviewer`: migration field mapping decisions.
- `zoho-crm-workflow-operator`: workflow discovery, planning, and approved changes.
- `zoho-crm-scoring-architect`: scoring-rule design and validation.
- `zoho-settings-admin`: prerequisite settings and admin setup checks.
- `zoho-shopify-inventory-sync`: Zoho Inventory and Shopify synchronization planning.
- Retail/POS helpers for SKUs, barcodes, scanner setup, label printers, and Shopify POS hardware.
- Delivery helpers for project templates, project queues, and client-ready status updates.

## Install locally

Clone or copy this folder into a Codex plugin marketplace, then install the `zoho-expert` plugin from Codex.

For local development, the folder only needs this structure:

```text
zoho-expert/
├── .codex-plugin/plugin.json
├── docs/
├── scripts/
└── skills/
```

## Optional Zoho API setup

The skills can plan and review work without Zoho API credentials. Live API reads and writes require OAuth setup.

Start with:

```powershell
python scripts\zoho_oauth.py auth-url
python scripts\zoho_oauth.py callback --port 8765
python scripts\zoho_api.py token-status
```

Read [docs/zoho-oauth-setup.md](docs/zoho-oauth-setup.md) before authorizing an app.

## Safety model

Zoho Expert uses an approval-first operating model:

- API reads are preferred for discovery and verification.
- Writes, workflow activation, publishing, scheduling, sends, imports, and destructive actions require explicit owner approval.
- Browser automation is reserved for OAuth, UI-only settings, and visual verification.
- Secrets, OAuth codes, tokens, refresh tokens, and client secrets must never be placed in prompts, docs, generated assets, or committed files.

## Example use

```text
Use Zoho Expert to audit our lead follow-up loop. We have a website form writing to Zoho Leads, an acknowledgement email, and a calendar link. Tell me what to verify before we send traffic.
```

```text
Use Zoho Expert to prepare a CSV migration into Zoho CRM Contacts. Do not start the import; produce the cleaned files, mapping review, and import checklist.
```

## Public release notes

This first public version is designed for practical operator workflows, not magic one-click Zoho administration. It gives Codex better conventions, checklists, helper scripts, and approval gates so a human owner stays in control.
