---
name: zoho-settings-admin
description: "Handles Zoho configuration and admin settings for Zoho Expert workflows, including Zoho Social settings, CRM workflow prerequisites, Zoho Projects integration settings, and CRM deal-to-project handoff configuration. Use when the user asks to fix Zoho settings, configure approvals, add an approver, configure a Projects handoff, make posts pending approval, connect a setting needed by another skill, or diagnose why a Zoho workflow is blocked."
---

# Zoho Settings Admin

Use this skill when a Zoho Expert workflow is blocked by Zoho configuration or when the user asks Codex to adjust Zoho settings. The goal is to make operational workflows possible, not just explain the setting.

Settings changes can affect publishing, permissions, connected accounts, routing, CRM data, and automations. Always inspect first, explain the exact change, and get explicit owner approval immediately before saving any setting that changes access, permissions, routing, posting behavior, workflow activation, or live data.

## Trigger Phrases

Use this skill when the user says or implies:

- "fix the Zoho settings"
- "add me as an approver"
- "make this pending approval"
- "configure approvals"
- "why can't this be approved?"
- "connect the missing Zoho setting"
- "set up the brand/workspace"
- "change Zoho roles or permissions"
- "prepare Zoho so the campaign skill can work"

## Scope

This skill covers Zoho configuration tasks such as:

- Zoho Social brand publishing settings
- Approvers for post approval workflows
- Brand members and eligible approver lists
- Roles and permissions
- Social channel connection checks
- Publishing queues, timezone, and approval prerequisites
- Zoho CRM module, field, layout, pipeline, and permission preflight
- Zoho Campaigns list, segment, sender, and approval-readiness preflight
- Zoho Flow and Marketing Automation enablement checks
- Zoho Projects portal/integration settings
- CRM deal-to-project handoff configuration after a won deal

Prefer Zoho APIs for settings discovery and configuration when a stable endpoint is available. Use `scripts/zoho_api.py` for authenticated reads and updates. Use the Zoho UI only when the relevant setting is not exposed by API, the API response is ambiguous, or a visual verification is needed. Settings pages often expose product-specific constraints more clearly than API errors, so browser checks remain useful as a fallback and verification layer.

## Required Inputs

Before changing settings, identify:

- Zoho product: Social, CRM, Projects, Campaigns, Marketing Automation, or Flow
- Organization, portal, workspace, or brand
- Current user and requested target user
- Current role or permission state
- Desired end state
- Whether the change is reversible
- Whether the change affects live publishing, customer data, or external automation

If the user says "me," infer the active signed-in Zoho user when visible in the UI. If multiple users or similarly named members appear, stop and ask which one.

## Approval Rules

Viewing settings does not require approval.

Ask for explicit approval before:

- Adding or removing approvers
- Inviting, removing, or changing brand members
- Changing roles or permissions
- Connecting or disconnecting social channels
- Changing queue, publishing, timezone, or approval behavior
- Activating, pausing, or editing workflows
- Changing CRM fields, layouts, blueprints, validation rules, or automation
- Enabling or changing CRM-to-Projects integration, deal-to-project handoff rules, or project creation defaults

## Zoho CRM To Projects Handoff

Use this workflow when the user wants won CRM deals or another CRM object state to create a Zoho Projects delivery object.

1. Inspect the existing CRM and Zoho Projects integration state.
   - Confirm the Projects portal.
   - Confirm which CRM modules expose the Projects related list.
   - Confirm available project templates and delivery users.
   - Confirm whether the desired CRM object/stage is `Deals` / `Closed Won` or another explicit trigger.
2. Prepare the handoff configuration.
   - Source CRM module and trigger state
   - target Zoho Projects portal
   - project naming pattern
   - selected project template
   - linked Account/Contact/Deal behavior
   - default owner/team
   - client-visible settings
3. Ask approval before saving integration settings or activating automation.
4. Apply the approved configuration through stable API/settings endpoints when available; otherwise use browser fallback.
5. Verify with a clearly marked test CRM record only after separate approval.

Do not create a dedicated deal-to-project skill. Treat handoff creation and integration setup as configuration administration; use project-template-architect for the template and project-queue-operator after delivery projects exist.

The approval request must include:

- The exact Zoho product and brand/workspace
- The target user or account
- The setting being changed
- The expected effect
- Any known limitation or warning shown by Zoho

## Zoho Social: Add Owner As Approver

Use this workflow when a post cannot be sent for approval because Zoho Social reports that no approvers are configured.

Acceptance criteria: the skill can add the owner as a Zoho Social approver, or accurately determine that the owner is already an approver and no additional eligible approver remains to add.

API-first acceptance criteria: if Zoho exposes the brand members, roles, or approver settings through API for the active account, the skill should inspect and update those settings through API, then verify the resulting state through API. If the API cannot access this setting, use the browser workflow below and report that browser fallback was required for this setting.

1. Inspect the target Zoho Social brand.
   - Use API reads first to identify the active organization, brand, members, roles, and existing approvers when supported.
   - If API reads are unavailable or incomplete, open the target Zoho Social brand in the browser.
   - Confirm the active brand name in the top-left brand selector.
   - If the wrong brand is active, switch brands before changing settings.

2. Navigate to publishing settings.
   - Prefer API endpoints for publishing preferences or approval settings.
   - If using the browser, go to `Brand Settings`, open `Publishing`, confirm the page shows `Publishing Preferences`, and locate the `Add Approvers` section.

3. Inspect current approvers.
   - Read current approvers through API when available.
   - If using the browser, read the approver pills shown under `Add Approvers`.
   - If the target owner already appears, report that the owner is already configured as an approver.
   - If the owner already appears but a composer still warns that there are no approvers, refresh Zoho Social, reopen the composer, and re-check before making duplicate changes.

4. Add the owner if missing.
   - Prepare the API update or browser selection that adds the owner.
   - If using the browser, click `+ Add Approver` and search for the owner by visible name or email.
   - Select the owner only if the search result clearly matches.
   - Before calling the update endpoint or clicking `Add Approver`, ask for explicit approval to add that user as an approver for the active brand.
   - Apply the setting only after approval.

5. Verify.
   - Confirm through API that the owner appears in the approver list when supported.
   - If browser fallback was used, confirm the owner appears as an approver pill in `Add Approvers`.
   - Verify approval readiness with the cheapest reliable path: API preflight first, then a fresh browser composer only when needed.
   - Confirm the previous no-approver warning is gone, or capture the new API/browser warning exactly.
   - Do not publish or schedule a post during verification unless another skill has explicitly approved that action.

6. Handle self-approval limits.
   - If the owner appears under `Add Approvers` but the composer still says `There are currently no approvers in your brand`, infer that the current author may not count as a valid approver for their own posts, or that a distinct eligible approver is required.
   - Check `Brand Members` and `All Members` for another eligible member.
   - If no other member exists, report that approval routing is blocked until another Zoho Social member is invited and added as an approver.
   - Do not treat a self-only approver list as approval-ready unless the composer no longer shows the no-approver warning.

## Edge Cases

- If `+ Add Approver` opens a dialog with `No members found`, inspect the existing approver pills. This can mean all eligible brand members are already approvers.
- If only the current signed-in user appears as an approver, verify from a fresh composer before assuming approvals are ready. Zoho Social may still require a separate approver for posts authored by that user.
- If the target user is not listed, check `Brand Members` or `All Members`. The user may need to be invited or added to the brand before they can become an approver.
- If the owner appears under `All Members` but cannot be selected as an approver, inspect `Roles & Permissions`; the role may not be eligible for approval routing.
- If approval still fails after an approver is present, reload the app and retest in a fresh composer. Zoho Social can keep stale composer state after settings changes.
- If Zoho requires password re-verification or multi-factor confirmation, pause and let the owner complete it.
- If the UI exposes destructive controls such as `Delete Brand`, `Pause Posts`, or channel disconnects, avoid them unless the user explicitly asks for that exact change.

## Output Shape

For settings work, report:

- Current state
- Change needed
- Owner approval requested or already given
- Action taken
- Verification result
- Remaining blocker, if any

For handoff to another skill, include a concise readiness line, for example:

```text
Zoho Social approval routing is ready for <brand>: <owner> appears under Add Approvers, and the New Post composer no longer shows the no-approver warning.
```

If blocked, include the exact Zoho warning text and the next configuration step.

