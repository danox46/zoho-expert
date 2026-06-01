---
name: zoho-campaign-execution
description: "Stage ready social and email content packets in Zoho as drafts or pending approval, then verify native Zoho review state. Use when the user provides a Zoho Expert handoff packet, Content Creator CRM handoff, ready post/email copy, or asks to stage approved-ready campaign content in Zoho. If the user only provides a strategy, plan, or raw brief, hand off to Campaign Planner and Content Creator first."
---

# Zoho Campaign Execution

Use this skill when concrete campaign content is ready to stage in Zoho. Zoho Expert owns Zoho readiness, staging, draft/pending-approval creation, verification, and final live-action approval gates. It does not own strategy, research, content drafting, visual asset creation, blog publishing, or campaign calendar planning unless the user explicitly asks for a small emergency draft and accepts the weaker workflow.

The normal chain is:

```text
Campaign Planner strategy/calendar
-> Content Creator drafts and QA
-> Content Creator Zoho Expert handoff packet
-> Zoho Expert Zoho staging and verification
-> Owner approval in Zoho before publish/schedule/send
```

For social/email campaign staging, prefer these inputs:

- `content-production/<business>/handoffs/zoho-expert/zoho-expert-content-handoff.json`
- `campaigns/<business>/handoffs/zoho-expert-handoff.json`
- a user-supplied packet with exact channel, copy, CTA URL, asset path/notes, target Zoho product, desired Zoho state, and approval notes

If the user provides only a plan, strategy, research brief, warmup plan, or blog editorial plan, do not stage it. Route the task to Campaign Planner and/or Content Creator and ask for or produce a ready content handoff first.

The workflow uses Zoho CRM, Zoho Social, Zoho Campaigns, Zoho Marketing Automation, or Zoho Flow according to the user's stack and permissions. Email content is staged or packaged as plain text unless the user explicitly adds a supported Zoho email-sending workflow later.

The owner should review campaign content inside Zoho whenever possible. Codex may stage approved-brief content as Zoho drafts or pending-approval items so the owner can inspect it in the native Zoho experience. Do not publish, schedule, send, activate workflows, or modify live CRM records without the owner approving the exact final action.

## Trigger Phrases

Use this skill when the user says or implies:

- "stage this in Zoho"
- "create Zoho drafts"
- "send this packet to Zoho Expert"
- "put these posts in Zoho for approval"
- "stage these social/email items"
- "use this Zoho Expert content handoff"

If the user says "make the content", "generate the posts", "create the assets", or "turn this plan into a campaign" and no ready content packet exists, use Campaign Planner or Content Creator first.

## Required Inputs

Confirm that content is ready for Zoho staging before executing. If readiness is unclear, produce a readiness report instead of staging.

Each staging item must include:

- unique item ID or title
- campaign or content batch name
- channel: Instagram, X, LinkedIn, email, or another explicitly enabled channel
- exact caption, post body, thread text, or email subject/body
- CTA URL or explicit `no_cta`
- related blog/site URL when relevant
- channel-formatted asset path or asset URL for social items
- proposed publish/send window and timezone when available
- target Zoho product
- desired Zoho state: draft or pending approval
- approval notes and readiness status
- Zoho workspace, brand, campaign, list, or social account context

Reject or return for revision when an item contains only a topic, purpose, hook idea, or calendar slot with no final copy.

Reject social items that lack a formatted image/video asset for the target channel. Do not stage LinkedIn, Instagram, X, Facebook, Threads, or similar social posts with `asset_path: "text_only"` unless the owner explicitly approves a named text-only exception for that exact item. Default accepted formats are Instagram feed `1080x1080` or `1080x1350`, Instagram story/reel cover `1080x1920`, LinkedIn feed `1200x627` or `1200x1200`, and X feed `1600x900` or `1200x675`.

## Workflow

1. Intake and validate the handoff packet.
   - Read the most structured handoff source available.
   - Separate social, email, blog, website, asset-production, and CRM-only items.
   - Exclude blog/Webmaster items and route them to Webmaster.
   - Exclude incomplete content items and report exactly what is missing.
   - Confirm the batch is intended for Zoho staging, not public publishing.

2. Run Zoho readiness checks.
   - Confirm token status, account/org, workspace, brand, channels/lists, and permissions.
   - If Zoho Social API staging is still unavailable, stop with an API readiness report unless the user explicitly approves a shared-plugin/customer browser fallback.
   - For development work, do not use browser composer fallback to paper over missing API capability.

3. Stage social/email items in Zoho.
   - Use Zoho Social or the relevant Zoho campaign/social product available in the user's environment.
   - Prefer Zoho APIs for staging, status checks, list reads, and record updates. Use the browser UI only for OAuth bootstrap, visual verification, or Zoho settings/actions that are not exposed through an available stable API path.
   - If an API token is missing or expired, run the OAuth helper flow. During plugin development, do not use browser composer fallback for Zoho Social draft or approval staging; prove the API path first.
   - Browser composer fallback is allowed only as a shared-plugin/customer exception when the owner explicitly accepts the tradeoff and the fallback remains draft-only or pending-approval-only.
   - Stage only content from the handoff packet or explicit user-supplied ready copy.
   - Keep sends as drafts or pending-approval items for owner review when the product supports it.
   - If Zoho Social reports that no approvers are configured, use the `zoho-settings-admin` skill to inspect and configure brand approvers before continuing.
   - Try Zoho Social `Send for approval` first when the requested state is pending approval.
   - If Zoho Social blocks approval because the brand has only the current user or no distinct eligible approver, fall back to `Save Draft` and report the fallback clearly.
   - Before any final schedule, publish, or send action, show the exact channel, date/time, copy, link, and asset for owner approval.

4. Update execution status.
   - Record Zoho object IDs, statuses, errors, and review locations.
   - Update or produce a status packet that maps each handoff item to `staged_in_zoho`, `draft_fallback`, `blocked`, or `needs_revision`.

5. Final handoff.
   - Report what was approved, created, staged, and still awaiting owner action.
   - Include links or file paths for created assets when available.
   - Include a concise approval checklist for anything not yet published or sent.

## Approval Rules

Draft/approval staging in Zoho is a preparation step, not the final owner approval gate, when the user has given an approved brief or explicitly asked Codex to create drafts. The owner approval gate should happen after the item is visible in Zoho and before any action that makes the work live.

Ask for explicit approval at these gates when the work is substantial or unclear:

- Handoff packet readiness when content is incomplete
- Any publish, schedule, send, CRM update, workflow activation, or live record change

Do not require a separate pre-approval just to create Zoho drafts or pending-approval items if the user has already asked for draft creation or campaign execution. Still report what was staged and where to review it.

Approval must be specific to the work shown. Treat "looks good" inside the thread or Zoho as approval for the immediately preceding artifact or final action only, not as blanket approval for future publish/send/live actions.

## API-First Zoho Guidance

Default to authenticated Zoho API calls for operational work. The preferred order is:

1. Use `scripts/zoho_api.py token-status` to confirm a saved OAuth token exists.
2. Use `scripts/zoho_api.py request ...` for reads, staging, draft creation, approval submission, and verification whenever the relevant Zoho product exposes an endpoint.
3. Record the method, endpoint path, response status, and resulting Zoho object ID or URL in the work log.
4. Use the browser only for visual checks, OAuth consent, and settings pages or product features without a confirmed API path.

Do not silently swap from API execution to browser composer execution for routine, repeatable work. During plugin development, stop and prove the Zoho Social API path before creating drafts. Browser composer fallback is reserved for explicit shared-plugin/customer exceptions, and still requires explicit approval before publish, schedule, send, or live CRM changes.

When API behavior is uncertain, make the lowest-risk read call first, then dry-run or stage as draft before attempting approval routing. Never call publish, schedule, send, activate workflow, or modify live CRM data without a specific approval that names the endpoint-level action.

## Zoho Product Guidance

Use the Zoho product that matches the requested job:

- Zoho CRM for contact, account, lead, deal, task, note, tag, and segment context.
- Zoho Social for social post drafts, scheduling, publishing review, and channel calendars.
- Zoho Campaigns for email audience context, campaign drafts, list references, and send-readiness checks.
- Zoho Marketing Automation for journeys, lead nurturing, scoring, and behavior-based campaign flows.
- Zoho Flow for cross-app automations and handoffs.

Before using Zoho, identify the active organization, workspace, brand, module, list, segment, and social profiles. When staging work, preserve Zoho-native naming conventions and include campaign name, channel, date, and approval state in draft labels or notes where the product supports it.

If a Zoho connector, browser session, API credential, or export is unavailable, prepare the calendar, copy, asset specs, and staging checklist locally, then ask the owner how they want to connect Zoho. Do not invent completed Zoho actions.

When OAuth access is needed, use the plugin helper at `scripts/zoho_oauth.py`, the API helper at `scripts/zoho_api.py`, and the setup guide at `docs/zoho-oauth-setup.md`. Keep tokens in local config and never place client secrets, access tokens, or refresh tokens in skill files, prompts, campaign docs, or generated assets.

## Zoho Staging Checklist

Before staging any item in Zoho, verify:

- The target Zoho organization and workspace are correct.
- The campaign, list, segment, or social profile matches the approved brief.
- Zoho Social approval routing is configured when the requested status is pending approval.
- The scheduled timezone matches the owner's requested launch timezone.
- The CTA URL and tracking parameters are present and reasonable for draft review.
- The post or campaign remains draft or pending approval unless the owner explicitly approved scheduling or publishing.
- Any CRM record changes, tags, tasks, or workflow activations are listed for approval before execution.
- The API response confirms the intended draft, approval, schedule, or saved state.
- A browser visual check is optional after API verification, unless the owner specifically asks for Zoho-native visualization.

## Zoho Social Approval Fallback

When the user asks for posts to be pending approval:

1. Attempt the native Zoho Social approval path through API.
   - Confirm the target brand, social channels, and timezone through API or previously verified account context.
   - Create or prepare the post payload from the approved brief, explicit user request, or locally drafted copy.
   - Use the API approval or draft endpoint when available.
   - Verify the returned status and object ID.

2. Detect approval blockers before submitting.
   - If the API reports no approvers, no approval route, insufficient permission, or an equivalent validation error, run the `zoho-settings-admin` preflight.
   - If a browser verification composer shows `There are currently no approvers in your brand`, run the `zoho-settings-admin` preflight.
   - If settings show only the current signed-in user as approver, treat this as a likely self-approval limit until a fresh composer proves otherwise.
   - If an endpoint returns the same approval blocker twice after settings verification, do not keep retrying the same request.

3. Fall back to draft for single-user brands.
   - Save the post as a Zoho Social draft through API when available.
   - If the API cannot save a draft during plugin development, stop and report the API gap.
   - In a shared-plugin/customer exception, use the browser UI only for draft creation after the owner accepts that fallback.
   - Preserve the intended schedule in the draft text only if Zoho does not support scheduling drafts directly.
   - Report that the post is a draft because approval routing requires another eligible approver.
   - Do not publish, schedule, or queue the post without explicit owner approval.

4. Verify the final state.
   - Prefer an API read/list call that confirms the object appears under approvals or drafts.
   - Optionally check `Posts > Approvals` when approval succeeds.
   - Optionally check `Posts > Drafts` when fallback is used.
   - Report the exact Zoho location where the owner can review the item.

Use this fallback as a normal operating path, not as a failure, for solo-owner Zoho Social accounts.

## Output Shape

For campaign plans, use a compact table:

- Date/time
- Channel
- Asset
- Caption or email purpose
- CTA/link
- Status

For approval requests, include:

- What changed
- What will happen next if approved
- The exact approval question

For final handoff, separate:

- Created
- Staged in Zoho
- Owner approval needed
- Email copy to send

