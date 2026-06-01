---
name: zoho-api-readiness-wizard
description: "One-time Zoho API configuration and readiness wizard for Zoho Expert. Use when the user asks to set up Zoho API access, diagnose why OAuth tokens or API calls fail, check whether a Zoho account needs API/product enablement, inspect app type, redirect URI, datacenter, scopes, CRM/Social/Campaigns/Projects access, connected apps, or determine what browser-only Zoho setup is required before API workflows can run."
---

# Zoho API Readiness Wizard

Use this skill for one-time Zoho setup and diagnosis before Zoho Expert uses API-first workflows. Browser automation is allowed here because the goal is configuration discovery and account setup, not routine execution.

Do not publish, schedule, send, activate workflows, change CRM data, or change permissions unless the user explicitly approves the exact change. Viewing account settings, API console configuration, product pages, and documentation does not require approval.

## Goals

- Confirm the OAuth app type and redirect URI are suitable for Codex.
- Confirm the saved token exists, refreshes, and contains expected scopes.
- Determine whether the authorized user has access to the target Zoho product.
- Confirm shared Zoho Projects prerequisites when delivery/project skills will be used.
- Determine whether the Zoho product exposes the needed API and scopes.
- Diagnose 401, scope mismatch, invalid scope, bad gateway callback, datacenter, and product provisioning failures.
- Produce a short readiness report with blockers and the next setup action.

## Expected App Shape

For local Codex work, prefer a Zoho Server-based application:

- Server-based app is correct when Codex has a local helper that can hold a client secret and exchange authorization codes.
- Scopes are normally passed in the authorization URL, not configured as a fixed app setting in Zoho API Console.
- Redirect URI must exactly match the authorization URL, including scheme, hostname, path, and trailing slash.
- Use `access_type=offline` and `prompt=consent` when a refresh token is needed.
- Keep client secrets and tokens out of skill files, prompts, docs, and final summaries.

## Wizard Flow

1. Inspect local token state.
   - Run `scripts/zoho_api.py token-status`.
   - If the token is missing, run the OAuth setup from `docs/zoho-oauth-setup.md`.
   - If the browser callback shows a one-time `code` but the page is 502, exchange it with `scripts/zoho_oauth.py exchange-code <code>`.

2. Confirm OAuth app configuration in the browser.
   - Open Zoho API Console.
   - Confirm the app is Server-based unless there is a deliberate reason to use another type.
   - Confirm the authorized redirect URI matches the current consent URL exactly.
   - Confirm the app datacenter matches the accounts server used in the callback.

3. Confirm connected app and grant state.
   - Open Zoho Accounts connected apps or security settings when needed.
   - Confirm the Zoho Expert app appears as connected after consent.
   - If scopes were changed, revoke the old grant or force `prompt=consent` before retrying.
   - If Zoho asks `Choose one of the CRM's organizations to connect`, select the CRM organization that matches the target live org ID from the browser URL or CRM setup pages. Selecting the wrong org can produce valid OAuth tokens that still fail CRM REST calls.

4. Probe product access through API.
   - Use read-only requests first through `scripts/zoho_api.py request`.
   - Probe only endpoints covered by the saved scopes.
   - Capture status, response body, and whether the body is empty.
   - Treat repeated empty 401 responses as a product/API access or account-context blocker, not a token-format issue.
   - For Zoho CRM, include `ZohoCRM.apis.READ` when probing `GET /crm/v8/__apis`.
   - For Zoho Projects, use the current Projects V3 API docs and probe portal discovery read-only before project reads/writes.
   - For Zoho Projects, confirm the expected portal, current user, accessible projects, project users, and whether CRM integration is configured when deal-to-project handoff is expected.
   - If CRM endpoints still return empty-body 401 with valid CRM scopes, add `aaaserver.profile.READ` and reauthorize once so the wizard can verify the Zoho account behind the token before escalating to product/API access restrictions.
   - For Zoho Social, first probe read-only web API endpoints such as `GET https://social.zoho.com/social/v2/channels`, `GET https://social.zoho.com/social/v2/configuration?type=newpost`, and `GET https://social.zoho.com/social/v2/publishPermissions`.
   - Zoho Social v2 requests may need the same account context as the web app. When probing Social, include `portal: <portal-name>` and `brand_id: <brand-id>` headers, and include `brand_id=<brand-id>` in the query when the web app does. The target brand id is usually visible in the Zoho Social URL path after the portal name.
   - If Social endpoints return structured `INVALID_OAUTHSCOPE`, treat that as evidence that the endpoint exists but the token lacks Social scopes.
   - Candidate Social scopes discovered from Zoho's consent page include `ZohoSocial.channels.READ`, `ZohoSocial.posts.ALL`, `ZohoSocial.brands.READ`, and `ZohoSocial.publish.ALL`. Confirm each by successful OAuth grant and read-only API response before using them for writes.
   - Treat Zoho Social as not ready for draft creation until Zoho returns a successful read-only channel/configuration response or support confirms the correct public endpoint and scope set.

5. Probe product access through browser.
   - Open the target product directly, such as Zoho CRM, Zoho Social, Zoho Campaigns, Zoho Projects, or Marketing Automation.
   - Confirm whether the signed-in user can access the product UI.
   - Look for plan, trial, edition, admin, developer, API, integration, marketplace, or connected-account warnings.
   - For Zoho CRM, verify `Setup > Security Control > Profiles > <user profile> > Developer Permissions > Zoho CRM API Access`.
   - For Zoho CRM, verify `Setup > Developer Hub > APIs and SDKs` is visible and the API dashboard/API names pages load.
   - Do not change subscription, billing, user role, or product permissions without explicit approval.

6. Confirm product-specific scopes.
   - Use official Zoho docs for the exact product and endpoint.
   - Do not infer scope names from UI labels.
   - Add scopes incrementally and retry OAuth.
   - If Zoho reports `Invalid OAuth Scope`, remove the unconfirmed scope and find the exact product scope.

7. Produce readiness report.
   - Report API-ready, partially ready, or blocked.
   - Include token status without secrets.
   - Include successful and failed read-only probes.
   - Name the suspected blocker and the next browser setup step.
   - If the remaining action is Zoho Support, include a short support-ready summary and avoid asking the owner to repeat already-ruled-out checks.

## Common Diagnoses

- `Invalid Redirect Uri`: Zoho API Console redirect URI does not exactly match the consent URL.
- Browser callback `502` with a visible `code`: tunnel failed, but the code can still be exchanged manually before it expires.
- `Invalid OAuth Scope`: at least one requested scope does not exist for that product or datacenter.
- `OAUTH_SCOPE_MISMATCH`: token is valid but missing the endpoint's required scope.
- Empty-body `401`: token format is likely accepted, but product API access, account provisioning, datacenter, or user access may be blocked.
- Empty-body `401` after `ZohoCRM.apis.READ`: verify the token identity with `aaaserver.profile.READ`, then check CRM API access policy.
- Empty-body CRM `401` after all of these are true: identity endpoint returns the expected user, CRM UI opens, the user profile has `Zoho CRM API Access`, Developer Hub/API dashboard loads, the token includes the required CRM scopes, and `X-CRM-ORG` does not help. Revoke the existing refresh token or connected app grant, re-consent, and explicitly select the matching production CRM org during consent. If the matching org was selected and the API still fails, contact Zoho Support with the exact endpoint, timestamp, org ID, client ID, and empty-body 401 behavior.
- Zoho Social `INVALID_OAUTHSCOPE`: the Social endpoint is reachable, but the saved OAuth token is missing Social scopes.
- Zoho Social consent page hangs after `Accept`: narrow to one Social scope, starting with `ZohoSocial.channels.READ`; if it still hangs before callback, treat Social OAuth as not yet proven and do not create draft posts through API or browser fallback during plugin development.
- Zoho Social `The user has no access to the portal`: retry with explicit Social portal and brand context headers. If that changes the response to a server error, the token is likely being accepted but the API request shape or account/API entitlement is still wrong.
- Zoho Social `500` on `GET /social/v2/channels` after fresh OAuth and explicit portal/brand context: do not attempt draft creation. Escalate to Zoho docs/support with the endpoint, timestamp, portal, brand id, scopes, and structured 500 response, or find a confirmed public Social draft API before continuing.
- Token has CRM scopes but user only uses Zoho Social: stop testing CRM and validate Zoho Social scopes/endpoints instead.

## Browser Checks

When using the browser, inspect these places as relevant:

- Zoho API Console app details: client type, redirect URI, client secret tab, multi-DC settings.
- Zoho Accounts connected apps/security: whether the app is connected and scopes were consented.
- Zoho CRM home/setup/developer/API pages: whether CRM is provisioned and the user has API access.
- Zoho Social brand settings: whether the target brand, channels, members, and approvals exist.
- Zoho Projects portal settings: whether the portal exists, the signed-in user can access it, delivery users are present, and CRM integration settings are visible when required.
- Zoho Social OAuth consent page: whether Social scopes appear in the consent summary and whether Zoho returns a callback code after Accept.
- Product subscription or edition pages: whether API access is gated by plan.

If a page asks for password re-verification, MFA, billing confirmation, or role changes, pause for the owner.

## Output Shape

Use this structure:

```text
Readiness: API-ready | partially ready | blocked

Confirmed:
- ...

Failed probes:
- ...

Likely blocker:
- ...

Next setup action:
- ...
```

Keep the report operational. Do not include secrets, authorization codes, access tokens, refresh tokens, or full callback URLs.

