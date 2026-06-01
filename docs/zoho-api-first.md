# Zoho API-First Operating Mode

Zoho Expert should use Zoho APIs for routine CRM, campaign, social, and settings work. Browser automation is reserved for OAuth consent, visual verification, and Zoho features that are not available through a confirmed API endpoint.

## Order Of Operations

1. Confirm a saved OAuth token:

```powershell
python scripts\zoho_api.py token-status
```

2. If no token exists, complete OAuth with `scripts/zoho_oauth.py` before attempting Zoho work.
3. Use API reads to identify the organization, workspace, brand, list, module, or record IDs.
4. Ask for owner approval before any write, staging action, workflow activation, publish, schedule, or send.
5. Execute the approved API request.
6. Verify with an API read/list response. Use the browser only when the owner needs Zoho-native visualization or when API verification is insufficient.

## Helper Usage

Dry-run a request:

```powershell
python scripts\zoho_api.py request GET /crm/v2/org --dry-run
```

Run a request:

```powershell
python scripts\zoho_api.py request GET /crm/v2/org
```

Post a JSON payload:

```powershell
python scripts\zoho_api.py request POST /crm/v2/Tasks --json payload.json
```

The helper uses the saved token file at `~/.config/zoho-expert/zoho-tokens.json` by default. It refreshes expired access tokens when `ZOHO_CLIENT_ID` and `ZOHO_CLIENT_SECRET` are set.

## Fallback Rules

- Missing token: stop and complete OAuth.
- Missing scope: request a new OAuth consent URL with the required scope after confirming the exact scope in official Zoho docs.
- Invalid scope during consent: remove the unconfirmed product scope, authorize with known-good base scopes, then add product-specific scopes one at a time.
- Unknown endpoint: make a read-only discovery call or consult official Zoho docs before attempting writes.
- API write blocked by product settings: use the `zoho-settings-admin` skill.
- API not available for a setting: ask approval for browser fallback, then use the UI and verify visually.

## Logging Expectations

For each Zoho API action, record:

- Method and endpoint path, not full tokens or secrets.
- Target organization, brand, module, list, or record when known.
- HTTP status.
- Resulting Zoho object ID, status, or verification location.
- Any fallback used and why.

Never include access tokens, refresh tokens, client secrets, or authorization codes in generated campaign docs or user-facing summaries.

